#!/usr/bin/env python3
"""
Mapa de liquidez BTC v1 — estimado, gratis, sin claves.
Martin, 27 nov 2026. Uso:  python3 mapa_liquidez.py [--symbol BTC] [--band 500]

Qué hace
-------
1. Precio BTC: CoinGecko (fallback: OKX ticker).
2. Open interest (OI) público y sin clave: OKX, Binance fapi, Bybit
   y Hyperliquid (metaAndAssetCtxs). Cada fuente es opcional: si una
   falla o está geo-bloqueada, se sigue con las demás y se avisa.
3. Modelo ESTIMADO (no son órdenes reales: ningún exchange centralizado
   publica el precio de liquidación de cada posición):
   - reparte el OI en apalancamientos 5x-100x (pesos editables abajo),
   - reparte las entradas según las velas 1H de OKX de las últimas 24h,
     ponderadas por volumen (proxy de dónde se abrió cada posición;
     Coinglass usa el historial completo de precio/OI),
   - margen de mantenimiento 0.4% (BTC en Binance),
   - liq. long  = entrada * (1 - 1/apal + mm)
     liq. short = entrada * (1 + 1/apal - mm)
   - agrupa el nocional en bandas de $500 entre -10% y +10% del precio.
4. Imprime tabla + gráfico ASCII y guarda mapa_hoy.json.

Límites honestos (v1)
----------------------
- Con entrada = precio actual, los clusters quedan determinados por el
  apalancamiento, no por dónde se abrió cada posición en realidad.
  Los niveles exactos en $ y $M difieren de Coinglass; la dirección
  (más liquidez arriba o abajo) es lo que este modelo aproxima mejor.
- OKX solo ≈ $2,000M de OI; el total multi-exchange es varias veces
  mayor. Si Binance/Bybit no responden (geo-bloqueo), el total sale
  subestimado: compáralo en relativo, no en $ absolutos.
- Hyperliquid exacto NO es un solo llamado: clearinghouseState es
  por wallet. El mapa exacto ahí exige enumerar las wallets con
  posición (vía snapshots / stream de trades) y consultar cada una
  (~1.5 h por escaneo completo, según Blocklens). Eso es la v2, no v1.
  Ver README.md.

Sin claves, sin pago, sin trading: solo lectura de APIs públicas.
"""
import argparse, json, math, sys, time, urllib.request

HEADERS = {"User-Agent": "mapa-liquidez-btc-v1"}
TIMEOUT = 12

# Pesos de apalancamiento (suman 1.0). Editables: calibralos contra las
# liquidaciones reales publicadas (ver README, paso de calibración).
# Calibrados 5 dic 2026 contra las caídas del 3 y 4 dic 2026
# (ver calibracion-lev-weights.md y calibracion.py):
# antes {5:0.08, 10:0.18, 20:0.27, 25:0.17, 50:0.18, 100:0.12};
# el ajuste regularizado (lam=20) casa el ratio 4dic/3dic predicho
# (1.22) con el observado (1.27) con el cambio mínimo. El modelo
# sigue sobreprediciendo el nocional barrido ~3.8x en nivel: eso es
# estructural (falta apalancamiento bajo / entradas de más de 24h),
# no se corrige moviendo estos pesos. Ver la nota de calibración.
LEV_WEIGHTS = {5: 0.140, 10: 0.125, 20: 0.230, 25: 0.130, 50: 0.187, 100: 0.188}
# v1 es el control fijo (aprobado 22 dic 2026): alpha aplicado 0,
# sin recalibrar; el objetivo del post-ajuste (-1.5) no se aplica.
try:
    from parametros import cargar as _cargar_params
    _P, PARAMS_FECHA = _cargar_params("v1")
except Exception:
    _P, PARAMS_FECHA = {}, None
ALPHA = _P.get("alpha", 0.0)
if ALPHA:
    _w = {lev: w * lev ** ALPHA for lev, w in LEV_WEIGHTS.items()}
    _t = sum(_w.values())
    LEV_WEIGHTS = {lev: w / _t for lev, w in _w.items()}
MM = 0.004          # margen de mantenimiento BTC, 0.4%
LONG_SHORT = 0.50   # fracción del OI que se supone long (50/50 si no hay dato)

