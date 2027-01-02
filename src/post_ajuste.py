#!/usr/bin/env python3
"""
post_ajuste.py — Etapa 2 del ciclo adoptado por Martin el 22 dic 2026.

Esquema: versión = ESTRUCTURA (v1, v1.1, v1.2, v1.3, v1.3.1, v1.4).
Recalibrar NO crea versión nueva; los parámetros son el estado vigente
con fecha de cada estructura. Ciclo en dos etapas:
  1) Calificación real: predicción congelada vs liquidaciones reales.
  2) Post-ajuste (esto): cada estructura se optimiza/recalibra con
     TODA la historia y se reporta su ajuste global actualizado.

Historia (9 unidades de evidencia, corrida noche 22 dic 2026):
  - 6 eventos de calibración (3, 4, 6, 7 dic, FOMC 9 dic, CPI 10 dic;
    reconstrucción de optimizador.py, reales equivalentes OKX).
  - Cluster 14-16 dic como UNA unidad (media geométrica de 3 días).
  - Evento 20->21 dic 2026 (mínimo $44,423) con peso 0.5: su dato
    real llegó 3h28 tarde (CoinGlass 23:28 CST, longs 24h $68.11M,
    sin desglose OKX; real escala histórica 11.6% = $7.90M) y el
    colector mostró cambio de estado durante la ventana (OI en BTC
    +5.1% y ratio L/S 2.24->2.81 foto->mínimo). Entra etiquetado y
    con menor peso, no con el mismo que un evento bien capturado.
    Para comparabilidad se usan las mismas bandas para todas las
    versiones (precio foto común $45,978), sin el artefacto de la
    banda extra de v1/v1.1/v1.4 por generación retrasada.
  - Evento 21->22 dic 2026 (squeeze alcista, máximo $49,577.9,
    foto $44,983, peso 1.0): CoinGlass 20:06 CST, shorts BTC 24h
    $256.148M; entra en escala histórica 11.6% ($29.713M), la misma
    del cluster y del 20->21 dic. La escala principal de etapa 1
    (OKX real, shorts $11.344M) no se mezcla aquí: cambiar la vara
    solo en el evento nuevo haría que los parámetros persiguieran
    la medición y no el modelo. Bandas de shorts 45,000-49,000.

Objetivo variacional por estructura: minimizar la media ponderada de
(ln predicho/real)^2 sobre las 9 unidades, regularizado hacia los
parámetros vigentes (penalización cuadrática normalizada, lambda
0.02, igual espíritu que el Optuna regularizado de la v1.3 y la
rejilla regularizada de la v1.4). Solo se mueven los parámetros que
cada estructura permite; NO se reoptimizan los pesos por tier (6-9
pesos con 9 unidades memorizaría la muestra; en v1 se permite un
solo grado de libertad, una inclinación alpha de los pesos hacia
apalancamiento alto/bajo).

Parámetros libres por estructura:
  v1     alpha (inclinación de pesos 5x-100x); entradas 24h fijas.
  v1.1   low_frac (vida media 72h y ventana 7d son estructura).
  v1.2   low_frac (misma estructura que v1.1: al recalibrar ambas
         con la misma historia tienden a converger; se reporta).
  v1.3   low_frac, half_life_h, window_days.
  v1.3.1 low_frac, half_life_h, window_days, tilt (asimetría L/S;
         ratio histórico de datos/historicos/okx_ls_ratio_1h.csv).
  v1.4   low_frac, half_life_h, window_days, realization, dead.

Además del ajuste global in-sample se reporta leave-one-event-out
por estructura (recalibrar sin una unidad y predecirla): esa es la
medida honesta de poder predictivo, separada del ajuste global.

Salidas: datos/post_ajuste_2026-12-22-noche.json y
docs/post-ajuste-2026-12-22-noche.md. NO sobrescribe
datos/parametros_vigentes.json: aplicar el objetivo nuevo al
congelamiento lo decide Martin (la regla amortiguada del 22 dic
fue para aquella corrida). No sube nada a GitHub, no cambia el
default del gráfico (v1.2).

Uso: python3 src/post_ajuste.py   (desde la raíz; requiere numpy,
     ya en requirements.txt por calibracion.py)
"""
import datetime
import json
import math
import os

import numpy as np

import mapa_liquidez as v1
import mapa_liquidez_v11 as v11

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DAY = 24 * 3600 * 1000
CACHE = os.path.join(HERE, "post_ajuste_cache.json")
FECHA = "2027-01-01"
LAMBDA_REG = 0.02
PESO_TARDIO = 0.5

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
CLUSTER = [
    {"nombre": "14 dic", "snap": "2026-12-13", "precio": 47215,
     "extremo": 45020, "real": 28.83e6},
    {"nombre": "15 dic", "snap": "2026-12-14", "precio": 45543,
     "extremo": 43651.9, "real": 21.00e6},
    {"nombre": "16 dic", "snap": "2026-12-15", "precio": 44550,
     "extremo": 42466.4, "real": 18.41e6},
]
EV21 = {"nombre": "20->21 dic (tardío)", "snap": "2026-12-20",
        "precio": 45978, "extremo": 44423, "real": 68.11e6 * 0.116}
