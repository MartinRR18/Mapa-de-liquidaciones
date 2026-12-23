#!/usr/bin/env python3
"""
recolector_datos.py — Archivo histórico de variables del mapa de
liquidación BTC. Martin, 11 dic 2026.

Motivo: varias series que el modelo usa o usará no tienen historial
público largo (Bitget LS guarda ~30h; el OI por venue no tiene
historial público en casi ningún exchange). Lo que no se guarda hoy,
no se puede reconstruir mañana para backtests.

Cada corrida agrega una línea JSON a datos/historicos/snapshots.jsonl:
precio BTC, OI por venue (OKX, Hyperliquid, Bitget, BingX, Gate, HTX),
ratio long/short de cuentas (OKX, Bitget) y funding vigente (OKX 8h,
Hyperliquid 1h, crudos con su intervalo; no comparables sin normalizar).
Con --backfill descarga el
historial disponible de OKX (LS ratio y Rubik OI, ~30 días horarios)
a CSV en la misma carpeta.

Solo biblioteca estándar. Pensado para correr cada hora vía cron.
"""
import argparse
import csv
import gzip
import json
import os
import time
import urllib.request

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "datos", "historicos")
HEADERS = {"User-Agent": "mapa-liquidez-recolector/1.0"}


def get_json(url, payload=None, intentos=3):
    # Reintentos con espera: Hyperliquid falló 9 de las primeras 27
    # corridas horarias (IncompleteRead / 429) y ese historial no se
    # puede reconstruir después. Todas las llamadas son lecturas.
    data = json.dumps(payload).encode() if payload else None
    h = dict(HEADERS)
    h["Accept-Encoding"] = "gzip"
    if data:
        h["Content-Type"] = "application/json"
    ultimo_error = None
    for intento in range(intentos):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=20) as r:
                crudo = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    crudo = gzip.decompress(crudo)
                return json.loads(crudo.decode())
        except Exception as e:
            ultimo_error = e
            if intento < intentos - 1:
                espera = 20 if "429" in str(e) else 5 * (intento + 1)
                time.sleep(espera)
    raise ultimo_error


def oi_okx(precio):
    d = get_json("https://www.okx.com/api/v5/public/open-interest"
                 "?instType=SWAP&instId=BTC-USDT-SWAP")
    return float(d["data"][0]["oiUsd"])


_hl_ctx = {}


def oi_hyperliquid(precio):
    d = get_json("https://api.hyperliquid.xyz/info",
                 {"type": "metaAndAssetCtxs"}, intentos=5)
    for meta, ctx in zip(d[0]["universe"], d[1]):
        if meta["name"] == "BTC":
            # La misma respuesta trae funding y prima: se guardan para
            # funding_hyperliquid() sin una segunda llamada.
            _hl_ctx.clear()
            _hl_ctx.update(ctx)
            return float(ctx["openInterest"]) * precio
    return None


def funding_okx():
    d = get_json("https://www.okx.com/api/v5/public/funding-rate"
                 "?instId=BTC-USDT-SWAP")
    r = d["data"][0]
    return {"rate": float(r["fundingRate"]), "intervalo_h": 8,
            "funding_time_ms": int(r["fundingTime"]),
            "prev_funding_time_ms": int(r["prevFundingTime"])}


def funding_hyperliquid():
    if not _hl_ctx:
        raise RuntimeError("sin ctx de Hyperliquid en esta corrida")
    return {"rate": float(_hl_ctx["funding"]), "intervalo_h": 1,
            "premium": float(_hl_ctx["premium"])}


def oi_bitget(precio):
    d = get_json("https://api.bitget.com/api/v2/mix/market/open-interest"
                 "?symbol=BTCUSDT&productType=USDT-FUTURES")
    return float(d["data"]["openInterestList"][0]["size"]) * precio


