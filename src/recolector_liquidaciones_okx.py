#!/usr/bin/env python3
"""
Recolector ligero de liquidaciones REALES de BTC en OKX (30 dic 2026).

Fuente: GET https://www.okx.com/api/v5/public/liquidation-orders
        ?instType=SWAP&instFamily=BTC-USDT&state=filled&limit=100
Publico, sin claves. Cada evento trae: bkPx (precio de bancarrota, el
precio al que la posicion se quedo sin margen; no es el precio exacto
de ejecucion), sz (tamano en CONTRATOS; 1 contrato BTC-USDT-SWAP =
0.01 BTC, ctVal verificado en /public/instruments), posSide (long o
short liquidado), side (lado de la orden forzada: sell si era long,
buy si era short), ts (ms). Nocional USD = sz * 0.01 * bkPx.

Limites honestos de la fuente:
  - OKX declara que este registro/canal NO representa el total de
    liquidaciones del exchange: lo recolectado es un piso.
  - El REST solo retiene ~24 h (verificado 5 dic 2026 en calibracion.py
    y de nuevo el 30 dic: paginando hacia atras se llega a ~24 h).
    Si el recolector se apaga mas de 24 h, ese hueco no se reconstruye.
  - Hay tambien canal websocket publico (liquidation-orders, instType
    SWAP en wss://ws.okx.com:8443/ws/v5/public) para tiempo real de
    verdad; este recolector usa REST porque con una consulta por
    minuto sobra para absorcion por banda y es mas simple de operar
    (sin conexion permanente). WS y REST no coinciden del todo: cada
    uno trae eventos que el otro no (observado por terceros, ver
    docs/liquidaciones-tiempo-real-y-centro-masa-2026-12-30.md).

Comportamiento:
  - Sin --bucle: una pasada. Pagina hacia atras (after=<ts mas viejo>,
    max --max-paginas, 1 peticion/segundo) hasta cubrir --desde o
    llegar a lo ya guardado, deduplica contra el JSONL existente y
    agrega solo eventos nuevos a datos/liquidaciones_okx_btc.jsonl.
  - Con --bucle N: repite cada N segundos (minimo 30). Pensado para
    correrlo a mano o desde el tablero; NO se instala solo como
    servicio/cron (eso lo decide Martin).
  - Ante HTTP 429 o error de red: se detiene la pasada y se reporta;
    no reintenta en caliente (regla de la casa con rate limits).
  - No guarda direcciones ni datos de cuentas: el endpoint publico no
    los trae.

Uso:
  python3 src/recolector_liquidaciones_okx.py                  # desde la ultima foto 20:00 v1.2
  python3 src/recolector_liquidaciones_okx.py --desde 2026-12-30T02:00:00Z
  python3 src/recolector_liquidaciones_okx.py --bucle 60
Solo libreria estandar, sin claves.
"""
import argparse, glob, json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(BASE, "datos", "liquidaciones_okx_btc.jsonl")
URL = ("https://www.okx.com/api/v5/public/liquidation-orders"
       "?instType=SWAP&instFamily=BTC-USDT&state=filled&limit=100")
CT_VAL_BTC = 0.01  # ctVal de BTC-USDT-SWAP (verificado 30 dic 2026)
HEADERS = {"User-Agent": "mapa-liquidez-btc-recolector-liquidaciones"}


class RateLimit(Exception):
    pass


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise RateLimit("HTTP 429 de OKX: alto, no se reintenta")
        raise


def clave(r):
    return (r["ts_ms"], r["pos_side"], r["bk_px"], r["sz_contratos"])


def cargar_existentes(path):
    claves, max_ts = set(), None
    if os.path.exists(path):
        with open(path) as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    r = json.loads(linea)
                except ValueError:
                    continue
                claves.add(clave(r))
                max_ts = max(max_ts or 0, int(r["ts_ms"]))
    return claves, max_ts