# Evento 21->22 dic 2026: barrido alcista, máximo OKX 15m $49,577.9
# (22 dic 16:15 CST) desde foto $44,983. CoinGlass 20:06 CST: shorts
# BTC 24h $256.148M, OKX shorts $11.344M (escala principal etapa 1).
# Para recalibrar se usa la escala histórica 11.6% ($29.713M), la
# misma con la que entraron cluster y 20->21 dic: mezclar el OKX real
# (4.4% de los shorts) solo en este evento haría que los parámetros
# persiguieran un cambio de vara de medición, no del modelo.
# Bandas de shorts 45,000-49,000 (la foto llega a +10% = $49,481;
# el extremo entró a la banda 49,500, que la foto no tiene).
EV22 = {"nombre": "21->22 dic squeeze", "snap": "2026-12-21",
        "precio": 44983, "extremo": 49577.9, "lado": "shorts",
        "real": 256148221.382643 * 0.116, "ls": 2.79}
# Evento 23->24 dic 2026: barrido alcista, máximo OKX 15m $49,970
# (24 dic 10:15 CST) desde foto $47,086/$47,051. CoinGlass lectura
# 20:08-20:09 CST: shorts BTC 24h $135.580M, OKX shorts $4.288M
# (3.2%, escala principal etapa 1). Para recalibrar se usa la escala
# histórica 11.6% ($15.727M), misma vara que cluster, 20->21 y
# 21->22 dic. Bandas de shorts 47,500-49,500.
EV24 = {"nombre": "23->24 dic squeeze", "snap": "2026-12-23",
        "precio": 47086, "extremo": 49970, "lado": "shorts",
        "real": 135579741.8136225 * 0.116, "ls": 2.38}
# Evento 29->30 dic 2026: barrido alcista, máximo OKX 15m $51,724.4
# (30 dic 19:00 CST) desde foto $48,174. CoinGlass lectura
# ~20:07-20:08 CST: shorts BTC 24h $351.30M (sección por exchange),
# OKX shorts $8.26M (2.4%, escala principal etapa 1). Para
# recalibrar se usa la escala histórica 11.6% ($40.751M), misma vara
# que cluster, 20->21, 21->22 y 23->24 dic. Bandas de shorts
# 48,500-51,500. Foto v1.3 OKX-only (frac_okx=1.0).
EV30 = {"nombre": "29->30 dic squeeze", "snap": "2026-12-29",
        "precio": 48174, "extremo": 51724.4, "lado": "shorts",
        "real": 351.30e6 * 0.116, "ls": 2.08}
# Evento 30->31 dic 2026: barrido bajista, mínimo OKX 15m $48,812.4
# (31 dic 10:45 CST) desde foto $50,819. CoinGlass lectura
# ~20:05-20:06 CST: longs BTC 24h $91.950M, OKX longs $6.759M
# (7.35%, escala principal etapa 1). Para recalibrar se usa la escala
# histórica 11.6% ($10.666M), misma vara que cluster, 20->21, 21->22,
# 23->24 y 29->30 dic. Bandas de longs 48,500-50,000. Evento
# independiente: lado contrario al squeeze 29->30 (longs liquidados,
# no continuación del cierre de shorts), peso 1.0.
EV31 = {"nombre": "30->31 dic barrido", "snap": "2026-12-30",
        "precio": 50819, "extremo": 48812.4, "lado": "longs",
        "real": 91950394.33517553 * 0.116, "ls": 1.58}
# Evento 31 dic 2026 -> 1 ene 2027: barrido bajista, minimo OKX 15m
# $46,367 (1 ene 18:15 hora CDMX) desde foto $49,163. Primera
# calificacion con la vara principal nueva aprobada por Martin el
# 1 ene 2027 (feed directo OKX, longs $33.99M piso; etapa 1 en
# docs/calificacion-evento-2027-01-01.md). Para recalibrar se usa la
# escala historica 11.6% sobre CoinGlass (lectura ~20:08-20:09 hora
# CDMX, longs BTC 24h $227.314M -> $26.368M), misma vara que el
# resto de la historia: NO se mezcla la vara nueva en la media
# geometrica. Los factores en vara principal nueva van como serie
# aparte en el documento. Bandas de longs 46,000-48,500. Segunda
# ventana bajista seguida tras 30->31 dic, pero con estabilizacion,
# subida sobre la foto y OI reconstruido (+4.6% OKX) entre ambas:
# independiente con salvedad, peso 1.0.
EV01 = {"nombre": "31dic->1ene barrido", "snap": "2026-12-31",
        "precio": 49163, "extremo": 46367, "lado": "longs",
        "real": 227314212.541 * 0.116, "ls": 2.04}


def ts_cst(fecha):
    return int(datetime.datetime.fromisoformat(
        fecha + "T20:00:00-06:00").timestamp() * 1000)


def cargar_ls():
    ls = {}
    ruta = os.path.join(ROOT, "datos", "historicos",
                        "okx_ls_ratio_1h.csv")
    with open(ruta) as f:
        next(f)
        for linea in f:
            ts, ratio = linea.strip().split(",")
            ls[int(ts)] = float(ratio)
    return ls


