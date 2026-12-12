#!/usr/bin/env python3
"""
Comparación v1 vs v1.1 del mapa de liquidez BTC — backtest 3-4 dic 2026.
Martin, 5 dic 2026. Uso: python3 comparar.py (solo librería estándar).

Protocolo idéntico al de la calibración (calibracion.py /
calibracion-lev-weights.md), para que la comparación sea justa:
- Estado pre-caída reconstruido a las 00:00 UTC de cada día.
- OI del swap OKX al inicio de cada día: el mismo estimado de la
  calibración (rubik / 1.62), leído de calibracion_datos.json.
- Recorrido del día (open/high/low) y objetivo observado (longs BTC
  de mercado × OKX_SHARE 0.10): los mismos de calibracion_datos.json.
- Barrido: long si su liquidación cae en [low, open); short si cae en
  (open, high]. MM 0.4%, LONG_SHORT 0.50 en ambas versiones.

v1: entradas = cierres 1H del día previo ponderados por volumen,
pesos calibrados (debe reproducir $569M / $694M de la calibración;
se verifica abajo). Reutiliza entry_dist/swept_fractions/predict de
calibracion.py en vez de duplicar la lógica.

v1.1: entradas = 7 días de velas 1H, precio típico, peso
volumen × f(ΔOI) × decaimiento (vida media 72h), filtro de
posiciones vivas, tiers 1x-100x. Se prueba la fracción combinada de
apalancamiento bajo (1x/2x/3x) en 30%/45%/60%, más una corrida sin
filtro de vivas (45%) para atribuir cuánto del cambio viene del
filtro. OJO: elegir la fracción con estos mismos 2 puntos es ajuste
in-sample; la comparación out-of-sample será el próximo evento.

Guarda comparacion_datos.json con todos los números del reporte
(comparacion-v1-v11.md).
"""
import json
import os, time

import calibracion as cal
import mapa_liquidez_v11 as v11

D3 = 1796256000000  # 2026-12-03 00:00 UTC
D4 = 1796342400000  # 2026-12-04 00:00 UTC
DAY = 24 * 3600 * 1000
DAYS = [("2026-12-03", D3), ("2026-12-04", D4)]
OBS_LONG_SHARE = {"2026-12-03": 0.78, "2026-12-04": 0.84}
LOW_FRACS = (0.30, 0.45, 0.60)


def fmt_m(x):
    return f"${x/1e6:,.0f}M"


def report_row(label, pred, obs):
    """pred/obs: {día: (longs_usd, shorts_usd)} / {día: longs_usd}."""
    pl3, ps3 = pred["2026-12-03"]
    pl4, ps4 = pred["2026-12-04"]
    ratio = pl4 / pl3
    share3 = pl3 / max(pl3 + ps3, 1)
    share4 = pl4 / max(pl4 + ps4, 1)
    print(f"{label:<28} {fmt_m(pl3):>8} ({pl3/obs['2026-12-03']:.2f}x)  "
          f"{fmt_m(pl4):>8} ({pl4/obs['2026-12-04']:.2f}x)  "
          f"ratio {ratio:.2f}  longs {share3:.0%} / {share4:.0%}")
    return {"pred_longs_usd": {"2026-12-03": pl3, "2026-12-04": pl4},
            "pred_shorts_usd": {"2026-12-03": ps3, "2026-12-04": ps4},
            "level_err": {"2026-12-03": pl3 / obs["2026-12-03"],
                          "2026-12-04": pl4 / obs["2026-12-04"]},
            "ratio_4_3": ratio,
            "long_share": {"2026-12-03": share3, "2026-12-04": share4}}