def oi_bingx(precio):
    d = get_json("https://open-api.bingx.com/openApi/swap/v2/quote/"
                 "openInterest?symbol=BTC-USDT")
    return float(d["data"]["openInterest"])


def oi_gate(precio):
    d = get_json("https://api.gateio.ws/api/v4/futures/usdt/contracts/"
                 "BTC_USDT")
    return float(d["position_size"]) * float(d["quanto_multiplier"]) * precio


def oi_htx(precio):
    d = get_json("https://api.hbdm.com/linear-swap-api/v1/"
                 "swap_open_interest?contract_code=BTC-USDT")
    return float(d["data"][0]["value"])


def ls_okx():
    d = get_json("https://www.okx.com/api/v5/rubik/stat/contracts/"
                 "long-short-account-ratio?ccy=BTC&period=1H")
    ts, ratio = d["data"][0]
    return {"ts": int(ts), "ratio": float(ratio)}


def ls_bitget():
    d = get_json("https://api.bitget.com/api/v2/mix/market/long-short"
                 "?symbol=BTCUSDT&period=1H")
    r = d["data"][-1]
    return {"ts": int(r["ts"]), "long_ratio": float(r["longRatio"]),
            "short_ratio": float(r["shortRatio"])}


def precio_btc():
    d = get_json("https://api.coingecko.com/api/v3/simple/price"
                 "?ids=bitcoin&vs_currencies=usd")
    return float(d["bitcoin"]["usd"])


def snapshot():
    px = precio_btc()
    snap = {"ts_ms": int(time.time() * 1000), "precio": px, "oi_usd": {},
            "ls": {}, "funding": {}}
    for nombre, fn in (("okx", oi_okx), ("hyperliquid", oi_hyperliquid),
                       ("bitget", oi_bitget), ("bingx", oi_bingx),
                       ("gate", oi_gate), ("htx", oi_htx)):
        try:
            snap["oi_usd"][nombre] = fn(px)
        except Exception as e:
            snap["oi_usd"][nombre] = None
            snap.setdefault("errores", {})[nombre] = str(e)[:120]
    for nombre, fn in (("okx", ls_okx), ("bitget", ls_bitget)):
        try:
            snap["ls"][nombre] = fn()
        except Exception as e:
            snap["ls"][nombre] = None
            snap.setdefault("errores", {})[f"ls_{nombre}"] = str(e)[:120]
    for nombre, fn in (("okx", funding_okx),
                       ("hyperliquid", funding_hyperliquid)):
        try:
            snap["funding"][nombre] = fn()
        except Exception as e:
            snap["funding"][nombre] = None
            snap.setdefault("errores", {})[f"funding_{nombre}"] = str(e)[:120]
    os.makedirs(BASE, exist_ok=True)
    with open(os.path.join(BASE, "snapshots.jsonl"), "a") as f:
        f.write(json.dumps(snap) + "\n")
    return snap


def backfill():
    os.makedirs(BASE, exist_ok=True)
    d = get_json("https://www.okx.com/api/v5/rubik/stat/contracts/"
                 "long-short-account-ratio?ccy=BTC&period=1H")
    with open(os.path.join(BASE, "okx_ls_ratio_1h.csv"), "w",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts_ms", "ratio"])
        w.writerows(sorted(d["data"]))
    print(f"okx_ls_ratio_1h.csv: {len(d['data'])} puntos")
    d = get_json("https://www.okx.com/api/v5/rubik/stat/contracts/"
                 "open-interest-volume?ccy=BTC&period=1H")
    with open(os.path.join(BASE, "okx_rubik_oi_1h.csv"), "w",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts_ms", "oi", "vol"])
        w.writerows(sorted(d["data"]))
    print(f"okx_rubik_oi_1h.csv: {len(d['data'])} puntos")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--backfill", action="store_true")
    args = ap.parse_args()
    if args.backfill:
        backfill()
    snap = snapshot()
    print(json.dumps(snap, indent=1))
