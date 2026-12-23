#!/usr/bin/env python3
"""
Mapa de liquidez BTC v1.3.1 — v1.3 + asimetría por ratio long/short.
Martin, 11 dic 2026. Uso: python3 mapa_liquidez_v131.py

Variante estructural paralela (no reemplaza a la v1.3): mismos
parámetros Optuna (68.1% en 1x-3x, vida media 133h, ventana 7.7d),
pero la fracción de apalancamiento bajo se inclina por lado según el
ratio long/short de cuentas de OKX: el lado saturado en cuentas se
supone más apalancado (fracción baja menor) y el contrario menos.
Tilt 0.036 ajustado con Optuna sobre los 6 eventos (el 0.15 elegido a
mano rompía la regla formal en 3-4 dic; con 0.036 pasa contra la v1.2
y queda geo 1.06x vs 1.05x de la v1.3: empate práctico que solo el
próximo evento fuera de muestra puede desempatar).

Guarda mapa_hoy_v131.json. Solo biblioteca estándar, sin claves.
"""
import json
import math
import time

import mapa_liquidez_v11 as v11

LOW_FRAC = 0.681
HALF_LIFE_H = 133.0
WINDOW_DAYS = 7.7
TILT = 0.036
try:
    from parametros import cargar as _cargar_params
    _P, PARAMS_FECHA = _cargar_params("v1.3.1")
except Exception:
    _P, PARAMS_FECHA = {}, None
LOW_FRAC = _P.get("low_frac", LOW_FRAC)
HALF_LIFE_H = _P.get("half_life_h", HALF_LIFE_H)
WINDOW_DAYS = _P.get("window_days", WINDOW_DAYS)
TILT = _P.get("tilt", TILT)
MM = v11.MM


def ls_ratio():
    d = v11.get_json("https://www.okx.com/api/v5/rubik/stat/contracts/"
                     "long-short-account-ratio?ccy=BTC&period=1H")
    return float(d["data"][0][1])


def main():
    price, fuente = v11.fetch_price()
    oi_por_venue = v11.fetch_oi(price)
    oi_total = sum(oi_por_venue.values())
    ahora_ms = int(time.time() * 1000)
    candles = v11.fetch_candles_range(
        ahora_ms - int(WINDOW_DAYS * 24 * 3600 * 1000), ahora_ms)
    rubik = v11.fetch_rubik_oi()
    entries = v11.build_entries(candles, rubik, ahora_ms,
                                half_life_h=HALF_LIFE_H)
    ratio = ls_ratio()
    tilt = TILT * math.log(ratio)
    lf_l = min(0.95, max(0.05, LOW_FRAC - tilt))
    lf_s = min(0.95, max(0.05, LOW_FRAC + tilt))
    wl, ws = v11.lev_weights(lf_l), v11.lev_weights(lf_s)

    # Masas por lado con pesos distintos + filtro de vivas (como v1.1)
    idx = {int(r[0]): i for i, r in enumerate(candles)}
    suf_min, suf_max = v11._suffix_extremes(candles)
    masas = []
    tot_l = tot_s = 0.0
    for ts, tp, share in entries:
        i = idx.get(ts)
        lm, sm = {}, {}
        for lev in wl:
            liq = tp * (1 - 1 / lev + MM)
            viva = not (i is not None and suf_min[i] is not None
                        and suf_min[i] <= liq)
            lm[lev] = share * wl[lev] if viva else 0.0
            tot_l += lm[lev]
        for lev in ws:
            liq = tp * (1 + 1 / lev - MM)
            viva = not (i is not None and suf_max[i] is not None
                        and suf_max[i] >= liq)
            sm[lev] = share * ws[lev] if viva else 0.0
            tot_s += sm[lev]
        masas.append((lm, sm))

    band, span = 500, 0.10
    lo, hi = price * (1 - span), price * (1 + span)
    bands = {}
    for (ts, tp, share), (lm, sm) in zip(entries, masas):
        for lev, m in lm.items():
            liq = tp * (1 - 1 / lev + MM)
            if m > 0 and lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["long_usd"] += oi_total * 0.5 * m / tot_l
        for lev, m in sm.items():
            liq = tp * (1 + 1 / lev - MM)
            if m > 0 and lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["short_usd"] += oi_total * 0.5 * m / tot_s

    arriba = sum(v["short_usd"] for b, v in bands.items() if b >= price)
    abajo = sum(v["long_usd"] for b, v in bands.items() if b < price)
    print(f"BTC ${price:,.0f} (fuente precio: {fuente})  "
          f"{time.strftime('%Y-%m-%d %H:%M %Z')}  [v1.3.1]")
    print("Open interest por exchange (USD):")
    for nombre, valor in oi_por_venue.items():
        print(f"  {nombre:<12} ${valor:,.0f}")
    print(f"  {'TOTAL':<12} ${oi_total:,.0f}")
    print(f"Ratio LS cuentas OKX {ratio:.2f} -> fracción 1x-3x "
          f"longs {lf_l:.1%} / shorts {lf_s:.1%}")
    print(f"\nMapa estimado v1.3.1 — bandas de ${band}, ±{span:.0%} "
          f"(longs abajo / shorts arriba, $M):")
    for b in sorted(bands):
        v = bands[b]
        marca = "  <-- precio" if b <= price < b + band else ""
        print(f"${b:>10,} {v['long_usd']/1e6:>10.1f} {v['short_usd']/1e6:>10.1f}{marca}")
    print(f"\nResumen ±10%: arriba (shorts) ${arriba/1e6:,.0f}M | "
          f"abajo (longs) ${abajo/1e6:,.0f}M")
    salida = {
        "version": "1.3.1",
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "price": price, "oi_total_usd": oi_total,
        "oi_por_venue": oi_por_venue,
        "window_days": WINDOW_DAYS, "half_life_h": HALF_LIFE_H,
        "low_lev_fraction": LOW_FRAC, "parametros_fecha": PARAMS_FECHA,
        "ls_ratio_okx": ratio,
        "tilt": TILT, "low_frac_longs": lf_l, "low_frac_shorts": lf_s,
        "entries_n": len(entries),
        "bands": {str(b): v for b, v in sorted(bands.items())},
        "arriba_usd": arriba, "abajo_usd": abajo,
    }
    with open("mapa_hoy_v131.json", "w") as f:
        json.dump(salida, f, indent=1)
    print("Guardado: mapa_hoy_v131.json")


if __name__ == "__main__":
    main()
