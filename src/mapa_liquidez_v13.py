#!/usr/bin/env python3
"""
Mapa de liquidez BTC v1.3 (parámetros Optuna, 11 dic 2026) — estimado, gratis, sin claves.
Martin, 5 dic 2026. Uso:
  python3 mapa_liquidez_v13.py [--band 500] [--span 0.10] [--dias 7]

La v1 (mapa_liquidez.py) NO se tocó: esta v1.1 convive con ella para
comparar cuál es más precisa (ver comparacion-v1-v11.md y comparar.py).
Misma interfaz y formato de salida que la v1; guarda mapa_hoy_v13.json
(no sobrescribe mapa_hoy.json).

Qué cambia estructuralmente respecto a la v1
---------------------------------------------
La calibración de la v1 (calibracion-lev-weights.md) dejó el ratio
4dic/3dic bien (1.22 vs 1.27 observado) pero el nivel sobrepredicho
~3.8x: error estructural por ventana de entradas de solo 24h y
apalancamiento desde 5x. La v1.1 ataca la estructura, no los pesos:

a. Ventana de entradas de 7 días (configurable con --dias) en vez de
   24h: velas 1H OKX paginadas (history-candles).
b. Perfil de volumen: el volumen de cada vela se atribuye a su precio
   típico (H+L+C)/3, no solo al cierre. (Alternativa considerada:
   repartir el volumen uniforme sobre [low, high]; se eligió el precio
   típico porque aproxima el VWAP de la hora y mantiene una entrada
   por hora, auditable. La diferencia es de segundo orden frente a
   ventana/ΔOI/decaimiento/tiers bajos.)
c. Ponderación por ΔOI (serie horaria Rubik de OKX): el peso de cada
   hora es volumen × f(ΔOI/OI de esa hora). Ver doi_factor() abajo.
d. Decaimiento exponencial por antigüedad de la entrada, vida media
   72h: una entrada de hace 3 días pesa la mitad que una de hoy
   (proxy de supervivencia: las posiciones viejas ya cerraron en
   parte; sin esto, la ventana de 7 días sobrecuenta entradas muertas).
e. Tiers de apalancamiento extendidos {1,2,3,5,10,20,25,50,100}: una
   fracción combinada LOW_LEV_FRACTION va a 1x/2x/3x y los pesos
   calibrados 5x–100x de la v1 se reescalan proporcionalmente al
   resto. La fracción se probó en 30%/45%/60% en el backtest de
   comparar.py (ver comparacion-v1-v11.md); ojo: elegirla con los
   mismos 2 puntos del backtest es ajuste in-sample.
f. Filtro de posiciones vivas: una posición (hora de entrada,
   apalancamiento) solo cuenta si el precio no cruzó su precio de
   liquidación en las horas posteriores a su entrada (mínimos/máximos
   horarios). Sin esto, tras una caída la ventana larga atribuye OI
   actual a longs que ya fueron liquidados. La masa muerta se
   redistribuye entre las posiciones vivas de cada lado (long/short
   por separado), conservando el OI total y el reparto 50/50.

Se mantiene de la v1: precio CoinGecko (fallback OKX), OI público de
OKX/Binance/Bybit/Hyperliquid (desde esta VM solo responde OKX),
margen de mantenimiento 0.4%, LONG_SHORT 0.50, bandas de $500 en
±10% del precio, solo librería estándar, sin claves.

Límites honestos (v1.1)
-----------------------
- Sigue siendo un modelo estimado, no órdenes reales.
- Solo OKX responde desde esta VM: los $M absolutos están
  subestimados; la dirección y los ratios son lo comparable.
- La serie Rubik es un agregado más amplio que el swap BTC-USDT
  (~1.62x su OI, ver calibración); aquí solo se usa el cambio
  relativo horario ΔOI/OI, donde la escala se cancela.
- El filtro de vivas usa extremos horarios posteriores a la hora de
  entrada; no ve cruces dentro de la propia hora de entrada ni
  aportes de margen (una posición que añadió margen sobrevive y el
  modelo la da por muerta: error conservador).
- Entradas y apalancamiento se siguen suponiendo independientes.
"""
import argparse, json, math, sys, time, urllib.request

HEADERS = {"User-Agent": "mapa-liquidez-btc-v13"}
TIMEOUT = 15
OKX = "https://www.okx.com"

