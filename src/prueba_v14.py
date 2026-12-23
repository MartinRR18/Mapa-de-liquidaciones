#!/usr/bin/env python3
"""
prueba_v14.py — Prueba de la v1.4 candidata contra todos los eventos
disponibles (17 dic 2026, plan aprobado por Martin).

Eventos: los 6 de calibración (3, 4, 6, 7 dic, FOMC 9 dic, CPI
10 dic; reconstrucción de optimizador.py, reales equivalentes OKX de
la época) + los 3 barridos limpios 14/15/16 dic contados como UN
solo episodio (cluster) en el agregado, con detalle por día. Total:
7 unidades de evidencia.

Ajusta (REALIZATION, DEAD_MASS_RETURN) de mapa_liquidez_v14.py por
búsqueda en rejilla minimizando la media de (ln predicho/real)^2
sobre las 7 unidades, con validación leave-one-event-out (dejar una
unidad fuera, reajustar, predecirla). Todo ajuste es IN-SAMPLE sobre
estos eventos: la prueba que decide adopción es el próximo evento
independiente, fuera de muestra. Regla de aceptación de Martin vs
la madre v1.3: media geométrica mejora en todas las unidades,
ninguna unidad empeora >25% (distancia logarítmica a 1), parámetros
estables en LOO.

Escalas: principal histórica 11.6% (comparable con calificaciones
14/15/16 dic) y, donde existe, contra longs OKX reales de CoinGlass
(solo cluster 14-16 dic; en los 6 de calibración el real ya era un
equivalente OKX estimado y no hay desglose OKX separado guardado).

Uso:  .venv-optuna/bin/python src/prueba_v14.py   (desde la raíz)
      python3 src/prueba_v14.py                  (también funciona:
      no usa optuna, solo el caché de optimizador.py)
Guarda datos/v14_prueba_resultados.json.
"""
import datetime
import json
import math
import os

import mapa_liquidez_v13 as v13
import mapa_liquidez_v14 as v14

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DAY = 24 * 3600 * 1000
CACHE_CLUSTER = os.path.join(HERE, "prueba_v14_cache.json")
# Parámetros históricos de la prueba del 17 dic 2026, fijados: desde
# el 22 dic los módulos leen el estado vigente aplicado y esta prueba
# debe seguir reproduciendo su resultado original.
LOW_HIST, HALF_HIST, WINDOW_HIST = 0.681, 133.0, 7.7

# --- eventos de calibración (mismos que optimizador.py) --------------
EVENTOS_CAL = [
    {"nombre": "6 dic squeeze", "freeze_ms": 1796520720000,
     "precio": 43680, "extremo": 47314, "lado": "shorts",
     "real": 31.0e6, "oi": 1357e6},
    {"nombre": "7 dic bolsillo 48k", "freeze_ms": 1796597400000,
     "precio": 46364, "extremo": 48468, "lado": "shorts",
     "real": 9.9e6, "oi": 1428e6},
    {"nombre": "FOMC 9 dic", "freeze_ms": 1796773020000,
     "precio": 47681, "extremo": 51127, "lado": "shorts",
     "real": 24.8e6, "oi": 1475.8e6},
    {"nombre": "CPI 10 dic", "freeze_ms": 1796860740000,
     "precio": 49015, "extremo": 46156, "lado": "longs",
     "real": 20.2e6, "oi": 1557.8e6},
]

# --- cluster 14-16 dic (docs/calificacion-evento-2026-12-*.md) -------
# real_116: equivalente OKX al 11.6% histórico; real_okx: longs OKX
# reportados por CoinGlass; pred_v13_snapshot: predicho escala OKX
# del snapshot congelado (validación de la reconstrucción).
CLUSTER = [
    {"nombre": "14 dic", "snap": "2026-12-13", "precio": 47215,
     "extremo": 45020, "real_116": 28.83e6, "real_okx": 8.95e6,
     "pred_v13_snapshot": 56.5e6},
    {"nombre": "15 dic", "snap": "2026-12-14", "precio": 45543,
     "extremo": 43651.9, "real_116": 21.00e6, "real_okx": 8.73e6,
     "pred_v13_snapshot": 34.2e6},
    {"nombre": "16 dic", "snap": "2026-12-15", "precio": 44550,
     "extremo": 42466.4, "real_116": 18.41e6, "real_okx": 5.38e6,
     "pred_v13_snapshot": 49.7e6},
]


