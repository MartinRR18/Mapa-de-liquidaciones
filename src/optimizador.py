#!/usr/bin/env python3
"""
optimizador.py — Motor de ajuste de parámetros del mapa de liquidez BTC
con Optuna (TPE). Martin, 11 dic 2026.

Reconstruye los 6 eventos con liquidación real conocida (3, 4, 6 y 7 dic,
FOMC 9 dic, CPI 10 dic) desde velas 1H y serie Rubik de OKX, y busca los
parámetros que minimizan el error de nivel en escala logarítmica:
  - low_frac: fracción del OI en apalancamiento bajo 1x-3x
  - half_life_h: vida media del decaimiento por antigüedad (salidas/TP)
  - window_days: ventana de entradas

Objetivo: media de (ln(predicho/real))^2 entre eventos. Con 6 eventos y
3 parámetros el sobreajuste es un riesgo real: se reporta también
validación cruzada leave-one-event-out y una variante regularizada
hacia el prior (v1.2: 0.65 / 72h / 7d). El óptimo crudo NO se adopta
automáticamente en ninguna versión; es evidencia para decidir.

Uso (entorno con optuna):
  .venv-optuna/bin/python optimizador.py [--trials 300] [--reg 0.05]
"""
import argparse
import json
import math
import os
import time

import optuna

import mapa_liquidez_v11 as v11

DAY = 24 * 3600 * 1000
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "optimizador_cache.json")

# Eventos: congelamiento (ms UTC), precio, extremo, lado liquidado,
# real equivalente OKX (USD), OI OKX al congelar (USD).
# 3-4 dic se completan desde calibracion_datos.json en cargar_eventos().
EVENTOS = [
    {"nombre": "6 dic squeeze", "freeze_ms": 1796520720000,  # 5 dic 20:12 CST
     "precio": 43680, "extremo": 47314, "lado": "shorts",
     "real": 31.0e6, "oi": 1357e6},
    {"nombre": "7 dic bolsillo 48k", "freeze_ms": 1796597400000,  # 6 dic 17:30 CST
     "precio": 46364, "extremo": 48468, "lado": "shorts",
     "real": 9.9e6, "oi": 1428e6},
    {"nombre": "FOMC 9 dic", "freeze_ms": 1796773020000,  # 8 dic 19:57 CST
     "precio": 47681, "extremo": 51127, "lado": "shorts",
     "real": 24.8e6, "oi": 1475.8e6},
    {"nombre": "CPI 10 dic", "freeze_ms": 1796860740000,  # 9 dic 19:59 CST
     "precio": 49015, "extremo": 46156, "lado": "longs",
     "real": 20.2e6, "oi": 1557.8e6},
]


def cargar_eventos():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "calibracion_datos.json")) as f:
        cd = json.load(f)
    eventos = []
    for label, fecha, start in (("3 dic", "2026-12-03", 1796256000000), ("4 dic", "2026-12-04", 1796342400000)):
        d = cd["days"][fecha]
        eventos.append({
            "nombre": label, "freeze_ms": start, "precio": d["open"],
            "extremo": d["low"], "lado": "longs",
            "real": cd["obs_okx_btc_longs_usd"][fecha],
            "oi": cd["oi_start_usd"][fecha],
            "s_low": d["low"], "s_high": d["high"]})
    return eventos + EVENTOS


def cargar_datos(eventos, max_dias=14):
    """Velas 1H (ventana máxima) por evento + serie Rubik, con caché."""
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            c = json.load(f)
        return c["velas"], {int(k): v for k, v in c["rubik"].items()}
    rubik = v11.fetch_rubik_oi()
    velas = {}
    for ev in eventos:
        velas[ev["nombre"]] = v11.fetch_candles_range(
            ev["freeze_ms"] - max_dias * DAY, ev["freeze_ms"])
        print(f"{ev['nombre']}: {len(velas[ev['nombre']])} velas")
    with open(CACHE, "w") as f:
        json.dump({"velas": velas, "rubik": rubik}, f)
    return velas, rubik