def ls_en(ls, freeze_ms):
    cand = [t for t in ls if t <= freeze_ms]
    return ls[max(cand)] if cand else 1.0


def cargar_datos():
    """Velas 1H (12d) + Rubik por sub-evento, con caché local."""
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            c = json.load(f)
        velas = c["velas"]
        faltan = [ev for ev in CLUSTER + [EV21, EV22, EV24, EV30, EV31, EV01]
                  if ev["nombre"] not in velas]
        for ev in faltan:
            end = ts_cst(ev["snap"])
            velas[ev["nombre"]] = v11.fetch_candles_range(
                end - 12 * DAY, end)
            print(f"{ev['nombre']}: {len(velas[ev['nombre']])} velas")
        # Refrescar Rubik en cada corrida: la foto congelada usó el
        # Rubik vivo de su hora; con el caché viejo (hasta 22 dic)
        # la reconstrucción del evento 30->31 dic salía ~40% abajo
        # de la foto en v1.1-v1.4. Fusionar el fresco acerca el
        # factor "antes" al de la foto (v1.3: 1.75x vs 1.66x etapa 1).
        rubik = {int(k): v for k, v in c["rubik"].items()}
        fresco = v11.fetch_rubik_oi()
        if fresco:
            rubik.update(fresco)
        with open(CACHE, "w") as f:
            json.dump({"velas": velas, "rubik": rubik}, f)
        return velas, rubik
    with open(os.path.join(HERE, "optimizador_cache.json")) as f:
        c = json.load(f)
    velas = dict(c["velas"])
    rubik = {int(k): v for k, v in c["rubik"].items()}
    for ev in CLUSTER + [EV21, EV22, EV24, EV30, EV31, EV01]:
        end = ts_cst(ev["snap"])
        velas[ev["nombre"]] = v11.fetch_candles_range(end - 12 * DAY, end)
        print(f"{ev['nombre']}: {len(velas[ev['nombre']])} velas")
    rubik.update(v11.fetch_rubik_oi())
    with open(CACHE, "w") as f:
        json.dump({"velas": velas, "rubik": rubik}, f)
    return velas, rubik


def cargar_eventos():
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
    for ev in eventos:
        ev["tipo"] = "cal"
    bandas = []
    for ev in CLUSTER + [EV21, EV22, EV24, EV30, EV31, EV01]:
        e = dict(ev)
        e["tipo"] = "bandas"
        e["freeze_ms"] = ts_cst(ev["snap"])
        e["lado"] = ev.get("lado", "longs")
        with open(os.path.join(
                ROOT, "datos", "snapshots",
                f"mapa_snapshot_{ev['snap']}_2000_v13.json")) as f:
            snap = json.load(f)
        e["oi_total"] = snap["total_oi_usd"]
        e["frac_okx"] = snap["oi_usd"]["OKX"] / snap["total_oi_usd"]
        bandas.append(e)
    return eventos, bandas


# --- predictor vectorizado por estructura ----------------------------
LEVS = [1, 2, 3, 5, 10, 20, 25, 50, 100]
LEVS_V1 = [5, 10, 20, 25, 50, 100]


def precomputar(ev, candles, rubik):
    """Arreglos por sub-evento: entradas, viva/barrida por tier.
    La predicción es lineal en los pesos salvo la renormalización de
    masa muerta, así que cada evaluación es álgebra matricial chica."""
    cs = [r for r in candles if int(r[0]) < ev["freeze_ms"]]
    ts = np.array([int(r[0]) for r in cs], dtype=float)
    h = np.array([float(r[2]) for r in cs])
    l = np.array([float(r[3]) for r in cs])
    c = np.array([float(r[4]) for r in cs])
    vol = np.array([float(r[6]) for r in cs])
    tp = (h + l + c) / 3.0
    age_h = np.maximum(0.0, (ev["freeze_ms"] - (ts + 1800000)) / 3600000.0)
    doi = np.ones(len(cs))
    for i, t in enumerate(ts):
        t = int(t)
        if t in rubik and (t - 3600000) in rubik and rubik[t - 3600000] > 0:
            doi[i] = v11.doi_factor(
                (rubik[t] - rubik[t - 3600000]) / rubik[t - 3600000])
    suf_min, suf_max = v11._suffix_extremes(cs)
    smin = np.array([x if x is not None else np.inf for x in suf_min])
    smax = np.array([x if x is not None else -np.inf for x in suf_max])

    def matrices(levs, entradas):
        liq_l = entradas[:, None] * (1 - 1 / np.array(levs)[None, :]
                                     + v11.MM)
        liq_s = entradas[:, None] * (1 + 1 / np.array(levs)[None, :]
                                     - v11.MM)
        viva_l = smin[:, None] > liq_l
        viva_s = smax[:, None] < liq_s
        if ev["tipo"] == "cal":
            s_low = ev.get("s_low", min(ev["precio"], ev["extremo"]))
            s_high = ev.get("s_high", max(ev["precio"], ev["extremo"]))
            barr_l = (liq_l >= s_low) & (liq_l < ev["precio"])
            barr_s = (liq_s > ev["precio"]) & (liq_s <= s_high)
        elif ev["lado"] == "shorts":
            lo_b = math.floor(ev["precio"] / 500) * 500 + 500
            # tope: última banda de la foto (+10% sobre el precio)
            hi_b = min(math.floor(ev["extremo"] / 500) * 500,
                       math.floor(ev["precio"] * 1.1 / 500) * 500)
            banda = np.floor(liq_s / 500) * 500
            barr_s = (banda >= lo_b) & (banda <= hi_b)
            barr_l = np.zeros_like(barr_s)
        else:
            lo_b = math.floor(ev["extremo"] / 500) * 500
            hi_b = math.floor(ev["precio"] / 500) * 500 - 500
            banda = np.floor(liq_l / 500) * 500
            barr_l = (banda >= lo_b) & (banda <= hi_b)
            barr_s = np.zeros_like(barr_l)
        return viva_l, viva_s, barr_l, barr_s

    return {"ts": ts, "age_h": age_h, "base": vol * doi, "vol": vol,
            "cierre": c,
            "mat": matrices(LEVS, tp),
            "mat_v1": matrices(LEVS_V1, c)}