def normalizar(det):
    bk = float(det["bkPx"]); sz = float(det["sz"])
    return {
        "ts_ms": int(det["ts"]),
        "exchange": "okx",
        "inst_id": "BTC-USDT-SWAP",
        "pos_side": det["posSide"],          # long | short liquidado
        "side_orden_forzada": det["side"],   # sell si long, buy si short
        "bk_px": bk,
        "sz_contratos": sz,
        "notional_usd": sz * CT_VAL_BTC * bk,
        "fuente": "rest_public_liquidation_orders",
    }


def pasada(desde_ms, salida=SALIDA, max_paginas=30, pausa_s=1.0):
    """Una pasada de recoleccion. Devuelve (nuevos, paginas, nota)."""
    existentes, _ = cargar_existentes(salida)
    nuevos, paginas, after, nota = [], 0, None, "ok"
    while paginas < max_paginas:
        url = URL + (f"&after={after}" if after else "")
        d = get_json(url)
        paginas += 1
        if d.get("code") != "0":
            nota = f"OKX code={d.get('code')} msg={d.get('msg')}"
            break
        detalles = d["data"][0]["details"] if d.get("data") else []
        if not detalles:
            nota = "sin mas datos (fin de la retencion ~24h o de la ventana)"
            break
        nuevos_pagina = 0
        for det in detalles:
            r = normalizar(det)
            if r["ts_ms"] >= desde_ms and clave(r) not in existentes:
                nuevos.append(r)
                existentes.add(clave(r))
                nuevos_pagina += 1
        if nuevos_pagina == 0 and existentes:
            # Ya cubierto: los eventos nuevos solo entran por arriba.
            # (Si una pasada anterior quedo cortada por --max-paginas,
            # borrar el JSONL o subir el tope para rellenar el hueco.)
            break
        mas_viejo = min(int(x["ts"]) for x in detalles)
        if mas_viejo < desde_ms:
            break
        after = mas_viejo
        time.sleep(pausa_s)
    else:
        nota = f"tope de {max_paginas} paginas alcanzado; puede faltar ventana"
    if nuevos:
        nuevos.sort(key=lambda r: r["ts_ms"])
        os.makedirs(os.path.dirname(salida), exist_ok=True)
        with open(salida, "a") as f:
            for r in nuevos:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return nuevos, paginas, nota


def desde_ultima_foto():
    cands = sorted(glob.glob(os.path.join(
        BASE, "datos", "snapshots", "mapa_snapshot_*_2000_v12.json")))
    if not cands:
        return int((time.time() - 24 * 3600) * 1000)
    with open(cands[-1]) as f:
        foto = json.load(f)
    g = foto.get("generated", "")
    try:
        return int(datetime.strptime(g, "%Y-%m-%dT%H:%M:%S%z").timestamp() * 1000)
    except ValueError:
        return int((time.time() - 24 * 3600) * 1000)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Liquidaciones reales OKX BTC")
    ap.add_argument("--desde", default=None,
                    help="ISO UTC, ej. 2026-12-30T02:00:00Z (default: ultima foto v1.2)")
    ap.add_argument("--salida", default=SALIDA)
    ap.add_argument("--max-paginas", type=int, default=30)
    ap.add_argument("--bucle", type=int, default=0,
                    help="repetir cada N segundos (min 30); 0 = una pasada")
    a = ap.parse_args(argv)
    if a.desde:
        desde_ms = int(datetime.strptime(
            a.desde, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc).timestamp() * 1000)
    else:
        desde_ms = desde_ultima_foto()
    while True:
        try:
            nuevos, paginas, nota = pasada(desde_ms, a.salida, a.max_paginas)
        except RateLimit as e:
            print(f"ALTO: {e}. No se escribio nada en esta pasada.")
            return 2
        except Exception as e:  # red u otro: reportar y parar la pasada
            print(f"Error de recoleccion: {e!r}. Pasada abortada.")
            return 1
        total = sum(r["notional_usd"] for r in nuevos)
        print(f"{datetime.now(timezone.utc).isoformat()}  paginas={paginas}  "
              f"nuevos={len(nuevos)}  nocional_nuevo=${total:,.0f}  ({nota})")
        if not a.bucle:
            return 0
        time.sleep(max(30, a.bucle))


if __name__ == "__main__":
    sys.exit(main())