# --- parámetros del modelo (editables) --------------------------------
MM = 0.004            # margen de mantenimiento BTC, 0.4% (igual que v1)
LONG_SHORT = 0.50     # fracción del OI que se supone long (igual que v1)
WINDOW_DAYS = 7.7      # ventana de entradas por defecto (--dias)
HALF_LIFE_H = 133.0    # vida media del decaimiento por antigüedad (horas)

# Pesos calibrados 5x-100x de la v1 (5 dic 2026, ver
# calibracion-lev-weights.md). En la v1.1 se reescalan por
# (1 - LOW_LEV_FRACTION); no se recalibraron.
LEV_WEIGHTS_CAL = {5: 0.140, 10: 0.125, 20: 0.230,
                   25: 0.130, 50: 0.187, 100: 0.188}
# Fracción combinada del OI en apalancamiento bajo (1x/2x/3x).
# Probada en 0.30/0.45/0.60 contra las caídas del 3-4 dic 2026
# (comparar.py, comparacion-v1-v11.md). Elegido 0.45: corta el error
# de nivel de ~3.85x (v1) a 2.07x/1.48x sin irse al extremo del rango
# probado; el 0.60 ajusta mejor el nivel in-sample (1.40x/0.94x)
# pero subpredice si la participación real de OKX supera el 10%
# estimado. Ojo: elegirla con los mismos 2 puntos del backtest es
# ajuste in-sample; la comparación out-of-sample será el próximo
# evento de liquidaciones.
LOW_LEV_FRACTION = 0.681  # Optuna regularizado 11 dic 2026; ver propuesta-general-y-variantes.md
# Reparto de la fracción baja entre 1x/2x/3x (supuesto: quien usa
# apalancamiento bajo en perps tiende a usar algo, no 1x puro).
LOW_LEV_SPLIT = {1: 0.25, 2: 0.35, 3: 0.40}
# Estado vigente aplicado (datos/parametros_vigentes.json);
# sin ese archivo quedan las constantes históricas de arriba.
try:
    from parametros import cargar as _cargar_params
    _P, PARAMS_FECHA = _cargar_params("v1.3")
except Exception:
    _P, PARAMS_FECHA = {}, None
LOW_LEV_FRACTION = _P.get("low_frac", LOW_LEV_FRACTION)
HALF_LIFE_H = _P.get("half_life_h", HALF_LIFE_H)
WINDOW_DAYS = _P.get("window_days", WINDOW_DAYS)

# Ponderación por ΔOI: f(r) = clamp(1 + DOI_K * r, DOI_FLOOR, DOI_CAP)
# con r = ΔOI/OI horario (serie Rubik). En la ventana del backtest
# (26 nov-4 dic 2026) el |r| mediano horario fue 0.32%, p10 -0.69%,
# p90 +0.76%: con DOI_K=50 el factor típico va de ~0.85 a ~1.15, y en
# horas de desplome de OI (r de -2% o menos, p. ej. -6.3% el 3 dic
# 10:00 UTC) cae al piso. El piso es > 0 a propósito: aunque el OI
# total baje en una hora, igual se abren posiciones nuevas; esa hora
# cuenta menos, no cero. El tope evita que una hora de salto de OI
# domine la distribución.
DOI_K = 50.0
DOI_FLOOR = 0.25
DOI_CAP = 3.0


def lev_weights(low_frac=LOW_LEV_FRACTION):
    """Pesos completos {1,2,3,5,10,20,25,50,100} que suman 1.0."""
    w = {lev: low_frac * s for lev, s in LOW_LEV_SPLIT.items()}
    for lev, cw in LEV_WEIGHTS_CAL.items():
        w[lev] = (1.0 - low_frac) * cw
    return w


def doi_factor(r):
    """Factor de ponderación por cambio relativo horario del OI."""
    return max(DOI_FLOOR, min(DOI_CAP, 1.0 + DOI_K * r))