def _lado(share, pesos, viva, barrida, dead):
    m = share[:, None] * pesos[None, :] * viva
    tot = m.sum()
    if tot <= 0:
        return 0.0
    escala = (tot + dead * (1.0 - tot)) / tot
    return float((m * barrida).sum() * escala)


def predecir(version, params, ev, pre, ls):
    if version == "v1":
        mask = pre["ts"] >= ev["freeze_ms"] - DAY
        share = pre["vol"][mask] / pre["vol"][mask].sum()
        alpha = params["alpha"]
        pesos = np.array([v1.LEV_WEIGHTS[lev] * lev ** alpha
                          for lev in LEVS_V1])
        pesos = pesos / pesos.sum()
        viva_l, viva_s, barr_l, barr_s = [x[mask] for x in pre["mat_v1"]]
        # v1: sin filtro de vivas (viva = todo True), sin renormalizar
        pl = float((share[:, None] * pesos[None, :] * barr_l).sum())
        ps = float((share[:, None] * pesos[None, :] * barr_s).sum())
        oi = ev["oi"] if ev["tipo"] == "cal" else ev["oi_total"] * ev["frac_okx"]
        return oi * 0.5 * (pl if ev["lado"] == "longs" else ps)
    window = params.get("window_days", 7.0)
    half = params.get("half_life_h", 72.0)
    mask = pre["ts"] >= ev["freeze_ms"] - int(window * DAY)
    w = pre["base"][mask] * 0.5 ** (pre["age_h"][mask] / half)
    share = w / w.sum()
    low = params["low_frac"]
    if version == "v1.3.1":
        tilt = params["tilt"] * math.log(ev.get("ls") or ls_en(ls, ev["freeze_ms"]))
        wl_d = v11.lev_weights(min(0.95, max(0.05, low - tilt)))
        ws_d = v11.lev_weights(min(0.95, max(0.05, low + tilt)))
    else:
        wl_d = ws_d = v11.lev_weights(low)
    wl = np.array([wl_d[lev] for lev in LEVS])
    ws = np.array([ws_d[lev] for lev in LEVS])
    viva_l, viva_s, barr_l, barr_s = [x[mask] for x in pre["mat"]]
    dead = params.get("dead", 1.0)
    realiz = params.get("realization", 1.0)
    if ev["tipo"] == "cal":
        pl = _lado(share, wl, viva_l, barr_l, dead)
        ps = _lado(share, ws, viva_s, barr_s, dead)
        return realiz * ev["oi"] * 0.5 * (pl if ev["lado"] == "longs"
                                          else ps)
    if ev["lado"] == "shorts":
        ps = _lado(share, ws, viva_s, barr_s, dead)
        return realiz * ev["oi_total"] * 0.5 * ps * ev["frac_okx"]
    pl = _lado(share, wl, viva_l, barr_l, dead)
    return realiz * ev["oi_total"] * 0.5 * pl * ev["frac_okx"]


