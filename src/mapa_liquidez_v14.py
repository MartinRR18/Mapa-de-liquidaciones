#!/usr/bin/env python3
"""
Mapa de liquidez BTC v1.4 CANDIDATA (17 dic 2026) — estimado, sin claves.
Uso:  python3 mapa_liquidez_v14.py [--band 500] [--span 0.10]

NO es el default (sigue siendo v1.2 en grafico.py) y NO reemplaza a
ninguna versión congelada (v1 a v1.3.1 intactas). Corre en paralelo
esperando un evento independiente que la juzgue fuera de muestra.

Base: estructura y parámetros de la v1.3 (Optuna regularizado
11 dic 2026: fracción baja 68.1%, vida media 133h, ventana 7.7d;
pesos 5x-100x calibrados a mano el 5 dic; reparto 1x/2x/3x 25/35/40
supuesto a mano; margen de mantenimiento 0.4%).

Dos cambios estructurales (plan aprobado por Martin el 17 dic 2026,
tras tres barridos seguidos 14/15/16 dic donde todas las versiones
sobrepredijeron el nivel, v1.3 incluida: 1.96x/1.63x/2.70x en la
escala histórica del 11.6%):

a. FACTOR DE REALIZACIÓN (REALIZATION): el mapa ya no muestra el
   nocional total cuya liquidación cae en cada banda, sino la parte
   que se espera que de verdad se liquide. No toda posición barrida
   truena: hay cierres voluntarios antes, depósitos de margen,
   liquidaciones parciales y coberturas que el modelo no ve. Todas
   las bandas se multiplican por REALIZATION (< 1). Esto baja el
   nivel sin cambiar la dirección (arriba/abajo se escala igual).

b. MASA MUERTA NO REDISTRIBUIDA DEL TODO (DEAD_MASS_RETURN): el
   filtro de posiciones vivas de v1.1-v1.3 elimina las posiciones
   cuyo precio de liquidación ya fue cruzado, pero luego reparte
   TODA su masa entre las sobrevivientes (renormaliza cada lado a
   1). Tras un barrido eso infla a las sobrevivientes justo cuando
   el mercado ya se desapalancó: el OI actual se atribuye entero a
   entradas viejas que en parte ya cerraron. En v1.4 solo regresa
   una fracción DEAD_MASS_RETURN de la masa muerta; el resto se
   pierde (envejecimiento acelerado de lo ya barrido). Con
   DEAD_MASS_RETURN=1 se recupera exactamente la v1.3; con 0 no
   regresa nada. Este mecanismo SÍ puede mover la dirección, porque
   la masa muerta de cada lado (long/short) es distinta.

Parámetros REALIZATION y DEAD_MASS_RETURN: ajustados el 17 dic 2026
con src/prueba_v14.py contra los 6 eventos de calibración + el
cluster 14-16 dic contado como UN episodio, con validación
leave-one-event-out. Es ajuste IN-SAMPLE sobre esos eventos (ver
docs/v14-candidata-y-prueba-2026-12-17.md): no declara ganadora ni
autoriza adopción. Ojo identifiabilidad: ambos parámetros bajan el
nivel y en parte se confunden; con 7 unidades de evidencia no se
puede separar cuánto hace cada uno.

Guarda mapa_hoy_v14.json. Solo biblioteca estándar, sin claves.
"""
import argparse
import json
import math
import sys
import time

import mapa_liquidez_v13 as v13

# --- parámetros v1.3 heredados (Optuna 11 dic 2026) ------------------
LOW_LEV_FRACTION = v13.LOW_LEV_FRACTION   # 0.681
HALF_LIFE_H = v13.HALF_LIFE_H             # 133h
WINDOW_DAYS = v13.WINDOW_DAYS             # 7.7d
MM = v13.MM

# --- parámetros nuevos v1.4 (ajustados in-sample 17 dic 2026) --------
REALIZATION = 0.96        # regularizado; crudo 0.88 (prueba_v14.py)
DEAD_MASS_RETURN = 0.85   # regularizado; crudo 0.90 (prueba_v14.py)
try:
    from parametros import cargar as _cargar_params
    _P, PARAMS_FECHA = _cargar_params("v1.4")
except Exception:
    _P, PARAMS_FECHA = {}, None
LOW_LEV_FRACTION = _P.get("low_frac", LOW_LEV_FRACTION)
HALF_LIFE_H = _P.get("half_life_h", HALF_LIFE_H)
WINDOW_DAYS = _P.get("window_days", WINDOW_DAYS)
REALIZATION = _P.get("realization", REALIZATION)
DEAD_MASS_RETURN = _P.get("dead", DEAD_MASS_RETURN)


def position_masses(entries, candles, weights,
                    dead_mass_return=DEAD_MASS_RETURN):
    """Como v13.position_masses, pero la masa muerta no regresa entera.

    Cada lado suma (masa_viva + dead_mass_return * masa_muerta) en
    vez de 1. Con dead_mass_return=1 es idéntico a la v1.3.
    """
    idx = {int(r[0]): i for i, r in enumerate(candles)}
    suf_min, suf_max = v13._suffix_extremes(candles)
    long_mass, short_mass = [], []
    tot_l = tot_s = 0.0
    for ts, tp, share in entries:
        i = idx.get(ts)
        lm, sm = {}, {}
        for lev, w in weights.items():
            liq_l = tp * (1 - 1 / lev + MM)
            liq_s = tp * (1 + 1 / lev - MM)
            alive_l = alive_s = True
            if i is not None:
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
    # La masa total pre-filtro de cada lado es 1 (shares x pesos).
    # Objetivo: viva + return * muerta, repartido entre las vivas.
    for masses, tot in ((long_mass, tot_l), (short_mass, tot_s)):
        if tot > 0:
            objetivo = tot + dead_mass_return * (1.0 - tot)
            escala = objetivo / tot
            for m in masses:
                for lev in m:
                    m[lev] *= escala
    return long_mass, short_mass


