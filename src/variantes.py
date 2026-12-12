#!/usr/bin/env python3
"""
variantes.py — Ablaciones estructurales del mapa de liquidación BTC
contra los 6 eventos con liquidación real conocida. Martin, 11 dic 2026.

Cada variante cambia UNA cosa respecto a la v1.2 (0.65/72h/7d) y se
juzga con la regla formal de Martin: la media geométrica de error debe
mejorar y ningún evento puede empeorar más de 25% relativo contra la
v1.2. Después se prueban combinaciones de las que pasen.

Variantes:
  A  parámetros Optuna regularizados (0.681 / 133h / 7.7d)
  B  apalancamiento según edad de entrada (reciente = más apalancado)
  C  asimetría LS: el lado saturado en cuentas usa más apalancamiento
  D  velas de 15m para atribuir entradas (vs 1H)
  E  más venues: NO reconstruible hacia atrás (sin OI histórico);
     se reporta solo en vivo, fuera de esta comparativa.
"""
import csv
import json
import math
import os

import mapa_liquidez_v11 as v11
import optimizador as opt

MM = v11.MM
DAY = opt.DAY


def masas(entries, candles, pesos_por_entrada):
    """Como v11.position_masses pero con pesos por entrada y lado.
    pesos_por_entrada: lista de (weights_long, weights_short)."""
    idx = {int(r[0]): i for i, r in enumerate(candles)}
    suf_min, suf_max = v11._suffix_extremes(candles)
    long_mass, short_mass = [], []
    tot_l = tot_s = 0.0
    for (ts, tp, share), (wl, ws) in zip(entries, pesos_por_entrada):
        i = idx.get(ts)
        lm, sm = {}, {}
        for lev in wl:
            liq_l = tp * (1 - 1 / lev + MM)
            alive = not (i is not None and suf_min[i] is not None
                         and suf_min[i] <= liq_l)
            lm[lev] = share * wl[lev] if alive else 0.0
            tot_l += lm[lev]
        for lev in ws:
            liq_s = tp * (1 + 1 / lev - MM)
            alive = not (i is not None and suf_max[i] is not None
                         and suf_max[i] >= liq_s)
            sm[lev] = share * ws[lev] if alive else 0.0
            tot_s += sm[lev]
        long_mass.append(lm)
        short_mass.append(sm)
    for lm in long_mass:
        for lev in lm:
            lm[lev] /= tot_l
    for sm in short_mass:
        for lev in sm:
            sm[lev] /= tot_s
    return long_mass, short_mass


def barrido(ev, entries, candles, pesos_por_entrada):
    long_mass, short_mass = masas(entries, candles, pesos_por_entrada)
    s_low = ev.get("s_low", min(ev["precio"], ev["extremo"]))
    s_high = ev.get("s_high", max(ev["precio"], ev["extremo"]))
    pl = ps = 0.0
    for (ts, tp, share), lm, sm in zip(entries, long_mass, short_mass):
        for lev, m in lm.items():
            if s_low <= tp * (1 - 1 / lev + MM) < ev["precio"]:
                pl += ev["oi"] * 0.5 * m
        for lev, m in sm.items():
            if ev["precio"] < tp * (1 + 1 / lev - MM) <= s_high:
                ps += ev["oi"] * 0.5 * m
    return pl if ev["lado"] == "longs" else ps


def ls_en(freeze_ms):
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "historicos", "okx_ls_ratio_1h.csv")
    mejor = None
    with open(ruta) as f:
        for row in csv.DictReader(f):
            ts = int(row["ts_ms"])
            if ts <= freeze_ms:
                mejor = float(row["ratio"])
    return mejor


def velas_15m(ev, dias=7):
    cache = "variantes_cache_15m.json"
    datos = {}
    if os.path.exists(cache):
        datos = json.load(open(cache))
    if ev["nombre"] not in datos:
        filas, fin = [], ev["freeze_ms"]
        while fin > ev["freeze_ms"] - dias * DAY:
            url = ("https://www.okx.com/api/v5/market/history-candles"
                   f"?instId=BTC-USDT-SWAP&bar=15m&after={fin}&limit=100")
            d = v11.get_json(url)
            if not d.get("data"):
                break
            filas += d["data"]
            fin = int(d["data"][-1][0])
        datos[ev["nombre"]] = sorted(filas)
        json.dump(datos, open(cache, "w"))
    return datos[ev["nombre"]]


