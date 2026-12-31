#!/usr/bin/env python3
"""
Centro de masa de liquidez + absorcion real por banda (30 dic 2026).

Que hace, en palabras simples:
  - Toma una foto congelada del mapa (default: la ultima v1.2 de
    datos/snapshots/) y resume donde esta concentrada la masa estimada
    de liquidaciones arriba (shorts, se liquidan si el precio sube) y
    abajo (longs, se liquidan si baja).
  - Si existe el registro de liquidaciones reales de OKX
    (datos/liquidaciones_okx_btc.jsonl, lo llena
    recolector_liquidaciones_okx.py), suma lo realmente liquidado
    desde la hora de la foto, banda por banda, y lo compara contra lo
    estimado: eso es la "absorcion" (cuanto de la masa estimada de esa
    banda ya se ejecuto de verdad).

Formulas (por lado; nivel = centro de la banda = clave + band/2, porque
la clave es el piso: banda [clave, clave+500) ):
  centro_masa      = SUM(masa_banda * nivel_banda) / SUM(masa_banda)
  distancia        = centro_masa - precio_de_la_foto   (con signo)
  momento_lado     = SUM(masa_banda * |nivel_banda - precio|)   [USD * $]
  tiron_neto_$     = (momento_arriba - momento_abajo)
                     / (masa_arriba + masa_abajo)
                     >0: el centro neto de la masa esta arriba del
                     precio; <0: abajo. Es un resumen de donde pesa
                     mas la masa, NO una prediccion de direccion.
  indice_neto      = (momento_arriba - momento_abajo)
                     / (momento_arriba + momento_abajo)   en [-1, 1]

Avisos honestos:
  - El centro de masa esconde la forma: dos imanes separados pueden
    promediar un centro donde no hay casi nada. Por eso tambien se
    reportan la banda iman (la de mas masa) de cada lado y la masa
    dentro de +-1%/2%/3% del precio (la cercana es la que un
    movimiento chico puede barrer; la lejana infla el momento).
  - La foto envejece: posiciones nuevas entran y otras cierran sin
    liquidarse. "Restante estimado" = max(0, estimado - real) es solo
    una cota de lectura, no la masa viva real.
  - Escala: la foto v1.2 de esta VM usa solo OI de OKX, asi que
    compararla contra liquidaciones reales SOLO de OKX es manzana con
    manzana en escala. Contra el mercado completo (Binance/Bybit/
    Hyperliquid) la masa estimada esta subestimada.
  - OKX declara que su canal/registro de liquidaciones no representa
    el total de liquidaciones del exchange: lo real medido aqui es un
    piso, no el total.

Uso:
  python3 src/centro_masa.py                  # ultima foto v1.2
  python3 src/centro_masa.py --foto datos/snapshots/mapa_snapshot_2026-12-29_2000_v12.json
  python3 src/centro_masa.py --precio-actual 48800   # distancias tambien desde precio vivo (manual)
  python3 src/centro_masa.py --json datos/centro_masa_ultimo.json
Solo libreria estandar, sin claves, sin red (la red la hace el recolector).
"""
import argparse, glob, json, math, os, sys
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP_DIR = os.path.join(BASE, "datos", "snapshots")
LIQ_PATH = os.path.join(BASE, "datos", "liquidaciones_okx_btc.jsonl")


def ultima_foto(version="v12"):
    cands = sorted(glob.glob(os.path.join(
        SNAP_DIR, f"mapa_snapshot_*_2000_{version}.json")))
    if not cands:
        raise SystemExit(f"No hay fotos *_2000_{version}.json en {SNAP_DIR}")
    return cands[-1]


def bandas_lado(foto, campo):
    """[(nivel_centro, masa_usd)] con masa > 0 para long_usd/short_usd."""
    band = float(foto.get("band_usd", 500))
    out = []
    for clave, v in foto["bands"].items():
        masa = float(v.get(campo, 0.0))
        if masa > 0:
            out.append((float(clave) + band / 2.0, masa))
    return sorted(out)