def build_map(price, oi_usd, entries, candles, weights,
              band=500, span=0.10, realization=REALIZATION,
              dead_mass_return=DEAD_MASS_RETURN):
    """Bandas como v1.3, escaladas por el factor de realización."""
    lo, hi = price * (1 - span), price * (1 + span)
    long_mass, short_mass = position_masses(entries, candles, weights,
                                            dead_mass_return)
    bands = {}
    for (ts, tp, share), lm, sm in zip(entries, long_mass, short_mass):
        for lev in weights:
            if lm[lev] > 0:
                liq = tp * (1 - 1 / lev + MM)
                if lo <= liq <= hi:
                    b = math.floor(liq / band) * band
                    bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                    bands[b]["long_usd"] += (oi_usd * v13.LONG_SHORT
                                              * lm[lev] * realization)
            if sm[lev] > 0:
                liq = tp * (1 + 1 / lev - MM)
                if lo <= liq <= hi:
                    b = math.floor(liq / band) * band
                    bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                    bands[b]["short_usd"] += (oi_usd * (1 - v13.LONG_SHORT)
                                               * sm[lev] * realization)
    return bands


def swept_notionals(entries, candles, oi_usd, s_open, s_low, s_high,
                    weights, realization=REALIZATION,
                    dead_mass_return=DEAD_MASS_RETURN):
    """Nocional barrido esperado (ya con factor de realización),
    misma convención continua que la calibración de v1.1-v1.3."""
    long_mass, short_mass = position_masses(entries, candles, weights,
                                            dead_mass_return)
    pl = ps = 0.0
    for (ts, tp, share), lm, sm in zip(entries, long_mass, short_mass):
        for lev in weights:
            liq_l = tp * (1 - 1 / lev + MM)
            if s_low <= liq_l < s_open:
                pl += oi_usd * v13.LONG_SHORT * lm[lev]
            liq_s = tp * (1 + 1 / lev - MM)
            if s_open < liq_s <= s_high:
                ps += oi_usd * (1 - v13.LONG_SHORT) * sm[lev]
    return pl * realization, ps * realization


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--band", type=int, default=500)
    ap.add_argument("--span", type=float, default=0.10)
    ap.add_argument("--dias", type=float, default=WINDOW_DAYS)
    args = ap.parse_args()

    price, price_src = v13.fetch_price()
    oi = v13.fetch_oi(price)
    total_oi = sum(oi.values())
    print(f"BTC ${price:,.0f}  (fuente precio: {price_src})  "
          f"{time.strftime('%Y-%m-%d %H:%M %Z')}  [v1.4 CANDIDATA]")
    print("Open interest por exchange (USD):")
    for k, v in oi.items():
        print(f"  {k:<12} ${v:,.0f}")
    if not oi:
        raise SystemExit("Sin OI de ninguna fuente: no se puede construir el mapa.")
    print(f"  TOTAL        ${total_oi:,.0f}   (si falta Binance/Bybit, el total está subestimado)")

    end_ms = int(time.time() * 1000) // 3600000 * 3600000
    start_ms = end_ms - int(args.dias * 24) * 3600000
    candles, entries = [], []
    try:
        candles = v13.fetch_candles_range(start_ms, end_ms)
    except Exception as e:
        print(f"[aviso] velas OKX fallaron, uso entrada=precio actual: {e}",
              file=sys.stderr)
    if candles:
        rubik = v13.fetch_rubik_oi()
        entries = v13.build_entries(candles, rubik, end_ms,
                                    half_life_h=HALF_LIFE_H)
    if not entries:
        candles = [[end_ms - 3600000, price, price, price, price, 0, 1]]
        entries = [(end_ms - 3600000, price, 1.0)]
    # low propio de v1.4, no el heredado de v1.3
    weights = v13.lev_weights(LOW_LEV_FRACTION)
    bands = build_map(price, total_oi, entries, candles, weights,
                      band=args.band, span=args.span)
    print(f"\nMapa estimado v1.4 CANDIDATA — bandas de ${args.band}, "
          f"±{args.span:.0%} del precio (longs abajo / shorts arriba, $M):")
    print(f"Base v1.3 (ventana {args.dias:g} días, vida media {HALF_LIFE_H:g}h, "
          f"{LOW_LEV_FRACTION:.0%} en 1x-3x) + factor de realización "
          f"{REALIZATION:g} + masa muerta que regresa {DEAD_MASS_RETURN:g}.")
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
    print("Recuerda: v1.4 es candidata en paralelo, ajuste in-sample; "
          "el default sigue siendo v1.2. Modelo estimado, no órdenes reales.")
    with open("mapa_hoy_v14.json", "w") as f:
        json.dump({"version": "1.4-candidata", "price": price,
                   "price_source": price_src, "oi_usd": oi,
                   "total_oi_usd": total_oi, "band_usd": args.band,
                   "span": args.span, "window_days": args.dias,
                   "half_life_h": HALF_LIFE_H,
                   "low_lev_fraction": LOW_LEV_FRACTION,
                   "parametros_fecha": PARAMS_FECHA,
                   "realization": REALIZATION,
                   "dead_mass_return": DEAD_MASS_RETURN,
                   "lev_weights": {str(k): v for k, v in weights.items()},
                   "entries_n": len(entries),
                   "bands": {str(k): v for k, v in sorted(bands.items())},
                   "up_usd": up, "down_usd": down,
                   "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z")},
                  f, indent=2)
    print("Guardado: mapa_hoy_v14.json")


if __name__ == "__main__":
    main()
