#!/usr/bin/env python3
"""
hyperliquid_escaneo.py — Escaneo exacto diario de posiciones BTC en
Hyperliquid (top N carteras por valor de cuenta). Martin, 20 dic 2026.

Aprobado por Martin el 2026-12-20 como serie medida de calibración en
paralelo al mapa estimado: lee la posición real de cada cartera del
top (clearinghouseState) y agrega SOLO estadísticas: conteos,
notional long/short, cobertura vs OI, apalancamiento declarado,
cross vs isolated, distancia real a liquidación y bandas de $500 por
precio de liquidación real. NUNCA guarda direcciones de carteras.

Diseño y límites: docs/hyperliquid-escaneo-diario.md y el piloto
docs/hyperliquid-piloto-2026-12-17.md. Ritmo por defecto ~6/s, bajo
el techo documentado (1,200 peso/min/IP; clearinghouseState pesa 2,
techo teórico 600/min = 10/s). Si aparece 429/rate limit, se detiene
y reporta parcial, sin evadir el límite.

Salida: datos/historicos/hyperliquid_escaneo_<YYYY-MM-DD>.json
(escritura atómica). Si el archivo del día ya existe completo, no se
sobrescribe sin --forzar; un parcial sí se puede reemplazar.

Solo biblioteca estándar, sin claves.
"""
import argparse
import gzip
import http.client
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("America/Mexico_City")
except Exception:  # pragma: no cover - Python sin tzdata
    from datetime import timedelta, timezone
    TZ = timezone(timedelta(hours=-6), "CST")

INFO_URL = "https://api.hyperliquid.xyz/info"
LEADERBOARD_URL = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
HEADERS = {"User-Agent": "mapa-liquidez-hyperliquid-escaneo/1.0"}
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "datos", "historicos")
TIMEOUT = 20
INTENTOS = 3


class RateLimit(Exception):
    """429 / rate limit: detener el escaneo y reportar parcial."""


def _leer_json(req, timeout=TIMEOUT):
    with urllib.request.urlopen(req, timeout=timeout) as r:
        crudo = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or crudo[:2] == b"\x1f\x8b":
            crudo = gzip.decompress(crudo)
        return json.loads(crudo.decode())


def post_info(payload, intentos=INTENTOS):
    """POST a /info con reintentos acotados ante fallos transitorios.

    Un 429 NO se reintenta: se propaga como RateLimit para detener el
    escaneo (reportar parcial, no evadir el límite).
    """
    data = json.dumps(payload).encode()
    h = dict(HEADERS)
    h["Accept-Encoding"] = "gzip"
    h["Content-Type"] = "application/json"
    ultimo = None
    for intento in range(intentos):
        try:
            req = urllib.request.Request(INFO_URL, data=data, headers=h)
            return _leer_json(req)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise RateLimit("HTTP 429 en /info")
            ultimo = e
        except (urllib.error.URLError, http.client.IncompleteRead,
                ConnectionError, TimeoutError, gzip.BadGzipFile,
                json.JSONDecodeError) as e:
            ultimo = e
        if intento < intentos - 1:
            time.sleep(2 * (intento + 1))
    raise ultimo


def descargar_leaderboard():
    """Universo de carteras ordenado por valor de cuenta descendente.

    Devuelve (direcciones_top_en_memoria, total, valor_minimo_del_top).
    Las direcciones viven solo en memoria durante la corrida; jamás se
    escriben en la salida.
    """
    h = dict(HEADERS)
    h["Accept-Encoding"] = "gzip"
    ultimo = None
    for intento in range(INTENTOS):
        try:
            req = urllib.request.Request(LEADERBOARD_URL, headers=h)
            d = _leer_json(req, timeout=120)
            break
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise RateLimit("HTTP 429 en leaderboard")
            ultimo = e
        except (urllib.error.URLError, http.client.IncompleteRead,
                ConnectionError, TimeoutError, gzip.BadGzipFile,
                json.JSONDecodeError) as e:
            ultimo = e
        if intento < INTENTOS - 1:
            time.sleep(5 * (intento + 1))
    else:
        raise ultimo
    filas = d.get("leaderboardRows", []) if isinstance(d, dict) else d
    pares = []
    for f in filas:
        try:
            pares.append((float(f["accountValue"]), f["ethAddress"]))
        except (KeyError, TypeError, ValueError):
            continue
    pares.sort(key=lambda p: p[0], reverse=True)
    return pares, len(filas)