def resumen_lado(bandas, precio):
    # bandas: (nivel, masa) o (nivel, masa, nivel_momento) para parciales
    masa = sum(b[1] for b in bandas)
    if masa <= 0:
        return {"masa_usd": 0.0}
    centro = sum(b[0] * b[1] for b in bandas) / masa
    momento = sum(b[1] * abs((b[2] if len(b) > 2 else b[0]) - precio)
                  for b in bandas)
    iman = max(bandas, key=lambda x: x[1])
    iman_nivel, iman_masa = iman[0], iman[1]
    cerca = {}
    for pct in (1, 2, 3, 5):
        cerca[f"dentro_{pct}pct_usd"] = sum(
            b[1] for b in bandas if abs(b[0] - precio) <= precio * pct / 100.0)
    return {
        "masa_usd": masa,
        "centro_masa_precio": centro,
        "precio_referencia": precio,
        "distancia_desde_referencia_usd": centro - precio,
        "distancia_desde_referencia_pct": 100.0 * (centro - precio) / precio,
        # Alias historico: en centro_masa(foto) la referencia es la foto.
        "distancia_desde_foto_usd": centro - precio,
        "distancia_desde_foto_pct": 100.0 * (centro - precio) / precio,
        "distancia_media_ponderada_usd": momento / masa,
        "momento_usd_por_dolar": momento,
        "banda_iman_nivel_centro": iman_nivel,
        "banda_iman_masa_usd": iman_masa,
        **cerca,
    }


def centro_masa(foto, precio_referencia=None):
    precio = float(precio_referencia if precio_referencia is not None
                   else foto["price"])
    arriba = resumen_lado(bandas_lado(foto, "short_usd"), precio)   # shorts
    abajo = resumen_lado(bandas_lado(foto, "long_usd"), precio)     # longs
    ma, mb = arriba.get("masa_usd", 0.0), abajo.get("masa_usd", 0.0)
    mo_a = arriba.get("momento_usd_por_dolar", 0.0)
    mo_b = abajo.get("momento_usd_por_dolar", 0.0)
    neto = {
        "masa_arriba_sobre_abajo": (ma / mb) if mb else None,
        "tiron_neto_usd": ((mo_a - mo_b) / (ma + mb)) if (ma + mb) else None,
        "indice_neto_momento": ((mo_a - mo_b) / (mo_a + mo_b))
                               if (mo_a + mo_b) else None,
    }
    return {"precio_foto": precio, "arriba_shorts": arriba,
            "abajo_longs": abajo, "neto": neto}


def estado_banda(piso, band, precio_vivo, lado):
    """vigente | parcial | rebasada respecto al precio vivo.

    Shorts viven arriba: banda totalmente <= precio ya fue rebasada.
    Longs viven abajo: banda totalmente >= precio ya fue rebasada.
    La banda que contiene al precio es parcial (parte ya cruzada).
    """
    piso = float(piso); band = float(band); precio_vivo = float(precio_vivo)
    if piso <= precio_vivo < piso + band:
        return "parcial"
    if lado == "short" and piso + band <= precio_vivo:
        return "rebasada"
    if lado == "long" and piso >= precio_vivo:
        return "rebasada"
    return "vigente"


def centro_masa_vivo(filas, precio_vivo, band=500):
    """Titular en tiempo real: restante estimado, momento desde precio vivo.

    Excluye bandas rebasadas (ya cruzadas por el precio: esa masa ya no
    esta del lado que dice la foto). La banda parcial se incluye marcada,
    con nivel efectivo pegado al precio vivo para no inventar momento del
    lado contrario. Devuelve tambien la masa excluida por lado.
    """
    precio_vivo = float(precio_vivo); band = float(band)
    lados = {"short": [], "long": []}
    excluida = {"short": 0.0, "long": 0.0}
    parciales = []
    for fila in filas:
        lado = fila["lado"]; piso = float(fila["banda_piso"])
        masa = float(fila.get("restante_estimado_usd", 0.0))
        estado = estado_banda(piso, band, precio_vivo, lado)
        fila["estado_vs_precio_vivo"] = estado
        if masa <= 0:
            continue
        if estado == "rebasada":
            excluida[lado] += masa
            continue
        nivel = piso + band / 2.0
        if estado == "parcial":
            parciales.append({"banda_piso": piso, "lado": lado,
                              "restante_estimado_usd": masa})
            nivel_momento = max(nivel, precio_vivo) if lado == "short" \
                else min(nivel, precio_vivo)
            lados[lado].append((nivel, masa, nivel_momento))
            continue
        lados[lado].append((nivel, masa))
    arriba = resumen_lado(sorted(lados["short"]), precio_vivo)
    abajo = resumen_lado(sorted(lados["long"]), precio_vivo)
    ma, mb = arriba.get("masa_usd", 0.0), abajo.get("masa_usd", 0.0)
    mo_a = arriba.get("momento_usd_por_dolar", 0.0)
    mo_b = abajo.get("momento_usd_por_dolar", 0.0)
    return {
        "precio_vivo": precio_vivo,
        "arriba_shorts": arriba, "abajo_longs": abajo,
        "masa_excluida_rebasada_usd": {
            "arriba_shorts": excluida["short"],
            "abajo_longs": excluida["long"]},
        "bandas_parciales": parciales,
        "neto": {
            "masa_arriba_sobre_abajo": (ma / mb) if mb else None,
            "tiron_neto_usd": ((mo_a - mo_b) / (ma + mb)) if (ma + mb) else None,
            "indice_neto_momento": ((mo_a - mo_b) / (mo_a + mo_b))
                                   if (mo_a + mo_b) else None,
        },
        "nota": "Titular vivo: restante estimado (foto menos liquidado "
                "real OKX, piso), momento desde precio vivo, bandas "
                "rebasadas excluidas y parcial marcada. No es masa viva "
                "real ni prediccion de direccion.",
    }