def predecir(ev, velas_ev, rubik, cfg):
    desde = ev["freeze_ms"] - int(cfg["window_days"] * DAY)
    if cfg.get("finas"):
        candles = [r for r in velas_15m(ev, cfg["window_days"])
                   if int(r[0]) >= desde]
    else:
        candles = [r for r in velas_ev if int(r[0]) >= desde]
    entries = v11.build_entries(candles, rubik, ev["freeze_ms"],
                                half_life_h=cfg["half_life_h"])
    base = cfg["low_frac"]
    pesos = []
    for ts, tp, share in entries:
        lf_l = lf_s = base
        if cfg.get("edad"):
            edad_h = max(1.0, (ev["freeze_ms"] - ts) / 3600000.0)
            ajuste = 0.10 * math.log2(edad_h / 24.0)
            lf_l = lf_s = min(0.95, max(0.05, base + ajuste))
        if cfg.get("ls"):
            ratio = ls_en(ev["freeze_ms"]) or 1.0
            tilt = 0.15 * math.log(ratio)
            lf_l = min(0.95, max(0.05, lf_l - tilt))
            lf_s = min(0.95, max(0.05, lf_s + tilt))
        pesos.append((v11.lev_weights(lf_l), v11.lev_weights(lf_s)))
    return barrido(ev, entries, candles, pesos)


VARIANTES = {
    "v1.2 base": {"low_frac": 0.65, "half_life_h": 72.0, "window_days": 7.0},
    "A params Optuna": {"low_frac": 0.681, "half_life_h": 133.0,
                        "window_days": 7.7},
    "B edad-apalancamiento": {"low_frac": 0.65, "half_life_h": 72.0,
                              "window_days": 7.0, "edad": True},
    "C asimetría LS": {"low_frac": 0.65, "half_life_h": 72.0,
                       "window_days": 7.0, "ls": True},
    "D velas 15m": {"low_frac": 0.65, "half_life_h": 72.0,
                    "window_days": 7.0, "finas": True},
    "A+B": {"low_frac": 0.681, "half_life_h": 133.0, "window_days": 7.7,
            "edad": True},
    "A+C": {"low_frac": 0.681, "half_life_h": 133.0, "window_days": 7.7,
            "ls": True},
    "A+B+C": {"low_frac": 0.681, "half_life_h": 133.0, "window_days": 7.7,
              "edad": True, "ls": True},
    "A+B+C+D": {"low_frac": 0.681, "half_life_h": 133.0, "window_days": 7.7,
                "edad": True, "ls": True, "finas": True},
}


def main():
    eventos = opt.cargar_eventos()
    velas, rubik = opt.cargar_datos(eventos)
    resultados = {}
    for nombre, cfg in VARIANTES.items():
        errs = {}
        for ev in eventos:
            p = predecir(ev, velas[ev["nombre"]], rubik, cfg)
            errs[ev["nombre"]] = p / ev["real"]
        geo = math.exp(sum(math.log(e) for e in errs.values()) / len(errs))
        resultados[nombre] = (geo, errs)
    base_geo, base_errs = resultados["v1.2 base"]
    print(f"{'variante':<24} {'geo':>6}  " +
          "  ".join(f"{e['nombre'][:12]:>12}" for e in eventos) +
          "   regla formal")
    for nombre, (geo, errs) in resultados.items():
        peor = max(errs[k] / base_errs[k] for k in errs)
        if nombre == "v1.2 base":
            veredicto = "(referencia)"
        elif geo < base_geo and peor <= 1.25:
            veredicto = f"PASA (peor evento {peor:.2f}x vs base)"
        else:
            veredicto = f"NO pasa (peor evento {peor:.2f}x vs base)"
        print(f"{nombre:<24} {geo:>5.2f}x  " +
              "  ".join(f"{errs[e['nombre']]:>11.2f}x" for e in eventos) +
              f"   {veredicto}")
    json.dump({k: {"geo": g, "errores": e}
               for k, (g, e) in resultados.items()},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "variantes_resultados.json"), "w"), indent=1)
    print("\nE (más venues) no entra: sin OI histórico no se puede "
          "reconstruir; su efecto es de escala en vivo, no de forma.")


if __name__ == "__main__":
    main()