def mark_y_oi_btc():
    d = post_info({"type": "metaAndAssetCtxs"})
    for meta, ctx in zip(d[0]["universe"], d[1]):
        if meta["name"] == "BTC":
            mark = float(ctx["markPx"])
            oi_btc = float(ctx["openInterest"])
            return mark, oi_btc, oi_btc * mark
    raise RuntimeError("BTC no apareció en metaAndAssetCtxs")


def bucket_apalancamiento(valor):
    if valor <= 3:
        return "1x-3x"
    if valor <= 10:
        return "4x-10x"
    if valor <= 20:
        return "11x-20x"
    if valor <= 40:
        return "21x-40x"
    return ">40x"


def pct(parte, total):
    return round(100.0 * parte / total, 2) if total > 0 else None


def escanear(direcciones, ritmo, mark):
    """Lee clearinghouseState de cada cartera y agrega posiciones BTC."""
    agg = {
        "carteras_leidas": 0,
        "carteras_fallidas": 0,
        "errores_por_tipo": {},
        "rate_limit": False,
        "posiciones": {"long": 0, "short": 0},
        "notional_usd": {"long": 0.0, "short": 0.0},
        "apalancamiento_declarado_usd": {
            b: 0.0 for b in ("1x-3x", "4x-10x", "11x-20x", "21x-40x", ">40x")},
        "margen_usd": {"cross": 0.0, "isolated": 0.0, "otro": 0.0},
        "_dist_pond": {"long": [0.0, 0.0], "short": [0.0, 0.0]},  # [suma dist*notional, notional]
        "_cerca_usd": {2: 0.0, 5: 0.0, 10: 0.0},
        "_sin_liq_usd": 0.0,
        "_con_liq_usd": 0.0,
        "bandas_500": {},  # banda -> {"long_usd":, "short_usd":}
        "_fuera_15pct_usd": {"long": 0.0, "short": 0.0},
    }
    intervalo = 1.0 / ritmo if ritmo > 0 else 0.0
    proxima = time.monotonic()
    for direccion in direcciones:
        espera = proxima - time.monotonic()
        if espera > 0:
            time.sleep(espera)
        proxima = max(proxima + intervalo, time.monotonic())
        try:
            estado = post_info({"type": "clearinghouseState",
                                "user": direccion})
        except RateLimit:
            agg["rate_limit"] = True
            break
        except Exception as e:  # fallo acotado: se cuenta y se sigue
            agg["carteras_fallidas"] += 1
            tipo = type(e).__name__
            agg["errores_por_tipo"][tipo] = agg["errores_por_tipo"].get(tipo, 0) + 1
            continue
        agg["carteras_leidas"] += 1
        for ap in estado.get("assetPositions", []):
            pos = ap.get("position", {})
            if pos.get("coin") != "BTC":
                continue
            try:
                szi = float(pos["szi"])
            except (KeyError, TypeError, ValueError):
                continue
            if szi == 0:
                continue
            lado = "long" if szi > 0 else "short"
            try:
                notional = abs(float(pos["positionValue"]))
            except (KeyError, TypeError, ValueError):
                notional = abs(szi) * mark
            agg["posiciones"][lado] += 1
            agg["notional_usd"][lado] += notional
            lev = pos.get("leverage") or {}
            try:
                agg["apalancamiento_declarado_usd"][
                    bucket_apalancamiento(float(lev["value"]))] += notional
            except (KeyError, TypeError, ValueError):
                pass
            tipo_margen = lev.get("type")
            agg["margen_usd"][tipo_margen if tipo_margen in ("cross", "isolated")
                              else "otro"] += notional
            liq = pos.get("liquidationPx")
            if liq is None:
                agg["_sin_liq_usd"] += notional
                continue
            try:
                liq = float(liq)
            except (TypeError, ValueError):
                agg["_sin_liq_usd"] += notional
                continue
            agg["_con_liq_usd"] += notional
            dist_pct = abs(liq - mark) / mark * 100.0
            d = agg["_dist_pond"][lado]
            d[0] += dist_pct * notional
            d[1] += notional
            for umbral in (2, 5, 10):
                if dist_pct < umbral:
                    agg["_cerca_usd"][umbral] += notional
            if abs(liq - mark) <= 0.15 * mark:
                banda = str(int(math.floor(liq / 500.0) * 500))
                b = agg["bandas_500"].setdefault(
                    banda, {"long_usd": 0.0, "short_usd": 0.0})
                b[lado + "_usd"] += notional
            else:
                agg["_fuera_15pct_usd"][lado] += notional
    return agg