def cargar_calibracion():
    with open(os.path.join(ROOT, "datos", "calibracion_datos.json")) as f:
        cd = json.load(f)
    eventos = []
    for label, fecha, start in (("3 dic", "2026-12-03", 1796256000000),
                                ("4 dic", "2026-12-04", 1796342400000)):
        d = cd["days"][fecha]
        eventos.append({"nombre": label, "freeze_ms": start,
                        "precio": d["open"], "extremo": d["low"],
                        "lado": "longs",
                        "real": cd["obs_okx_btc_longs_usd"][fecha],
                        "oi": cd["oi_start_usd"][fecha],
                        "s_low": d["low"], "s_high": d["high"]})
    eventos += EVENTOS_CAL
    with open(os.path.join(HERE, "optimizador_cache.json")) as f:
        c = json.load(f)
    return eventos, c["velas"], {int(k): v for k, v in c["rubik"].items()}


def cargar_cluster():
    """Velas 1H previas a cada congelamiento 20:00 CST, con caché."""
    if os.path.exists(CACHE_CLUSTER):
        with open(CACHE_CLUSTER) as f:
            c = json.load(f)
        return c["velas"], {int(k): v for k, v in c["rubik"].items()}
    rubik = v13.fetch_rubik_oi()
    velas = {}
    for ev in CLUSTER:
        end = int(datetime.datetime.fromisoformat(
            ev["snap"] + "T20:00:00-06:00").timestamp() * 1000)
        velas[ev["nombre"]] = v13.fetch_candles_range(
            end - int(WINDOW_HIST * 24) * 3600000, end)
        print(f"{ev['nombre']}: {len(velas[ev['nombre']])} velas")
    with open(CACHE_CLUSTER, "w") as f:
        json.dump({"velas": velas, "rubik": rubik}, f)
    return velas, rubik


def entries_de(candles, rubik, freeze_ms):
    return v13.build_entries(candles, rubik, freeze_ms,
                             half_life_h=HALF_HIST)


def pred_cal(ev, candles, rubik, dead):
    """Predicho barrido (sin factor de realización) en un evento de
    calibración, convención continua de optimizador.py."""
    desde = ev["freeze_ms"] - int(WINDOW_HIST * DAY)
    cs = [r for r in candles if int(r[0]) >= desde]
    entries = entries_de(cs, rubik, ev["freeze_ms"])
    s_low = ev.get("s_low", min(ev["precio"], ev["extremo"]))
    s_high = ev.get("s_high", max(ev["precio"], ev["extremo"]))
    pl, ps = v14.swept_notionals(entries, cs, ev["oi"], ev["precio"],
                                 s_low, s_high, v13.lev_weights(LOW_HIST),
                                 realization=1.0, dead_mass_return=dead)
    return pl if ev["lado"] == "longs" else ps


def pred_cluster(ev, candles, rubik, dead):
    """Predicho escala OKX (sin realización) en un día del cluster,
    convención de bandas de la calificación: bandas $500 desde la del
    extremo hasta la anterior a la del precio de congelamiento."""
    with open(os.path.join(
            ROOT, "datos", "snapshots",
            f"mapa_snapshot_{ev['snap']}_2000_v13.json")) as f:
        snap = json.load(f)
    end = int(datetime.datetime.fromisoformat(
        ev["snap"] + "T20:00:00-06:00").timestamp() * 1000)
    entries = entries_de(candles, rubik, end)
    bands = v14.build_map(ev["precio"], snap["total_oi_usd"], entries,
                          candles, v13.lev_weights(LOW_HIST), span=0.5,
                          realization=1.0, dead_mass_return=dead)
    frac = snap["oi_usd"]["OKX"] / snap["total_oi_usd"]
    lo_b = math.floor(ev["extremo"] / 500) * 500
    hi_b = math.floor(ev["precio"] / 500) * 500 - 500
    return sum(v["long_usd"] for b, v in bands.items()
               if lo_b <= b <= hi_b) * frac