def get_json(url, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={**HEADERS, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode())

def fetch_price():
    # CoinGecko, sin clave
    try:
        d = get_json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")
        return float(d["bitcoin"]["usd"]), "CoinGecko"
    except Exception as e:
        print(f"[aviso] CoinGecko falló: {e}", file=sys.stderr)
    try:
        d = get_json("https://www.okx.com/api/v5/market/ticker?instId=BTC-USDT-SWAP")
        return float(d["data"][0]["last"]), "OKX ticker"
    except Exception as e:
        print(f"[aviso] OKX ticker falló: {e}", file=sys.stderr)
    raise SystemExit("No se pudo obtener el precio BTC de ninguna fuente.")

def fetch_oi(px):
    """Devuelve {exchange: OI en USD}. Cada fuente es opcional."""
    oi = {}
    # OKX — verificado 27 nov 2026: responde sin clave
    try:
        d = get_json("https://www.okx.com/api/v5/public/open-interest?instId=BTC-USDT-SWAP")
        oi["OKX"] = float(d["data"][0]["oiUsd"])
    except Exception as e:
        print(f"[aviso] OKX OI falló: {e}", file=sys.stderr)
    # Binance fapi — público, pero geo-bloqueado desde algunas IPs/VMs
    try:
        d = get_json("https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT")
        oi["Binance"] = float(d["openInterest"]) * px
    except Exception as e:
        print(f"[aviso] Binance OI falló (geo-bloqueo frecuente): {e}", file=sys.stderr)
    # Bybit — público, también puede estar bloqueado por CloudFront según país
    try:
        d = get_json("https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=5min&limit=1")
        oi["Bybit"] = float(d["result"]["list"][0]["openInterest"]) * px
    except Exception as e:
        print(f"[aviso] Bybit OI falló: {e}", file=sys.stderr)
    # Hyperliquid — POST público; metaAndAssetCtxs da OI por activo
    try:
        d = get_json("https://api.hyperliquid.xyz/info", method="POST",
                     payload={"type": "metaAndAssetCtxs"})
        ctx = {a["name"]: c for a, c in zip(d[0]["universe"], d[1])}
        oi["Hyperliquid"] = float(ctx["BTC"]["openInterest"]) * px
    except Exception as e:
        print(f"[aviso] Hyperliquid OI falló: {e}", file=sys.stderr)
    return oi

def fetch_entry_distribution():
    """Entradas proxy: velas 1H de OKX, últimas 24h.
    Devuelve [(precio_cierre, fracción_del_OI)] ponderado por volumen BTC.
    Si falla, [(None, 1.0)] = entrada = precio actual (modelo simple)."""
    try:
        d = get_json("https://www.okx.com/api/v5/market/candles?instId=BTC-USDT-SWAP&bar=1H&limit=24")
        rows = [(float(r[4]), float(r[6])) for r in d["data"]]  # cierre, vol en BTC
        tot = sum(v for _, v in rows)
        if tot > 0:
            return [(p, v / tot) for p, v in rows]
    except Exception as e:
        print(f"[aviso] velas OKX fallaron, uso entrada=precio actual: {e}", file=sys.stderr)
    return [(None, 1.0)]

def build_map(price, oi_usd, band=500, span=0.10):
    """Bandas de $band entre price*(1-span) y price*(1+span).
    El OI se reparte entre las entradas de las últimas 24h (ponderado por
    volumen), no todo en el precio actual: así el mapa deja de ser un
    espejo simétrico y refleja dónde se abrió cada posición."""
    lo, hi = price * (1 - span), price * (1 + span)
    bands = {}
    entries = fetch_entry_distribution()
    for entry, share in entries:
        entry = entry if entry is not None else price
        oi_entry = oi_usd * share
        for lev, w in LEV_WEIGHTS.items():
            liq = entry * (1 - 1 / lev + MM)   # long
            if lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["long_usd"] += oi_entry * LONG_SHORT * w
            liq = entry * (1 + 1 / lev - MM)   # short
            if lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["short_usd"] += oi_entry * (1 - LONG_SHORT) * w
    return bands

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--band", type=int, default=500)
    ap.add_argument("--span", type=float, default=0.10)
    args = ap.parse_args()

    price, price_src = fetch_price()
    oi = fetch_oi(price)
    total_oi = sum(oi.values())
    print(f"BTC ${price:,.0f}  (fuente precio: {price_src})  {time.strftime('%Y-%m-%d %H:%M %Z')}")
    print("Open interest por exchange (USD):")
    for k, v in oi.items():
        print(f"  {k:<12} ${v:,.0f}")
    if not oi:
        raise SystemExit("Sin OI de ninguna fuente: no se puede construir el mapa.")
    print(f"  TOTAL        ${total_oi:,.0f}   (si falta Binance/Bybit, el total está subestimado)")
    bands = build_map(price, total_oi, band=args.band, span=args.span)
    print(f"\nMapa estimado — bandas de ${args.band}, ±{args.span:.0%} del precio "
          f"(longs abajo / shorts arriba, $M):")
    print(f"{'banda $':>14} {'longs $M':>10} {'shorts $M':>11}  barra (L=longs, S=shorts)")
    maxv = max((max(v.values()) for v in bands.values()), default=1)
    for b in sorted(bands):
        l, s = bands[b]["long_usd"] / 1e6, bands[b]["short_usd"] / 1e6
        bar = ("L" * round(l / maxv * 30) + "S" * round(s / maxv * 30)) if (l or s) else ""
        mark = "  <-- precio" if b <= price < b + args.band else ""
        print(f"${b:>12,} {l:>10.1f} {s:>11.1f}  {bar}{mark}")
    up = sum(v["short_usd"] for b, v in bands.items() if b >= price)
    down = sum(v["long_usd"] for b, v in bands.items() if b < price)
    verdict = "más abajo ⬇" if down > up * 1.05 else ("más arriba ⬆" if up > down * 1.05 else "equilibrado ~")
    print(f"\nResumen ±10%: liquidez estimada arriba (shorts) ${up/1e6:,.0f}M | "
          f"abajo (longs) ${down/1e6:,.0f}M | {verdict}")
    print("Recuerda: modelo estimado, entradas = velas 1H OKX 24h. No es Coinglass. Ver README.md.")
    with open("mapa_hoy.json", "w") as f:
        json.dump({"version": "1", "price": price, "price_source": price_src,
                   "parametros_fecha": PARAMS_FECHA, "alpha": ALPHA,
                   "lev_weights": {str(k): v for k, v in LEV_WEIGHTS.items()},
                   "oi_usd": oi,
                   "total_oi_usd": total_oi, "band_usd": args.band,
                   "bands": {str(k): v for k, v in sorted(bands.items())},
                   "up_usd": up, "down_usd": down,
                   "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, f, indent=2)
    print("Guardado: mapa_hoy.json")

if __name__ == "__main__":
    main()