def redondear(obj):
    if isinstance(obj, float):
        return round(obj, 2)
    if isinstance(obj, dict):
        return {k: redondear(v) for k, v in obj.items()}
    return obj


def construir_salida(agg, meta):
    total = agg["notional_usd"]["long"] + agg["notional_usd"]["short"]
    oi_usd = meta["oi_usd_una_cara"]
    dist = {}
    for lado in ("long", "short"):
        suma, notional = agg["_dist_pond"][lado]
        dist[lado] = round(suma / notional, 2) if notional > 0 else None
    suma_tot = sum(v[0] for v in agg["_dist_pond"].values())
    not_tot = sum(v[1] for v in agg["_dist_pond"].values())
    dist["total"] = round(suma_tot / not_tot, 2) if not_tot > 0 else None
    salida = dict(meta)
    salida.update({
        "completo": (not agg["rate_limit"]
                     and agg["carteras_leidas"] + agg["carteras_fallidas"]
                     >= meta["top_solicitado"]),
        "rate_limit": agg["rate_limit"],
        "carteras_leidas": agg["carteras_leidas"],
        "carteras_fallidas": agg["carteras_fallidas"],
        "errores_por_tipo": agg["errores_por_tipo"],
        "posiciones_btc": agg["posiciones"],
        "notional_usd": {**agg["notional_usd"], "total": total},
        # Cobertura: notional de ambas caras contra el OI total de
        # ambas caras (2 x OI de una cara), como en el piloto.
        "cobertura_pct_oi_ambas_caras": pct(total, 2 * oi_usd),
        "cobertura_long_pct_oi_una_cara": pct(agg["notional_usd"]["long"], oi_usd),
        "cobertura_short_pct_oi_una_cara": pct(agg["notional_usd"]["short"], oi_usd),
        "apalancamiento_declarado": {
            b: {"usd": v, "pct_notional": pct(v, total)}
            for b, v in agg["apalancamiento_declarado_usd"].items()},
        "margen": {
            t: {"usd": v, "pct_notional": pct(v, total)}
            for t, v in agg["margen_usd"].items()},
        "distancia_liquidacion_pct_ponderada": dist,
        "notional_cerca_liquidacion": {
            f"menor_{u}pct": {"usd": agg["_cerca_usd"][u],
                              "pct_notional_total": pct(agg["_cerca_usd"][u], total)}
            for u in (2, 5, 10)},
        "notional_sin_liquidation_px": {
            "usd": agg["_sin_liq_usd"],
            "pct_notional_total": pct(agg["_sin_liq_usd"], total)},
        "notional_con_liquidation_px_usd": agg["_con_liq_usd"],
        "bandas_500_liquidacion_real_pm15pct": dict(
            sorted(agg["bandas_500"].items(), key=lambda kv: int(kv[0]))),
        "notional_fuera_pm15pct_usd": agg["_fuera_15pct_usd"],
        "nota": ("Agregados de posiciones BTC reales del top por valor de "
                 "cuenta en Hyperliquid; sin direcciones. Un solo exchange, "
                 "sesgo a carteras grandes; margen cruzado desacopla "
                 "apalancamiento declarado de distancia a liquidación. "
                 "Ver docs/hyperliquid-escaneo-diario.md."),
    })
    return redondear(salida)