def neto_cluster(ev, candles, rubik, dead):
    """(arriba, abajo) ±10% al congelamiento, para dirección."""
    with open(os.path.join(
            ROOT, "datos", "snapshots",
            f"mapa_snapshot_{ev['snap']}_2000_v13.json")) as f:
        snap = json.load(f)
    end = int(datetime.datetime.fromisoformat(
        ev["snap"] + "T20:00:00-06:00").timestamp() * 1000)
    entries = entries_de(candles, rubik, end)
    bands = v14.build_map(ev["precio"], snap["total_oi_usd"], entries,
                          candles, v13.lev_weights(LOW_HIST), span=0.10,
                          realization=1.0, dead_mass_return=dead)
    up = sum(v["short_usd"] for b, v in bands.items() if b >= ev["precio"])
    down = sum(v["long_usd"] for b, v in bands.items() if b < ev["precio"])
    return up, down


def geo(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def main():
    ev_cal, velas_cal, rubik_cal = cargar_calibracion()
    velas_cl, rubik_cl = cargar_cluster()

    # Predicho base (sin realización) por evento y valor de `dead`.
    deads = [i / 20 for i in range(21)]          # 0.00 .. 1.00
    base_cal = {d: [pred_cal(ev, velas_cal[ev["nombre"]], rubik_cal, d)
                    for ev in ev_cal] for d in deads}
    base_cl = {d: [pred_cluster(ev, velas_cl[ev["nombre"]], rubik_cl, d)
                   for ev in CLUSTER] for d in deads}

    print("Validación reconstrucción cluster (dead=1, sin realización) "
          "vs snapshot congelado v1.3:")
    for ev, p in zip(CLUSTER, base_cl[1.0]):
        print(f"  {ev['nombre']}: reconstruido ${p/1e6:.1f}M vs "
              f"snapshot ${ev['pred_v13_snapshot']/1e6:.1f}M "
              f"({p/ev['pred_v13_snapshot']-1:+.1%})")

    def factores(realiz, dead):
        """Factores por unidad: 6 calibración + cluster (geo 3 días)."""
        f_cal = [realiz * p / ev["real"]
                 for p, ev in zip(base_cal[dead], ev_cal)]
        f_cl = [realiz * p / ev["real_116"]
                for p, ev in zip(base_cl[dead], CLUSTER)]
        return f_cal, f_cl, f_cal + [geo(f_cl)]

    def objetivo(realiz, dead, unidades=None):
        _, _, f = factores(realiz, dead)
        idx = unidades if unidades is not None else range(len(f))
        return sum(math.log(f[i]) ** 2 for i in idx) / len(list(idx))

    def ajustar(unidades=None, reg=0.0):
        mejor = None
        for dead in deads:
            for ri in range(30, 101):
                realiz = ri / 100
                obj = objetivo(realiz, dead, unidades)
                if reg:
                    # Regularización hacia la madre v1.3 (1, 1), igual
                    # que el Optuna regularizado que creó la v1.3:
                    # con 7 unidades el óptimo crudo se pasa de frenada
                    # y rompe la regla en eventos ya subpredichos.
                    obj += reg * (((1 - realiz) / 0.1) ** 2
                                  + ((1 - dead) / 0.5) ** 2)
                if mejor is None or obj < mejor[0]:
                    mejor = (obj, realiz, dead)
        return mejor[1], mejor[2]

    realiz_crudo, dead_crudo = ajustar()
    print(f"\nAjuste crudo in-sample (7 unidades): "
          f"REALIZATION={realiz_crudo:.2f} "
          f"DEAD_MASS_RETURN={dead_crudo:.2f}")
    realiz, dead = ajustar(reg=0.02)
    print(f"Ajuste regularizado hacia v1.3 (candidato): "
          f"REALIZATION={realiz:.2f} DEAD_MASS_RETURN={dead:.2f}")

    # Solo realización (dead=1) y solo masa muerta (realiz=1), para
    # ver la confusión entre parámetros.
    r_solo = min((objetivo(ri / 100, 1.0), ri / 100)
                 for ri in range(30, 101))[1]
    d_solo = min((objetivo(1.0, d), d) for d in deads)[1]
    print(f"Solo realización (dead=1): {r_solo:.2f} | "
          f"solo masa muerta (realiz=1): dead={d_solo:.2f}")

    f13_cal, f13_cl, f13 = factores(1.0, 1.0)
    f14_cal, f14_cl, f14 = factores(realiz, dead)
    nombres = [ev["nombre"] for ev in ev_cal] + ["cluster 14-16 dic"]
    print("\nNivel, factor predicho/real (escala histórica 11.6% / "
          "equivalente OKX de calibración):")
    print(f"{'evento':<20} {'v1.3':>7} {'v1.4':>7}")
    for n, a, b in zip(nombres, f13, f14):
        print(f"{n:<20} {a:>6.2f}x {b:>6.2f}x")
    for ev, a, b in zip(CLUSTER, f13_cl, f14_cl):
        print(f"  detalle {ev['nombre']:<11} {a:>6.2f}x {b:>6.2f}x   "
              f"vs OKX real: v1.3 {a*ev['real_116']/ev['real_okx']:.2f}x "
              f"v1.4 {b*ev['real_116']/ev['real_okx']:.2f}x")
    print(f"Media geométrica (7 unidades): v1.3 {geo(f13):.2f}x -> "
          f"v1.4 {geo(f14):.2f}x")

    print("\nLeave-one-event-out (reajustar sin una unidad, predecirla):")
    loo = []
    for i, n in enumerate(nombres):
        resto = [j for j in range(len(nombres)) if j != i]
        r_i, d_i = ajustar(resto, reg=0.02)
        _, _, f_i = factores(r_i, d_i)
        loo.append({"fuera": n, "realization": r_i, "dead": d_i,
                    "factor_fuera": f_i[i], "factor_v13": f13[i]})
        print(f"  sin {n:<20} realiz {r_i:.2f} dead {d_i:.2f} -> "
              f"factor fuera {f_i[i]:.2f}x (v1.3 {f13[i]:.2f}x)")

    print("\nDirección cluster (neto ±10% al congelamiento; barrido a "
          "la baja los 3 días):")
    direccion = []
    for ev in CLUSTER:
        up13, dn13 = neto_cluster(ev, velas_cl[ev["nombre"]], rubik_cl, 1.0)
        up14, dn14 = neto_cluster(ev, velas_cl[ev["nombre"]], rubik_cl, dead)
        direccion.append({"dia": ev["nombre"],
                          "v13_abajo_sobre_arriba": dn13 / up13,
                          "v14_abajo_sobre_arriba": dn14 / up14})
        print(f"  {ev['nombre']}: abajo/arriba v1.3 {dn13/up13:.2f} "
              f"v1.4 {dn14/up14:.2f} (ambas apuntan abajo si >1)")

    # Regla de aceptación vs v1.3
    mejora_geo = geo(f14) < geo(f13)
    empeora = []
    for n, a, b in zip(nombres, f13, f14):
        if abs(math.log(b)) > 1.25 * abs(math.log(a)):
            empeora.append(n)
    rs = [x["realization"] for x in loo]
    ds = [x["dead"] for x in loo]
    print("\nRegla de aceptación vs v1.3 (in-sample, no decide adopción):")
    print(f"  media geométrica mejora: {mejora_geo} "
          f"({geo(f13):.2f}x -> {geo(f14):.2f}x)")
    print(f"  unidades que empeoran >25% (distancia log a 1): "
          f"{empeora if empeora else 'ninguna'}")
    print(f"  estabilidad LOO: realiz {min(rs):.2f}-{max(rs):.2f}, "
          f"dead {min(ds):.2f}-{max(ds):.2f}")

    salida = {
        "fecha": "2026-12-17", "in_sample": True,
        "realization": realiz, "dead_mass_return": dead,
        "realization_crudo": realiz_crudo, "dead_crudo": dead_crudo,
        "solo_realization": r_solo, "solo_dead": d_solo,
        "unidades": nombres, "factores_v13": f13, "factores_v14": f14,
        "geo_v13": geo(f13), "geo_v14": geo(f14),
        "cluster_detalle": [
            {"dia": ev["nombre"], "factor_v13": a, "factor_v14": b,
             "factor_v13_okx_real": a * ev["real_116"] / ev["real_okx"],
             "factor_v14_okx_real": b * ev["real_116"] / ev["real_okx"]}
            for ev, a, b in zip(CLUSTER, f13_cl, f14_cl)],
        "loo": loo, "direccion_cluster": direccion,
        "regla": {"mejora_geo": mejora_geo, "empeora_25": empeora},
    }
    with open(os.path.join(ROOT, "datos", "v14_prueba_resultados.json"),
              "w") as f:
        json.dump(salida, f, indent=2)
    print("\nGuardado: datos/v14_prueba_resultados.json")
    print("Ojo: ajuste in-sample sobre 7 unidades (cluster = 1). "
          "La v1.4 queda candidata; la decide el próximo evento "
          "independiente fuera de muestra.")


if __name__ == "__main__":
    main()