def predecir(ev, velas_ev, rubik, low_frac, half_life_h, window_days):
    desde = ev["freeze_ms"] - int(window_days * DAY)
    candles = [r for r in velas_ev if int(r[0]) >= desde]
    entries = v11.build_entries(candles, rubik, ev["freeze_ms"],
                                half_life_h=half_life_h)
    if not entries:
        return None
    s_low = ev.get("s_low", min(ev["precio"], ev["extremo"]))
    s_high = ev.get("s_high", max(ev["precio"], ev["extremo"]))
    pl, ps = v11.swept_notionals(entries, candles, ev["oi"], ev["precio"],
                                 s_low, s_high, v11.lev_weights(low_frac),
                                 alive_filter=True)
    return pl if ev["lado"] == "longs" else ps


def errores(eventos, velas, rubik, params):
    out = {}
    for ev in eventos:
        p = predecir(ev, velas[ev["nombre"]], rubik, **params)
        out[ev["nombre"]] = (p / ev["real"]) if p else float("nan")
    return out


def objetivo_factory(eventos, velas, rubik, reg=0.0):
    prior = {"low_frac": 0.65, "half_life_h": 72.0, "window_days": 7.0}

    def objetivo(trial):
        params = {
            "low_frac": trial.suggest_float("low_frac", 0.30, 0.85),
            "half_life_h": trial.suggest_float("half_life_h", 12, 336,
                                               log=True),
            "window_days": trial.suggest_float("window_days", 2, 14),
        }
        errs = errores(eventos, velas, rubik, params)
        mse = sum(math.log(e) ** 2 for e in errs.values()) / len(errs)
        if reg:
            mse += reg * ((params["low_frac"] - prior["low_frac"]) / 0.1) ** 2
            mse += reg * (math.log(params["half_life_h"] / 72.0)) ** 2
            mse += reg * ((params["window_days"] - 7.0) / 3.0) ** 2
        return mse
    return objetivo


def resumir(nombre, errs):
    geo = math.exp(sum(math.log(e) for e in errs.values()) / len(errs))
    print(f"{nombre:<28} geo {geo:.2f}x  " +
          "  ".join(f"{k} {v:.2f}x" for k, v in errs.items()))
    return geo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=300)
    ap.add_argument("--reg", type=float, default=0.05,
                    help="regularización hacia el prior v1.2 (0 = crudo)")
    args = ap.parse_args()
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    eventos = cargar_eventos()
    velas, rubik = cargar_datos(eventos)

    print("== Líneas base (reconstrucción) ==")
    resumir("v1.1 (0.45/72h/7d)", errores(
        eventos, velas, rubik,
        {"low_frac": 0.45, "half_life_h": 72.0, "window_days": 7.0}))
    resumir("v1.2 (0.65/72h/7d)", errores(
        eventos, velas, rubik,
        {"low_frac": 0.65, "half_life_h": 72.0, "window_days": 7.0}))

    for reg, etiqueta in ((0.0, "óptimo crudo"), (args.reg, "regularizado")):
        estudio = optuna.create_study(
            direction="minimize",
            sampler=optuna.samplers.TPESampler(seed=42))
        estudio.optimize(objetivo_factory(eventos, velas, rubik, reg),
                         n_trials=args.trials)
        p = estudio.best_params
        print(f"\n== Optuna {etiqueta} ({args.trials} trials) ==")
        print(f"low_frac {p['low_frac']:.3f} · half_life "
              f"{p['half_life_h']:.0f}h · ventana {p['window_days']:.1f}d")
        resumir(etiqueta, errores(eventos, velas, rubik, p))

    print("\n== Validación cruzada leave-one-event-out (regularizado) ==")
    for fuera in eventos:
        resto = [e for e in eventos if e is not fuera]
        estudio = optuna.create_study(
            direction="minimize",
            sampler=optuna.samplers.TPESampler(seed=42))
        estudio.optimize(objetivo_factory(resto, velas, rubik, args.reg),
                         n_trials=150)
        p = estudio.best_params
        err = errores([fuera], velas, rubik, p)[fuera["nombre"]]
        print(f"sin {fuera['nombre']:<18} params low {p['low_frac']:.2f} "
              f"hl {p['half_life_h']:.0f}h vent {p['window_days']:.1f}d "
              f"-> error en el evento fuera: {err:.2f}x")
    print("\nOjo: 6 eventos, 3 parámetros. El óptimo es evidencia para "
          "decidir, no se adopta solo; la prueba que vale es el próximo "
          "evento fuera de muestra.")


if __name__ == "__main__":
    main()