def ts_foto_ms(foto):
    """generated viene como 2026-12-30T02:00:14+0000 (UTC)."""
    g = foto.get("generated", "")
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"):
        try:
            return int(datetime.strptime(g, fmt).timestamp() * 1000)
        except ValueError:
            continue
    return None


def absorcion(foto, liq_path=LIQ_PATH, precio_vivo=None):
    """Liquidaciones reales OKX desde la foto, agregadas por banda/lado.

    Cada linea del JSONL: {ts_ms, pos_side: long|short, bk_px, sz_contratos,
    notional_usd, ...}. La banda real es floor(bk_px / band) * band, la
    misma convencion del mapa. Devuelve None si no hay registro.
    """
    if not os.path.exists(liq_path):
        return None
    band = float(foto.get("band_usd", 500))
    desde = ts_foto_ms(foto)
    real = {}          # (banda, campo) -> usd
    n = 0
    total_long = total_short = 0.0
    ultimo_ts = None
    with open(liq_path) as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            try:
                r = json.loads(linea)
            except ValueError:
                continue
            ts = int(r["ts_ms"])
            if desde is not None and ts < desde:
                continue
            campo = "long_usd" if r["pos_side"] == "long" else "short_usd"
            banda = math.floor(float(r["bk_px"]) / band) * band
            real[(banda, campo)] = real.get((banda, campo), 0.0) \
                + float(r["notional_usd"])
            n += 1
            ultimo_ts = max(ultimo_ts or ts, ts)
            if campo == "long_usd":
                total_long += float(r["notional_usd"])
            else:
                total_short += float(r["notional_usd"])
    filas = []
    claves = sorted({float(k) for k in foto["bands"]}
                    | {b for b, _ in real})
    for banda in claves:
        for campo, lado in (("long_usd", "long"), ("short_usd", "short")):
            est = float(foto["bands"].get(str(int(banda)), {})
                        .get(campo, 0.0))
            rea = real.get((banda, campo), 0.0)
            if est <= 0 and rea <= 0:
                continue
            filas.append({
                "banda_piso": banda, "lado": lado,
                "estimado_usd": est, "real_okx_usd": rea,
                "absorbido_pct_del_estimado":
                    (100.0 * rea / est) if est > 0 else None,
                "restante_estimado_usd": max(0.0, est - rea),
            })
    # Centro de masa del "restante estimado" (estimado - real, piso 0):
    # como se moveria el centro si lo absorbido ya no estuviera. Es una
    # lectura de la foto envejecida, no masa viva (ver nota).
    restante = {"bands": {}, "band_usd": band}
    for fila in filas:
        restante["bands"].setdefault(str(int(fila["banda_piso"])), {})[
            "long_usd" if fila["lado"] == "long" else "short_usd"] = \
            fila["restante_estimado_usd"]
    foto_restante = dict(foto, bands=restante["bands"])
    vivo = centro_masa_vivo(filas, precio_vivo, band) \
        if precio_vivo else None
    return {
        "centro_masa_vivo_restante": vivo,
        "centro_masa_restante_estimado": centro_masa(foto_restante),
        "desde_ts_ms": desde, "eventos": n, "ultimo_evento_ts_ms": ultimo_ts,
        "real_long_usd": total_long, "real_short_usd": total_short,
        "filas": filas,
        "nota": "Real = solo OKX (piso, OKX no publica el total). "
                "Restante = max(0, estimado-real), no es masa viva: "
                "entran posiciones nuevas y otras cierran sin liquidarse.",
    }


def _m(x):
    return f"${x/1e6:,.1f}M" if x is not None else "—"