def escribir_atomico(ruta, datos):
    carpeta = os.path.dirname(os.path.abspath(ruta))
    os.makedirs(carpeta, exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, ruta)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Escaneo exacto diario de posiciones BTC en Hyperliquid "
                    "(top por valor de cuenta, solo agregados).")
    ap.add_argument("--top", type=int, default=5000,
                    help="carteras a escanear (default 5000)")
    ap.add_argument("--ritmo", type=float, default=6.0,
                    help="llamadas por segundo (default 6; techo teórico 10)")
    ap.add_argument("--salida", default=None,
                    help="ruta JSON de salida (default datos/historicos/"
                         "hyperliquid_escaneo_<fecha>.json)")
    ap.add_argument("--forzar", action="store_true",
                    help="sobrescribir aunque el archivo del día esté completo")
    args = ap.parse_args(argv)
    if args.top <= 0 or args.ritmo <= 0:
        ap.error("--top y --ritmo deben ser positivos")

    inicio = datetime.now(TZ)
    ruta = args.salida or os.path.join(
        BASE, f"hyperliquid_escaneo_{inicio:%Y-%m-%d}.json")
    if os.path.exists(ruta) and not args.forzar:
        try:
            with open(ruta, encoding="utf-8") as f:
                previo = json.load(f)
        except (OSError, json.JSONDecodeError):
            previo = {}
        if previo.get("completo"):
            print(f"Ya existe escaneo completo del día en {ruta}; "
                  "no se sobrescribe (usa --forzar).")
            return 0

    t0 = time.monotonic()
    try:
        mark, oi_btc, oi_usd = mark_y_oi_btc()
        pares, total_universo = descargar_leaderboard()
    except RateLimit as e:
        print(f"Rate limit antes de escanear ({e}); no se escribió nada.",
              file=sys.stderr)
        return 2
    top = pares[:args.top]
    direcciones = [dir_ for _, dir_ in top]
    agg = escanear(direcciones, args.ritmo, mark)
    fin = datetime.now(TZ)
    try:
        mark_fin, _, _ = mark_y_oi_btc()
    except Exception:
        mark_fin = None
    meta = {
        "fecha": f"{inicio:%Y-%m-%d}",
        "inicio": inicio.isoformat(timespec="seconds"),
        "fin": fin.isoformat(timespec="seconds"),
        "duracion_seg": round(time.monotonic() - t0, 1),
        "zona_horaria": "America/Mexico_City",
        "top_solicitado": len(direcciones),
        "universo_leaderboard": total_universo,
        "valor_cuenta_minimo_top_usd": round(top[-1][0], 2) if top else None,
        "ritmo_llamadas_por_seg": args.ritmo,
        "mark_btc_usd": mark,
        "mark_btc_fin_usd": mark_fin,
        "oi_btc_una_cara": oi_btc,
        "oi_usd_una_cara": oi_usd,
    }
    salida = construir_salida(agg, meta)
    escribir_atomico(ruta, salida)

    n = salida["notional_usd"]
    print(f"Escaneo Hyperliquid {'completo' if salida['completo'] else 'PARCIAL'}: "
          f"{salida['carteras_leidas']}/{meta['top_solicitado']} carteras leídas"
          f" ({salida['carteras_fallidas']} fallidas"
          f"{', RATE LIMIT' if salida['rate_limit'] else ''}) "
          f"en {meta['duracion_seg']:.0f}s, mark BTC ${mark:,.0f}.")
    print(f"Posiciones BTC: {salida['posiciones_btc']['long']} long "
          f"(${n['long']/1e6:,.1f}M) / {salida['posiciones_btc']['short']} short "
          f"(${n['short']/1e6:,.1f}M); cobertura "
          f"{salida['cobertura_pct_oi_ambas_caras']}% del OI (ambas caras).")
    print(f"Guardado: {ruta}")
    return 0 if salida["completo"] else 2


if __name__ == "__main__":
    sys.exit(main())