# --- estructuras: parámetros vigentes, libres, cotas, escalas reg -----
ESTRUCTURAS = {
    "v1": {"vigentes": {"alpha": 0.0},
           "cotas": {"alpha": (-1.5, 1.5)}, "escalas": {"alpha": 0.5}},
    "v1.1": {"vigentes": {"low_frac": 0.597476806640625},
             "cotas": {"low_frac": (0.30, 0.85)},
             "escalas": {"low_frac": 0.1}},
    "v1.2": {"vigentes": {"low_frac": 0.7067489624023438},
             "cotas": {"low_frac": (0.30, 0.85)},
             "escalas": {"low_frac": 0.1}},
    "v1.3": {"vigentes": {"low_frac": 0.7141574073074339,
                          "half_life_h": 208.33518545249413,
                          "window_days": 7.984028230084201},
             "cotas": {"low_frac": (0.30, 0.85),
                       "half_life_h": (24.0, 336.0),
                       "window_days": (3.0, 10.0)},
             "escalas": {"low_frac": 0.1, "half_life_h": None,
                         "window_days": 3.0}},
    "v1.3.1": {"vigentes": {"low_frac": 0.7168543873274303,
                            "half_life_h": 202.03850566627128,
                            "window_days": 7.958334566765611,
                            "tilt": 0.009582873113763223},
               "cotas": {"low_frac": (0.30, 0.85),
                         "half_life_h": (24.0, 336.0),
                         "window_days": (3.0, 10.0),
                         "tilt": (0.0, 0.15)},
               "escalas": {"low_frac": 0.1, "half_life_h": None,
                           "window_days": 3.0, "tilt": 0.05}},
    "v1.4": {"vigentes": {"low_frac": 0.6991994635995994,
                          "half_life_h": 202.23605982176852,
                          "window_days": 7.984028125705764,
                          "realization": 0.9524080323766715,
                          "dead": 0.8612766485349672},
             "cotas": {"low_frac": (0.30, 0.85),
                       "half_life_h": (24.0, 336.0),
                       "window_days": (3.0, 10.0),
                       "realization": (0.5, 1.0),
                       "dead": (0.0, 1.0)},
             "escalas": {"low_frac": 0.1, "half_life_h": None,
                         "window_days": 3.0, "realization": 0.1,
                         "dead": 0.5}},
}