def get_json(url, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={**HEADERS, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode())


def fetch_price():
    # CoinGecko, sin clave (igual que v1)
    try:
        d = get_json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")
        return float(d["bitcoin"]["usd"]), "CoinGecko"
    except Exception as e:
        print(f"[aviso] CoinGecko falló: {e}", file=sys.stderr)
    try:
        d = get_json(f"{OKX}/api/v5/market/ticker?instId=BTC-USDT-SWAP")
        return float(d["data"][0]["last"]), "OKX ticker"
    except Exception as e:
        print(f"[aviso] OKX ticker falló: {e}", file=sys.stderr)
    raise SystemExit("No se pudo obtener el precio BTC de ninguna fuente.")


def fetch_oi(px):
    """Devuelve {exchange: OI en USD}. Cada fuente es opcional (igual que v1)."""
    oi = {}
    try:
        d = get_json(f"{OKX}/api/v5/public/open-interest?instId=BTC-USDT-SWAP")
        oi["OKX"] = float(d["data"][0]["oiUsd"])
    except Exception as e:
        print(f"[aviso] OKX OI falló: {e}", file=sys.stderr)
    try:
        d = get_json("https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT")
        oi["Binance"] = float(d["openInterest"]) * px
    except Exception as e:
        print(f"[aviso] Binance OI falló (geo-bloqueo frecuente): {e}", file=sys.stderr)
    try:
        d = get_json("https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=5min&limit=1")
        oi["Bybit"] = float(d["result"]["list"][0]["openInterest"]) * px
    except Exception as e:
        print(f"[aviso] Bybit OI falló: {e}", file=sys.stderr)
    try:
        d = get_json("https://api.hyperliquid.xyz/info", method="POST",
                     payload={"type": "metaAndAssetCtxs"})
        ctx = {a["name"]: c for a, c in zip(d[0]["universe"], d[1])}
        oi["Hyperliquid"] = float(ctx["BTC"]["openInterest"]) * px
    except Exception as e:
        print(f"[aviso] Hyperliquid OI falló: {e}", file=sys.stderr)
    return oi


def fetch_candles_range(start_ms, end_ms):
    """Velas 1H BTC-USDT-SWAP en [start_ms, end_ms), paginado de a 100.
    OKX history-candles: after=X devuelve velas más viejas que X y
    before=Y más nuevas que Y; para [s, e) se pide after=e, before=s-1.
    Devuelve filas [ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm]
    ordenadas de vieja a nueva, sin duplicados."""
    rows = {}
    e = end_ms
    while e > start_ms:
        s = max(start_ms, e - 100 * 3600 * 1000)
        url = (f"{OKX}/api/v5/market/history-candles?instId=BTC-USDT-SWAP"
               f"&bar=1H&after={e}&before={s - 1}&limit=100")
        d = get_json(url)
        data = d.get("data", [])
        if not data:
            break
        for r in data:
            ts = int(r[0])
            if start_ms <= ts < end_ms:
                rows[ts] = r
        e = s
    return [rows[ts] for ts in sorted(rows)]


def fetch_rubik_oi():
    """Serie horaria de OI Rubik (OKX, ccy=BTC): {ts_ms: oi_usd}.
    Devuelve {} si falla (la ponderación por ΔOI queda neutra, f=1)."""
    try:
        d = get_json(f"{OKX}/api/v5/rubik/stat/contracts/open-interest-volume"
                     f"?instType=SWAP&uly=BTC-USDT&period=1H&ccy=BTC&limit=100")
        return {int(ts): float(oi) for ts, oi, vol in d["data"]}
    except Exception as e:
        print(f"[aviso] serie Rubik OI falló, ΔOI neutro (f=1): {e}",
              file=sys.stderr)
        return {}


def build_entries(candles, rubik, ref_ms, half_life_h=HALF_LIFE_H):
    """Distribución de entradas v1.1.

    Devuelve [(ts_ms, precio_tipico, share)] con shares que suman 1.
    Peso de cada hora = volumen (BTC) × f(ΔOI/OI) × decaimiento, donde
    el decaimiento es 0.5 ** (antigüedad_h / half_life_h) con la
    antigüedad medida desde el punto medio de la vela hasta ref_ms.
    Si falta el dato Rubik de una hora (o de la anterior), f = 1.
    """
    raw = []
    for r in candles:
        ts = int(r[0])
        h, l, c = float(r[2]), float(r[3]), float(r[4])
        vol = float(r[6])  # volCcy, en BTC (igual que v1)
        tp = (h + l + c) / 3.0
        f = 1.0
        if rubik and ts in rubik and (ts - 3600000) in rubik \
                and rubik[ts - 3600000] > 0:
            r_oi = (rubik[ts] - rubik[ts - 3600000]) / rubik[ts - 3600000]
            f = doi_factor(r_oi)
        age_h = max(0.0, (ref_ms - (ts + 1800000)) / 3600000.0)
        decay = 0.5 ** (age_h / half_life_h)
        raw.append((ts, tp, vol * f * decay))
    tot = sum(w for _, _, w in raw)
    if tot <= 0:
        return []
    return [(ts, tp, w / tot) for ts, tp, w in raw]


def _suffix_extremes(candles):
    """Para cada índice i: mínimo low y máximo high de las velas
    posteriores a i (i+1..fin). Devuelve (suf_min_low, suf_max_high)
    con None donde no hay velas posteriores."""
    n = len(candles)
    suf_min = [None] * n
    suf_max = [None] * n
    cur_min = cur_max = None
    for i in range(n - 1, -1, -1):
        suf_min[i] = cur_min
        suf_max[i] = cur_max
        lo, hi = float(candles[i][3]), float(candles[i][2])
        cur_min = lo if cur_min is None else min(cur_min, lo)
        cur_max = hi if cur_max is None else max(cur_max, hi)
    return suf_min, suf_max


def position_masses(entries, candles, weights, alive_filter=True):
    """Masa (fracción del OI de cada lado) por posición viva.

    Devuelve (long_mass, short_mass): listas paralelas a entries de
    dicts {lev: masa}, donde la masa total de cada lado suma 1.
    Con alive_filter, una posición cuenta solo si el precio no cruzó
    su liquidación en las horas posteriores a su entrada, y la masa
    muerta se redistribuye entre las vivas de su lado (renormaliza).
    Sin filtro, masa = share × peso, como en la v1.
    """
    idx = {int(r[0]): i for i, r in enumerate(candles)}
    suf_min, suf_max = _suffix_extremes(candles)
    long_mass, short_mass = [], []
    tot_l = tot_s = 0.0
    for ts, tp, share in entries:
        i = idx.get(ts)
        lm, sm = {}, {}
        for lev, w in weights.items():
            liq_l = tp * (1 - 1 / lev + MM)
            liq_s = tp * (1 + 1 / lev - MM)
            alive_l = alive_s = True
            if alive_filter and i is not None:
                if suf_min[i] is not None and suf_min[i] <= liq_l:
                    alive_l = False
                if suf_max[i] is not None and suf_max[i] >= liq_s:
                    alive_s = False
            lm[lev] = share * w if alive_l else 0.0
            sm[lev] = share * w if alive_s else 0.0
            tot_l += lm[lev]
            tot_s += sm[lev]
        long_mass.append(lm)
        short_mass.append(sm)
    # Renormalizar cada lado a 1: el OI actual es, por definición,
    # solo posiciones vivas; la masa muerta se reparte entre vivas.
    if tot_l > 0:
        for lm in long_mass:
            for lev in lm:
                lm[lev] /= tot_l
    if tot_s > 0:
        for sm in short_mass:
            for lev in sm:
                sm[lev] /= tot_s
    return long_mass, short_mass


def build_map(price, oi_usd, entries, candles, weights,
              band=500, span=0.10, alive_filter=True):
    """Bandas de $band entre price*(1-span) y price*(1+span), mismo
    formato que la v1: {banda: {"long_usd": x, "short_usd": y}}."""
    lo, hi = price * (1 - span), price * (1 + span)
    long_mass, short_mass = position_masses(entries, candles, weights,
                                            alive_filter)
    bands = {}
    for (ts, tp, share), lm, sm in zip(entries, long_mass, short_mass):
        for lev in weights:
            if lm[lev] > 0:
                liq = tp * (1 - 1 / lev + MM)
                if lo <= liq <= hi:
                    b = math.floor(liq / band) * band
                    bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                    bands[b]["long_usd"] += oi_usd * LONG_SHORT * lm[lev]
            if sm[lev] > 0:
                liq = tp * (1 + 1 / lev - MM)
                if lo <= liq <= hi:
                    b = math.floor(liq / band) * band
                    bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                    bands[b]["short_usd"] += oi_usd * (1 - LONG_SHORT) * sm[lev]
    return bands


def swept_notionals(entries, candles, oi_usd, s_open, s_low, s_high,
                    weights, alive_filter=True):
    """Nocional barrido en un día, mismo protocolo que la calibración:
    long barrido si su liquidación cae en [low, open); short barrido
    si cae en (open, high]. Devuelve (longs_usd, shorts_usd)."""
    long_mass, short_mass = position_masses(entries, candles, weights,
                                            alive_filter)
    pl = ps = 0.0
    for (ts, tp, share), lm, sm in zip(entries, long_mass, short_mass):
        for lev in weights:
            liq_l = tp * (1 - 1 / lev + MM)
            if s_low <= liq_l < s_open:
                pl += oi_usd * LONG_SHORT * lm[lev]
            liq_s = tp * (1 + 1 / lev - MM)
            if s_open < liq_s <= s_high:
                ps += oi_usd * (1 - LONG_SHORT) * sm[lev]
    return pl, ps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--band", type=int, default=500)
    ap.add_argument("--span", type=float, default=0.10)
    ap.add_argument("--dias", type=float, default=WINDOW_DAYS,
                    help="ventana de entradas en días (default 7)")
    args = ap.parse_args()

    price, price_src = fetch_price()
    oi = fetch_oi(price)
    total_oi = sum(oi.values())
    print(f"BTC ${price:,.0f}  (fuente precio: {price_src})  "
          f"{time.strftime('%Y-%m-%d %H:%M %Z')}  [v1.3]")
    print("Open interest por exchange (USD):")
    for k, v in oi.items():
        print(f"  {k:<12} ${v:,.0f}")
    if not oi:
        raise SystemExit("Sin OI de ninguna fuente: no se puede construir el mapa.")
    print(f"  TOTAL        ${total_oi:,.0f}   (si falta Binance/Bybit, el total está subestimado)")

    # Ventana de entradas: últimas N*24 horas completas.
    end_ms = int(time.time() * 1000) // 3600000 * 3600000
    start_ms = end_ms - int(args.dias * 24) * 3600000
    candles, entries = [], []
    try:
        candles = fetch_candles_range(start_ms, end_ms)
    except Exception as e:
        print(f"[aviso] velas OKX fallaron, uso entrada=precio actual: {e}",
              file=sys.stderr)
    if candles:
        rubik = fetch_rubik_oi()
        entries = build_entries(candles, rubik, end_ms)
    if not entries:
        # Fallback como la v1: entrada = precio actual.
        candles = [[end_ms - 3600000, price, price, price, price, 0, 1]]
        entries = [(end_ms - 3600000, price, 1.0)]
    weights = lev_weights()
    bands = build_map(price, total_oi, entries, candles, weights,
                      band=args.band, span=args.span)
    print(f"\nMapa estimado v1.3 — bandas de ${args.band}, ±{args.span:.0%} del precio "
          f"(longs abajo / shorts arriba, $M):")
    print(f"Entradas: {len(entries)} horas (ventana {args.dias:g} días, precio típico, "
          f"volumen×f(ΔOI)×decaimiento vida media {HALF_LIFE_H:g}h, filtro de vivas); "
          f"apalancamiento 1x-100x con {LOW_LEV_FRACTION:.0%} en 1x-3x.")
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
    print("Recuerda: modelo estimado v1.3, entradas = perfil de volumen OKX "
          f"{args.dias:g} días con ΔOI y decaimiento. No es Coinglass. Ver README.md.")
    with open("mapa_hoy_v13.json", "w") as f:
        json.dump({"version": "1.3", "price": price, "price_source": price_src,
                   "oi_usd": oi, "total_oi_usd": total_oi,
                   "band_usd": args.band, "span": args.span,
                   "window_days": args.dias, "half_life_h": HALF_LIFE_H,
                   "low_lev_fraction": LOW_LEV_FRACTION,
                   "parametros_fecha": PARAMS_FECHA,
                   "lev_weights": {str(k): v for k, v in weights.items()},
                   "entries_n": len(entries),
                   "bands": {str(k): v for k, v in sorted(bands.items())},
                   "up_usd": up, "down_usd": down,
                   "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, f, indent=2)
    print("Guardado: mapa_hoy_v13.json")


if __name__ == "__main__":
    main()