def imprimir(foto_path, foto, cm, ab, precio_actual=None):
    print(f"Foto: {os.path.basename(foto_path)}  version {foto.get('version')}  "
          f"precio foto ${cm['precio_foto']:,.0f}  generada {foto.get('generated')}")
    print(f"OI en la foto: {_m(foto.get('total_oi_usd'))} "
          f"({', '.join(foto.get('oi_usd', {}).keys()) or '?'}) — "
          f"masa estimada, no ordenes reales")
    for nombre, r in (("ARRIBA (shorts, se liquidan si sube)", cm["arriba_shorts"]),
                      ("ABAJO  (longs,  se liquidan si baja)", cm["abajo_longs"])):
        if not r.get("masa_usd"):
            print(f"{nombre}: sin masa"); continue
        print(f"\n{nombre}")
        print(f"  masa total            {_m(r['masa_usd'])}")
        print(f"  centro de masa        ${r['centro_masa_precio']:,.0f}  "
              f"({r['distancia_desde_foto_usd']:+,.0f} $ / "
              f"{r['distancia_desde_foto_pct']:+.2f}% desde la foto)")
        if precio_actual:
            d = r["centro_masa_precio"] - precio_actual
            print(f"                        ({d:+,.0f} $ / "
                  f"{100*d/precio_actual:+.2f}% desde precio actual "
                  f"${precio_actual:,.0f})")
        print(f"  banda iman (centro)   ${r['banda_iman_nivel_centro']:,.0f}  "
              f"con {_m(r['banda_iman_masa_usd'])}")
        print(f"  masa cerca del precio 1%: {_m(r['dentro_1pct_usd'])}   "
              f"2%: {_m(r['dentro_2pct_usd'])}   3%: {_m(r['dentro_3pct_usd'])}")
    neto = cm["neto"]
    print(f"\nNETO: masa arriba/abajo = {neto['masa_arriba_sobre_abajo']:.2f}x   "
          f"tiron neto = {neto['tiron_neto_usd']:+,.0f} $ "
          f"({'centro neto arriba' if neto['tiron_neto_usd'] > 0 else 'centro neto abajo'})   "
          f"indice de momento = {neto['indice_neto_momento']:+.3f} [-1,1]")
    print("Lectura: donde pesa mas la masa estimada; no predice direccion. "
          "La masa lejana infla el tiron; mirar tambien iman y masa cercana.")
    if ab is None:
        print("\nAbsorcion: sin registro datos/liquidaciones_okx_btc.jsonl "
              "(correr recolector_liquidaciones_okx.py).")
        return
    desde = datetime.fromtimestamp(ab["desde_ts_ms"]/1000, timezone.utc) \
        if ab["desde_ts_ms"] else None
    print(f"\nABSORCION real OKX desde la foto ({desde} UTC): "
          f"{ab['eventos']} eventos, longs {_m(ab['real_long_usd'])}, "
          f"shorts {_m(ab['real_short_usd'])} (piso: OKX no publica el total)")
    print(f"{'banda':>8} {'lado':>5} {'estimado':>10} {'real OKX':>10} "
          f"{'absorbido':>10} {'restante est.':>13}")
    for fila in ab["filas"]:
        if fila["real_okx_usd"] <= 0 and fila["estimado_usd"] < 5e6:
            continue
        pct = (f"{fila['absorbido_pct_del_estimado']:.1f}%"
               if fila["absorbido_pct_del_estimado"] is not None else "s/est.")
        print(f"{fila['banda_piso']:>8,.0f} {fila['lado']:>5} "
              f"{_m(fila['estimado_usd']):>10} {_m(fila['real_okx_usd']):>10} "
              f"{pct:>10} {_m(fila['restante_estimado_usd']):>13}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--foto", default=None, help="ruta a snapshot JSON")
    ap.add_argument("--version", default="v12")
    ap.add_argument("--precio-actual", type=float, default=None)
    ap.add_argument("--liquidaciones", default=LIQ_PATH)
    ap.add_argument("--json", default=None, help="guardar resultado JSON aqui")
    a = ap.parse_args(argv)
    foto_path = a.foto or ultima_foto(a.version)
    with open(foto_path) as f:
        foto = json.load(f)
    cm = centro_masa(foto)
    ab = absorcion(foto, a.liquidaciones, a.precio_actual)
    imprimir(foto_path, foto, cm, ab, a.precio_actual)
    if a.json:
        salida = {"foto": os.path.basename(foto_path),
                  "version": foto.get("version"),
                  "generated": foto.get("generated"),
                  "centro_masa": cm, "absorcion": ab}
        with open(a.json, "w") as f:
            json.dump(salida, f, indent=2, ensure_ascii=False)
        print(f"\nGuardado: {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