def main():
    t0 = time.time()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "calibracion_datos.json")) as f:
        cd = json.load(f)
    days = cd["days"]
    oi_start = cd["oi_start_usd"]
    obs = cd["obs_okx_btc_longs_usd"]
    w_cal = {int(k): v for k, v in cd["w_new"].items()}
    print("Objetivo OKX (longs BTC, mercado × 0.10): "
          f"3 dic {fmt_m(obs['2026-12-03'])}, 4 dic {fmt_m(obs['2026-12-04'])}; "
          f"ratio observado {obs['2026-12-04']/obs['2026-12-03']:.2f}; "
          "proporción de longs observada 78% / 84%.\n")

    # --- v1: protocolo de calibración, debe reproducir $569M/$694M ---
    pred_v1 = {}
    for label, start in DAYS:
        rows = cal.fetch_candles_day(start - DAY, start)
        ent = cal.entry_dist(rows)
        d = days[label]
        fl, fs = cal.swept_fractions(ent, d["open"], d["low"], d["high"])
        pred_v1[label] = cal.predict(oi_start[label], fl, fs, w_cal)
    print("== Backtest: nocional long barrido predicho vs observado ==")
    print(f"{'versión':<28} {'3 dic':>14}  {'4 dic':>14}  "
          f"{'ratio 4/3':>9}  prop. longs 3/4 dic")
    res = {"v1": report_row("v1 (calibrada)", pred_v1, obs)}
    ok3 = abs(pred_v1["2026-12-03"][0] / 1e6 - 569) < 2
    ok4 = abs(pred_v1["2026-12-04"][0] / 1e6 - 694) < 2
    print(f"  reproducción calibración: 3 dic {fmt_m(pred_v1['2026-12-03'][0])} "
          f"(esperado $569M) {'OK' if ok3 else 'DIFIERE'}; "
          f"4 dic {fmt_m(pred_v1['2026-12-04'][0])} "
          f"(esperado $694M) {'OK' if ok4 else 'DIFIERE'}")

    # --- v1.1: ventana 7 días, ΔOI, decaimiento, filtro de vivas ---
    rubik = v11.fetch_rubik_oi()
    print(f"\nserie Rubik OI: {len(rubik)} puntos horarios")
    states = {}
    for label, start in DAYS:
        candles = v11.fetch_candles_range(start - 7 * DAY, start)
        entries = v11.build_entries(candles, rubik, start)
        states[label] = (candles, entries)
        print(f"{label}: ventana 7d = {len(candles)} velas, "
              f"{len(entries)} entradas, precio típico "
              f"${min(tp for _, tp, _ in entries):,.0f}–"
              f"${max(tp for _, tp, _ in entries):,.0f}")
    for lf in LOW_FRACS:
        w = v11.lev_weights(lf)
        pred = {}
        for label, start in DAYS:
            candles, entries = states[label]
            d = days[label]
            pred[label] = v11.swept_notionals(
                entries, candles, oi_start[label],
                d["open"], d["low"], d["high"], w, alive_filter=True)
        res[f"v11_low{int(lf*100)}"] = report_row(
            f"v1.1 (bajo {lf:.0%}, con filtro)", pred, obs)
    # atribución: misma v1.1 al 45% sin filtro de vivas
    w = v11.lev_weights(0.45)
    pred = {}
    for label, start in DAYS:
        candles, entries = states[label]
        d = days[label]
        pred[label] = v11.swept_notionals(
            entries, candles, oi_start[label],
            d["open"], d["low"], d["high"], w, alive_filter=False)
    res["v11_low45_sin_filtro"] = report_row(
        "v1.1 (bajo 45%, SIN filtro)", pred, obs)

    out = {"protocol": "idéntico a calibracion.py; insumos de "
                       "calibracion_datos.json",
           "days": days, "oi_start_usd": oi_start, "obs_okx_longs_usd": obs,
           "obs_ratio_4_3": obs["2026-12-04"] / obs["2026-12-03"],
           "obs_long_share": OBS_LONG_SHARE,
           "results": res,
           "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    with open("comparacion_datos.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nGuardado: comparacion_datos.json ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