def geo(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


class Evaluador:
    def __init__(self, velas, rubik, ls, cal, bandas):
        self.ls = ls
        self.cal, self.bandas = cal, bandas
        self.pre = {ev["nombre"]: precomputar(ev, velas[ev["nombre"]],
                                              rubik)
                    for ev in cal + bandas}
        self.unidades = ([ev["nombre"] for ev in cal]
                         + ["cluster 14-16 dic", EV21["nombre"],
                            EV22["nombre"], EV24["nombre"],
                            EV30["nombre"], EV31["nombre"],
                            EV01["nombre"]])
        self.pesos = [1.0] * 7 + [PESO_TARDIO, 1.0, 1.0, 1.0, 1.0, 1.0]

    def factores(self, version, params):
        f = [predecir(version, params, ev, self.pre[ev["nombre"]], self.ls) / ev["real"]
             for ev in self.cal]
        f_cl = [predecir(version, params, ev, self.pre[ev["nombre"]], self.ls) / ev["real"]
                for ev in self.bandas[:3]]
        f21 = (predecir(version, params, self.bandas[3],
                        self.pre[EV21["nombre"]], self.ls)
               / self.bandas[3]["real"])
        f22 = (predecir(version, params, self.bandas[4],
                        self.pre[EV22["nombre"]], self.ls)
               / self.bandas[4]["real"])
        f24 = (predecir(version, params, self.bandas[5],
                        self.pre[EV24["nombre"]], self.ls)
               / self.bandas[5]["real"])
        f30 = (predecir(version, params, self.bandas[6],
                        self.pre[EV30["nombre"]], self.ls)
               / self.bandas[6]["real"])
        f31 = (predecir(version, params, self.bandas[7],
                        self.pre[EV31["nombre"]], self.ls)
               / self.bandas[7]["real"])
        f01 = (predecir(version, params, self.bandas[8],
                        self.pre[EV01["nombre"]], self.ls)
               / self.bandas[8]["real"])
        return f + [geo(f_cl), f21, f22, f24, f30, f31, f01], f_cl

    def objetivo(self, version, params, idx=None):
        f, _ = self.factores(version, params)
        idx = list(range(len(f))) if idx is None else idx
        num = sum(self.pesos[i] * math.log(f[i]) ** 2 for i in idx)
        den = sum(self.pesos[i] for i in idx)
        est = ESTRUCTURAS[version]
        reg = 0.0
        for k, v in params.items():
            esc = est["escalas"][k]
            if esc is None:  # half_life: distancia logarítmica
                reg += math.log(v / est["vigentes"][k]) ** 2
            else:
                reg += ((v - est["vigentes"][k]) / esc) ** 2
        return num / den + LAMBDA_REG * reg


def ajustar(ev_, version, idx=None):
    """Nelder-Mead determinista en coordenadas normalizadas [0,1],
    desde los parámetros vigentes. Sin dependencias externas."""
    est = ESTRUCTURAS[version]
    claves = list(est["vigentes"])
    lo = {k: est["cotas"][k][0] for k in claves}
    ancho = {k: est["cotas"][k][1] - est["cotas"][k][0] for k in claves}

    def params_de(x):
        return {k: lo[k] + min(1.0, max(0.0, x[i])) * ancho[k]
                for i, k in enumerate(claves)}

    def f(x):
        pen = sum(min(0.0, xi) ** 2 + max(0.0, xi - 1) ** 2
                  for xi in x) * 10
        return ev_.objetivo(version, params_de(x), idx) + pen

    x0 = [(est["vigentes"][k] - lo[k]) / ancho[k] for k in claves]
    n = len(claves)
    simplex = [list(x0)]
    for i in range(n):
        x = list(x0)
        x[i] += 0.15 if x[i] < 0.85 else -0.15
        simplex.append(x)
    vals = [f(x) for x in simplex]
    for _ in range(400):
        orden = sorted(range(n + 1), key=lambda i: vals[i])
        simplex = [simplex[i] for i in orden]
        vals = [vals[i] for i in orden]
        if max(abs(vals[i] - vals[0]) for i in range(1, n + 1)) < 1e-9:
            break
        centro = [sum(simplex[i][j] for i in range(n)) / n
                  for j in range(n)]
        peor = simplex[-1]
        xr = [centro[j] + (centro[j] - peor[j]) for j in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [centro[j] + 2 * (centro[j] - peor[j]) for j in range(n)]
            fe = f(xe)
            simplex[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            simplex[-1], vals[-1] = xr, fr
        else:
            xc = [centro[j] + 0.5 * (peor[j] - centro[j])
                  for j in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                simplex[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    simplex[i] = [simplex[0][j]
                                  + 0.5 * (simplex[i][j] - simplex[0][j])
                                  for j in range(n)]
                    vals[i] = f(simplex[i])
    mejor = min(range(n + 1), key=lambda i: vals[i])
    return params_de(simplex[mejor])


def fmt_params(p):
    partes = []
    for k, v in p.items():
        partes.append(f"{k}={v:.3f}" if abs(v) < 10 else f"{k}={v:.0f}")
    return ", ".join(partes)


def main():
    velas, rubik = cargar_datos()
    cal, bandas = cargar_eventos()
    ls = cargar_ls()
    ev_ = Evaluador(velas, rubik, ls, cal, bandas)
    resultados = {}
    print(f"Post-ajuste {FECHA}: 13 unidades (cluster=1, "
          f"20->21 dic peso {PESO_TARDIO}), lambda_reg={LAMBDA_REG}")
    for version, est in ESTRUCTURAS.items():
        antes = dict(est["vigentes"])
        f_antes, cl_antes = ev_.factores(version, antes)
        despues = ajustar(ev_, version)
        f_desp, cl_desp = ev_.factores(version, despues)
        empeora = [ev_.unidades[i] for i in range(len(ev_.unidades))
                   if abs(math.log(f_desp[i]))
                   > 1.25 * abs(math.log(f_antes[i]))]
        loo = []
        for i, nombre in enumerate(ev_.unidades):
            resto = [j for j in range(len(ev_.unidades)) if j != i]
            p_i = ajustar(ev_, version, resto)
            f_i, _ = ev_.factores(version, p_i)
            loo.append({"fuera": nombre, "params": p_i,
                        "factor_fuera": f_i[i],
                        "factor_vigentes": f_antes[i]})
        resultados[version] = {
            "params_antes": antes, "params_despues": despues,
            "factores_antes": f_antes, "factores_despues": f_desp,
            "cluster_detalle_antes": cl_antes,
            "cluster_detalle_despues": cl_desp,
            "geo_antes": geo(f_antes), "geo_despues": geo(f_desp),
            "empeora_25": empeora, "loo": loo,
            "loo_geo": geo([x["factor_fuera"] for x in loo]),
        }
        r = resultados[version]
        print(f"\n{version}: geo {r['geo_antes']:.2f}x -> "
              f"{r['geo_despues']:.2f}x | LOO geo {r['loo_geo']:.2f}x | "
              f"empeora>25%: {empeora if empeora else 'ninguna'}")
        print(f"  antes:   {fmt_params(antes)}")
        print(f"  después: {fmt_params(despues)}")
        print("  factores antes:  "
              + " ".join(f"{x:.2f}" for x in f_antes))
        print("  factores después:"
              + " ".join(f"{x:.2f}" for x in f_desp))
        print("  LOO fuera:       "
              + " ".join(f"{x['factor_fuera']:.2f}" for x in loo))

    salida = {"fecha": FECHA, "unidades": ev_.unidades,
              "pesos": ev_.pesos, "lambda_reg": LAMBDA_REG,
              "nota": "Etapa 2 post-ajuste 1 ene 2027; ajuste global in-sample + "
                      "LOO honesto. Evento 20->21 dic tardío peso "
                      f"{PESO_TARDIO}.",
              "versiones": resultados}
    with open(os.path.join(ROOT, "datos",
                           f"post_ajuste_{FECHA}.json"), "w") as f:
        json.dump(salida, f, indent=2)

    # NO se sobrescribe datos/parametros_vigentes.json: el objetivo
    # de esta recalibraración queda en el JSON de salida y su
    # aplicación al congelamiento (regla amortiguada u otra) la
    # decide Martin. El congelamiento sigue con el estado aplicado
    # el 2026-12-22 (docs/integracion-parametros-2026-12-22.md).
    escribir_doc(ev_, resultados)
    print(f"\nGuardado: datos/post_ajuste_{FECHA}.json, "
          f"docs/post-ajuste-{FECHA}.md "
          "(parametros_vigentes.json sin tocar)")


def escribir_doc(ev_, resultados):
    L = []
    L.append("# Post-ajuste 1 ene 2027 — etapa 2 del ciclo\n")
    L.append("Esquema adoptado por Martin el 2026-12-22: **versión = "
             "estructura**; recalibrar no crea versión nueva. Etapa 1: "
             "calificación real de la predicción congelada contra "
             "liquidaciones reales. Etapa 2 (este documento): cada "
             "estructura se optimiza/recalibra con **toda la historia** "
             "y se reporta su ajuste global actualizado. Esta corrida "
             "es la del 1 ene 2027, después de calificar el barrido "
             "bajista 31 dic → 1 ene (primera con la vara principal "
             "nueva del feed directo de OKX en etapa 1); **no** "
             "sobrescribe "
             "`datos/parametros_vigentes.json`: aplicar el objetivo "
             "nuevo al congelamiento lo decide Martin.\n")
    L.append("Historia: 6 eventos de calibración (3, 4, 6, 7, 9, 10 "
             "dic) + cluster 14–16 dic como **una** unidad + evento "
             "20→21 dic con **peso 0.5** (dato real 3h28 tarde, sin "
             "desglose OKX, cambio de estado durante la ventana; ver "
             "`docs/calificacion-evento-2026-12-21-preliminar.md`) + "
             "squeeze 21→22 dic con **peso 1.0** (CoinGlass 20:06 CST, "
             "shorts BTC 24h $256.148M, escala histórica 11.6% = "
             "$29.713M) + barrido alcista 23→24 dic con **peso 1.0** "
             "(CoinGlass 20:08-20:09 CST, shorts BTC 24h $135.580M, "
             "escala histórica 11.6% = $15.727M) + barrido alcista "
             "29→30 dic con **peso 1.0** (CoinGlass ~20:07-20:08 CST, "
             "shorts BTC 24h $351.30M, escala histórica 11.6% = "
             "$40.751M; la escala principal de etapa 1, OKX real "
             "$8.26M según CoinGlass, va en la calificación) + "
             "barrido bajista 30→31 dic con **peso 1.0** (CoinGlass "
             "~20:05-20:06 CST, longs BTC 24h $91.950M, escala "
             "histórica 11.6% = $10.666M; escala principal de etapa 1, "
             "OKX real $6.759M según CoinGlass, va en la calificación; "
             "independiente del squeeze 29→30 por ser el lado "
             "contrario, longs liquidados) + barrido bajista "
             "31 dic → 1 ene 2027 con **peso 1.0** (CoinGlass "
             "~20:08-20:09 hora CDMX, longs BTC 24h $227.314M, "
             "escala histórica 11.6% = $26.368M; la escala "
             "principal de etapa 1, feed directo OKX longs "
             "$33.990M piso, va en la calificación y como serie "
             "aparte abajo, sin mezclarse en esta media; segunda "
             "ventana bajista seguida pero con estabilización y "
             "OI reconstruido entre ambas, independiente con "
             "salvedad). "
             "Total 13 unidades. Los parámetros de partida (antes) "
             "son los vigentes aplicados desde el 22 dic "
             "(`datos/parametros_vigentes.json`, estado amortiguado). Objetivo: media ponderada de "
             "(ln predicho/real)², regularizada hacia los parámetros "
             "vigentes (λ=0.02). Solo se mueven los parámetros de cada "
             "estructura; no se reoptimizan los pesos por tier (con 13 "
             "unidades eso memorizaría la muestra). En v1 se permite "
             "un solo grado de libertad: inclinación alpha de los "
             "pesos 5x–100x. El **factor** es predicho/real: 1.00x "
             "perfecto. La **media geométrica** es el error típico "
             "multiplicativo. Modelo estimado, no órdenes reales.\n")
    L.append("## Tabla comparativa (ajuste global in-sample)\n")
    L.append("| Versión | Geo antes | Geo después | LOO geo | "
             "Empeora >25% |")
    L.append("|---|---|---|---|---|")
    for v, r in resultados.items():
        L.append(f"| {v} | {r['geo_antes']:.2f}x | "
                 f"{r['geo_despues']:.2f}x | {r['loo_geo']:.2f}x | "
                 f"{', '.join(r['empeora_25']) or 'ninguna'} |")
    L.append("\nLOO = leave-one-event-out: recalibrar sin una unidad y "
             "predecirla, por turno. Es la medida honesta de poder "
             "predictivo, separada del ajuste global in-sample (que "
             "siempre sale optimista porque califica sobre los mismos "
             "eventos con los que se ajustó).\n")
    for v, r in resultados.items():
        L.append(f"## {v}\n")
        L.append(f"- Parámetros antes: {fmt_params(r['params_antes'])}")
        L.append(f"- Parámetros después: "
                 f"{fmt_params(r['params_despues'])}")
        L.append("\n| Unidad | Antes | Después | LOO (fuera) |")
        L.append("|---|---|---|---|")
        for i, nombre in enumerate(ev_.unidades):
            L.append(f"| {nombre} | {r['factores_antes'][i]:.2f}x | "
                     f"{r['factores_despues'][i]:.2f}x | "
                     f"{r['loo'][i]['factor_fuera']:.2f}x |")
        L.append("")
    L.append("## Limitaciones y pendientes\n")
    L.append("- El evento 20→21 dic entró con peso 0.5 y escala "
             "histórica 11.6% por falta de desglose OKX; no es "
             "evidencia de la misma calidad que un evento bien "
             "capturado al cierre.")
    L.append("- v1.1 y v1.2 son la misma estructura (difieren solo en "
             "el low_frac inicial); al recalibrar con la misma "
             "historia sus parámetros tienden a converger. Se "
             "reportan ambas por continuidad del congelamiento.")
    L.append("- Este objetivo **no se aplicó** al congelamiento: "
             "`datos/parametros_vigentes.json` sigue con el estado "
             "amortiguado aprobado el 22 dic "
             "(`docs/integracion-parametros-2026-12-22.md`). Aplicar "
             "esto, y con qué amortiguación, lo decide Martin.")
    L.append("- El squeeze 21→22 dic entró en escala histórica "
             "11.6% por comparabilidad con cluster y 20→21 dic; en "
             "escala principal OKX real su factor es 2.62x mayor "
             "para todas las versiones (el orden no cambia).")
    L.append("- El barrido 23→24 dic entró igual, en escala "
             "histórica 11.6%; en escala principal OKX real "
             "($4.288M, 3.2% de los shorts BTC) su factor de etapa 1 "
             "es 3.67x mayor para todas las versiones.")
    L.append("- El barrido 29→30 dic entró igual, en escala "
             "histórica 11.6%; en escala principal OKX real según "
             "CoinGlass ($8.26M, 2.4% de los shorts BTC) su factor "
             "de etapa 1 es 4.93x mayor para todas las versiones. "
             "Ojo: el feed directo de liquidaciones de OKX sumó "
             "$39.86M de shorts BTC en la ventana, muy cerca del "
             "equivalente histórico $40.75M y 4.8x lo que CoinGlass "
             "atribuye a OKX; la discrepancia entre fuentes queda "
             "registrada en la calificación y no se resolvió aquí.")
    L.append("- El barrido 30→31 dic entró igual, en escala "
             "histórica 11.6%; en escala principal OKX real según "
             "CoinGlass ($6.759M, 7.35% de los longs BTC) su factor "
             "de etapa 1 es 1.58x mayor para todas las versiones. "
             "Ojo: el feed directo de liquidaciones de OKX sumó "
             "$23.64M de longs BTC en la ventana, 3.5x lo que "
             "CoinGlass atribuye a OKX y 2.2x el equivalente "
             "histórico $10.666M; la discrepancia entre fuentes "
             "queda registrada en la calificación y no se resolvió "
             "aquí.")
    L.append("- El barrido 31 dic → 1 ene 2027 entró en escala "
             "histórica 11.6% ($26.368M) para que el ajuste global "
             "siga comparable con toda la historia; su etapa 1 ya "
             "se calificó con la vara principal nueva aprobada por "
             "Martin el 1 ene 2027 (feed directo OKX, longs "
             "$33.990M, piso). Serie aparte en vara principal "
             "nueva (factores predicho/real de la foto congelada, "
             "techo del error porque el real es piso): v1 12.20x, "
             "v1.1 4.39x, v1.2 3.06x, v1.3 2.80x, v1.3.1 2.85x, "
             "v1.4 2.78x. Es el primer evento en la vara nueva: "
             "todavía no hay ajuste global en esa escala y no se "
             "mezcla con la histórica en una misma media "
             "geométrica. CoinGlass atribuyó a OKX longs $8.725M "
             "(3.84% de los longs BTC), 3.9x abajo del feed "
             "directo, tercer evento seguido con la discrepancia. "
             "Las decisiones pendientes de Martin (aplicar el "
             "post-ajuste amortiguado, centro de masa, piloto de "
             "libro de órdenes, colector de flujo agresivo) no "
             "están aprobadas y no se aplicaron.")
    L.append("- En v1 la inclinación alpha pegó contra su cota "
             "(-1.5): ni inclinando todos los pesos hacia "
             "apalancamiento bajo su estructura (entradas 24h, sin "
             "tiers 1x-3x, sin filtro de vivas) baja de ~6x. Es el "
             "techo de esa estructura, no un problema de parámetros.")
    L.append("- Varias versiones empeoran >25% en algún evento "
             "temprano (3/4/6 dic) al recalibrar: el ajuste global "
             "baja el nivel para acomodar cluster y 20-21 dic, donde "
             "todas sobrepredecían, y eso aleja de 1 los eventos "
             "donde ya estaban cerca. Es el compromiso variacional "
             "visible: mejora el conjunto, no cada evento.")
    L.append("- En esta corrida se refrescó la serie Rubik (OI "
             "horario OKX) del caché de reconstrucción, que estaba "
             "detenida el 22 dic: sin refrescar, el factor antes del "
             "30→31 dic salía ~40% abajo de la foto congelada en "
             "v1.1–v1.4 (la foto usó Rubik vivo); con el refresco "
             "queda a ~5% de la etapa 1 (v1.3: 1.75x reconstruido "
             "vs 1.66x foto, escala histórica). Esto mueve apenas "
             "los factores reconstruidos de eventos recientes "
             "(p. ej. 29→30 dic v1.3: 2.08x → 1.98x, igual a su "
             "etapa 1); no reescribe ninguna calificación pasada.")
    L.append("- Nada se subió a GitHub en esta corrida; el default "
             "del gráfico sigue siendo v1.2.")
    with open(os.path.join(ROOT, "docs", f"post-ajuste-{FECHA}.md"),
              "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
