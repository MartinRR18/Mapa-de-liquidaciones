#!/usr/bin/env python3
"""
Calibración de LEV_WEIGHTS del mapa de liquidez BTC (v1).
Fecha de la calibración: 5 dic 2026.
Puntos: caídas del 3 y 4 dic 2026 (ventanas UTC, día calendario).

Método (resumen; el detalle completo está en calibracion-lev-weights.md):
1. Reconstruye el estado del modelo antes de cada caída con datos públicos
   de OKX sin clave: velas 1H (history-candles) y OI (rubik
   open-interest-volume, convertido a OI del swap BTC-USDT con el ratio
   medido en 6 anclas donde sí hay OI del swap).
2. Blanco ideal (liquidaciones ejecutadas reales solo de OKX, endpoint
   /public/liquidation-orders): NO disponible — el endpoint solo retiene
   ~24 h (verificado 5 dic 21:30 UTC: after=Dec 5 00:00 UTC devuelve
   datos, after=Dec 4 19:20 UTC devuelve vacío). Fallback: totales de
   mercado BTC × OKX_SHARE = 0.10 (estimado independiente del desglose
   por exchange del 4 dic: Binance 39%, Hyperliquid 26%, Bybit 14%,
   resto 21% donde OKX es el mayor; rango de sensibilidad 0.08–0.15).
3. Simula el nocional long barrido con la lógica exacta de build_map
   (entradas = velas 1H 24 h previas ponderadas por volumen, pesos
   LEV_WEIGHTS, MM 0.4%, LONG_SHORT 0.50): long barrido si su precio
   de liquidación cae en [mínimo del día, apertura del día); short
   barrido si cae en (apertura, máximo del día].
4. Ajusta LEV_WEIGHTS por búsqueda aleatoria regularizada: minimiza
   sum_d ln(pred_d/obs_d)^2 + lam * sum_i (w_i - w0_i)^2, con pesos en
   [0.01, 0.60] y suma 1.0. NO se toca MM ni LONG_SHORT. El factor de
   escala OKX_SHARE queda FUERA de los pesos, como constante aparte.

Uso: python3 calibracion.py  (solo librería estándar; guarda
calibracion_datos.json con los datos crudos usados).
"""
import json, math, random, time, urllib.request

HEADERS = {"User-Agent": "mapa-liquidez-calibracion"}
OKX = "https://www.okx.com"
MM = 0.004
LONG_SHORT = 0.50
LEVS = [5, 10, 20, 25, 50, 100]
W0 = {5: 0.08, 10: 0.18, 20: 0.27, 25: 0.17, 50: 0.18, 100: 0.12}

# --- objetivos observados (mercado, BTC) y factor de escala OKX --------
# 3 dic: BTC longs $1,450M (rolling 24h, GN Crypto/Coinglass).
# 4 dic: BTC longs ~$1,835M (punto medio de 84% x $2,080-2,290M BTC,
# rango $1,747-1,924M; CoinStats/news.bitcoin.com vía historial).
# OKX_SHARE = 0.10 estimado independiente (ver nota); sensibilidad .08/.15.
OKX_SHARE = 0.10
OBS_MARKET_BTC_LONGS = {"2026-12-03": 1450e6, "2026-12-04": 1835e6}

# --- anclas de OI del swap BTC-USDT-SWAP (oiUsd, /public/open-interest) --
# (ts UTC ms, OI USD, fuente)
OI_ANCHORS = [
    (1795786620000, 1981e6, "mapa 27 nov 2026 13:37 UTC (README)"),
    (1796409180000, 1861e6, "mapa 4 dic 2026 18:33 UTC (historial)"),
    (1796416200000, 1802e6, "mapa 4 dic 2026 20:30 UTC"),
    (1796427000000, 1495e6, "mapa 4 dic 2026 23:30 UTC"),
    (1796495580000, 1384e6, "mapa 5 dic 2026 18:33 UTC (historial)"),
    (1796505540000, 1375e6, "API directa 5 dic 2026 21:19 UTC"),
]

D2 = 1796169600000  # 2026-12-02 00:00 UTC
D3 = 1796256000000  # 2026-12-03 00:00 UTC
D4 = 1796342400000  # 2026-12-04 00:00 UTC
D5 = 1796428800000  # 2026-12-05 00:00 UTC


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())


def fetch_candles_day(start_ms, end_ms):
    """Velas 1H del día [start, end). OKX: after=end (más viejas que end),
    before=start (más nuevas que start); la lista viene de nueva a vieja."""
    url = (f"{OKX}/api/v5/market/history-candles?instId=BTC-USDT-SWAP"
           f"&bar=1H&after={end_ms}&before={start_ms - 1}&limit=100")
    d = get_json(url)
    rows = sorted(d["data"], key=lambda r: int(r[0]))
    return rows  # [ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm]


def entry_dist(rows):
    """Replica build_map: cierre=r[4], peso=vol=r[6]."""
    tot = sum(float(r[6]) for r in rows)
    return [(float(r[4]), float(r[6]) / tot) for r in rows]


def fetch_rubik_oi():
    """Serie horaria OI (rubik open-interest-volume, ccy=BTC, 1H).
    Devuelve {ts_ms: oi_usd}. OJO: es un agregado más amplio que el swap
    (ver nota); se usa solo vía el ratio medido en las anclas."""
    url = (f"{OKX}/api/v5/rubik/stat/contracts/open-interest-volume"
           f"?instType=SWAP&uly=BTC-USDT&period=1H&ccy=BTC&limit=100")
    d = get_json(url)
    out = {}
    for ts, oi, vol in d["data"]:
        out[int(ts)] = float(oi)
    return out


def swept_fractions(entries, s_open, s_low, s_high):
    """Fracción del OI long/short barrida por apalancamiento, con la
    lógica de build_map. Long barrido si liq_long en [low, open);
    short barrido si liq_short en (open, high]."""
    fl, fs = {}, {}
    for lev in LEVS:
        sl = ss = 0.0
        for entry, share in entries:
            liq_l = entry * (1 - 1 / lev + MM)
            if s_low <= liq_l < s_open:
                sl += share
            liq_s = entry * (1 + 1 / lev - MM)
            if s_open < liq_s <= s_high:
                ss += share
        fl[lev] = sl
        fs[lev] = ss
    return fl, fs


def predict(oi, fl, fs, w):
    """Nocional barrido (USD) con pesos w: longs y shorts."""
    pl = oi * LONG_SHORT * sum(w[lev] * fl[lev] for lev in LEVS)
    ps = oi * (1 - LONG_SHORT) * sum(w[lev] * fs[lev] for lev in LEVS)
    return pl, ps


def main():
    t0 = time.time()
    print("== 1. Datos OKX (sin clave) ==")
    c2 = fetch_candles_day(D2, D3)
    c3 = fetch_candles_day(D3, D4)
    c4 = fetch_candles_day(D4, D5)
    print(f"velas 2 dic: {len(c2)}, 3 dic: {len(c3)}, 4 dic: {len(c4)}")
    rubik = fetch_rubik_oi()
    print(f"serie rubik 1H: {len(rubik)} puntos, "
          f"{min(rubik)}..{max(rubik)}")

    # --- camino de precios por día (UTC) ---
    days = {}
    for label, rows in (("2026-12-03", c3), ("2026-12-04", c4)):
        o = float(rows[0][1])
        h = max(float(r[2]) for r in rows)
        l = min(float(r[3]) for r in rows)
        c = float(rows[-1][4])
        days[label] = {"open": o, "high": h, "low": l, "close": c}
        print(f"{label}: open ${o:,.0f} high ${h:,.0f} "
              f"low ${l:,.0f} close ${c:,.0f}")

    # --- ratio rubik / OI swap en las anclas ---
    ratios = []
    for ts, oi_swap, src in OI_ANCHORS:
        # rubik es horario: toma el punto <= ts más cercano
        cand = [t for t in rubik if t <= ts]
        if not cand:
            continue
        t = max(cand)
        ratios.append(rubik[t] / oi_swap)
        print(f"ancla {src}: rubik ${rubik[t]/1e6:,.0f}M / swap "
              f"${oi_swap/1e6:,.0f}M = {rubik[t]/oi_swap:.2f}")
    ratios.sort()
    ratio_med = ratios[len(ratios) // 2]
    print(f"ratio rubik/swap: mediana {ratio_med:.2f} "
          f"(rango {ratios[0]:.2f}–{ratios[-1]:.2f}, n={len(ratios)})")

    # --- OI del swap al inicio de cada caída ---
    oi_start = {}
    for label, ts in (("2026-12-03", D3), ("2026-12-04", D4)):
        oi_start[label] = rubik[ts] / ratio_med
        print(f"OI swap estimado {label} 00:00 UTC: "
              f"${oi_start[label]/1e6:,.0f}M "
              f"(rubik ${rubik[ts]/1e6:,.0f}M / {ratio_med:.2f})")

    # --- fracciones barridas por apalancamiento (pesos actuales) ---
    sim = {}
    for label, entries_rows, d in (("2026-12-03", c2, days["2026-12-03"]),
                                   ("2026-12-04", c3, days["2026-12-04"])):
        ent = entry_dist(entries_rows)
        fl, fs = swept_fractions(ent, d["open"], d["low"], d["high"])
        sim[label] = {"fl": fl, "fs": fs, "entries_n": len(ent),
                      "entry_min": min(p for p, _ in ent),
                      "entry_max": max(p for p, _ in ent)}
        print(f"{label}: entradas ${sim[label]['entry_min']:,.0f}–"
              f"${sim[label]['entry_max']:,.0f} (n={len(ent)})")
        print(f"  frac long barrida por lev: " +
              ", ".join(f"{lev}x:{fl[lev]:.2f}" for lev in LEVS))
        print(f"  frac short barrida por lev: " +
              ", ".join(f"{lev}x:{fs[lev]:.2f}" for lev in LEVS))

    obs = {d: OKX_SHARE * OBS_MARKET_BTC_LONGS[d] for d in OBS_MARKET_BTC_LONGS}
    print(f"\n== 2. Objetivo (OKX_SHARE={OKX_SHARE}) ==")
    for d in ("2026-12-03", "2026-12-04"):
        print(f"{d}: observado OKX BTC longs ${obs[d]/1e6:,.0f}M "
              f"(mercado ${OBS_MARKET_BTC_LONGS[d]/1e6:,.0f}M x {OKX_SHARE})")

    def objective(w, lam):
        err = 0.0
        for d in ("2026-12-03", "2026-12-04"):
            pl, _ = predict(oi_start[d], sim[d]["fl"], sim[d]["fs"], w)
            err += math.log(pl / obs[d]) ** 2
        pen = lam * sum((w[lev] - W0[lev]) ** 2 for lev in LEVS)
        return err + pen, err

    print("\n== 3. Pesos actuales (sin calibrar) ==")
    for d in ("2026-12-03", "2026-12-04"):
        pl, ps = predict(oi_start[d], sim[d]["fl"], sim[d]["fs"], W0)
        print(f"{d}: predicho longs ${pl/1e6:,.0f}M vs observado "
              f"${obs[d]/1e6:,.0f}M (ratio {pl/obs[d]:.2f}x); "
              f"predicho shorts ${ps/1e6:,.1f}M; "
              f"proporción longs predicha {pl/max(pl+ps,1)*100:.0f}% "
              f"(observada mercado: "
              f"{'78%' if d=='2026-12-03' else '84%'})")

    print("\n== 4. Búsqueda regularizada (SLSQP, multi-arranque) ==")
    from scipy.optimize import minimize
    import numpy as np

    def unpack(wv):
        return {lev: float(wv[i]) for i, lev in enumerate(LEVS)}

    def obj_np(wv, lam):
        w = unpack(wv)
        err = 0.0
        for d in ("2026-12-03", "2026-12-04"):
            pl, _ = predict(oi_start[d], sim[d]["fl"], sim[d]["fs"], w)
            err += math.log(pl / obs[d]) ** 2
        pen = lam * sum((wv[i] - W0[lev]) ** 2
                        for i, lev in enumerate(LEVS))
        return err + pen

    w0v = np.array([W0[lev] for lev in LEVS])
    bounds = [(0.01, 0.60)] * 6
    cons = {"type": "eq", "fun": lambda wv: float(np.sum(wv) - 1.0)}
    starts = [w0v]
    rng = random.Random(7)
    for _ in range(12):
        s = np.array([rng.gammavariate(W0[lev] * 60.0, 1.0)
                      for lev in LEVS])
        starts.append(s / s.sum())
    results = {}
    for lam in (0.5, 2.0, 5.0, 10.0, 15.0, 20.0, 50.0):
        best = None
        for s in starts:
            r = minimize(obj_np, s, args=(lam,), method="SLSQP",
                         bounds=bounds, constraints=cons,
                         options={"maxiter": 500, "ftol": 1e-12})
            if not r.success:
                continue
            if best is None or r.fun < best.fun:
                best = r
        w = unpack(best.x)
        _, err = objective(w, lam)
        results[lam] = (float(best.fun), float(err), w)
        move = sum(abs(w[lev] - W0[lev]) for lev in LEVS)
        print(f"lam={lam}: objetivo {best.fun:.3f} (error log {err:.3f}; "
              f"movimiento total |dw|={move:.3f}); "
              + ", ".join(f"{lev}x:{w[lev]:.3f}" for lev in LEVS))

    # elección: lam=20 (ver calibracion-lev-weights.md): el menor
    # movimiento que casa el ratio 4dic/3dic con lo observado (1.23 vs
    # 1.27) sin perseguir el gap de nivel, que es estructural.
    lam_choice = 20.0
    _, _, w_new = results[lam_choice]
    print(f"\n== 5. Pesos elegidos (lam={lam_choice}) ==")
    print("LEV_WEIGHTS = {" +
          ", ".join(f"{lev}: {w_new[lev]:.3f}" for lev in LEVS) + "}")
    for d in ("2026-12-03", "2026-12-04"):
        pl, ps = predict(oi_start[d], sim[d]["fl"], sim[d]["fs"], w_new)
        print(f"{d}: predicho longs ${pl/1e6:,.0f}M vs observado "
              f"${obs[d]/1e6:,.0f}M (ratio {pl/obs[d]:.2f}x); "
              f"predicho shorts ${ps/1e6:,.1f}M")
    pl3, _ = predict(oi_start["2026-12-03"], sim["2026-12-03"]["fl"],
                     sim["2026-12-03"]["fs"], w_new)
    pl4, _ = predict(oi_start["2026-12-04"], sim["2026-12-04"]["fl"],
                     sim["2026-12-04"]["fs"], w_new)
    pl3o, _ = predict(oi_start["2026-12-03"], sim["2026-12-03"]["fl"],
                      sim["2026-12-03"]["fs"], W0)
    pl4o, _ = predict(oi_start["2026-12-04"], sim["2026-12-04"]["fl"],
                      sim["2026-12-04"]["fs"], W0)
    print(f"ratio 4dic/3dic predicho: {pl4/pl3:.2f} "
          f"(observado {obs['2026-12-04']/obs['2026-12-03']:.2f}; "
          f"con pesos viejos {pl4o/pl3o:.2f})")

    print("\n== 6. Sensibilidad a OKX_SHARE (pesos nuevos) ==")
    for share in (0.08, 0.10, 0.15):
        line = []
        for d in ("2026-12-03", "2026-12-04"):
            pl, _ = predict(oi_start[d], sim[d]["fl"], sim[d]["fs"], w_new)
            line.append(f"{d}: {pl/(share*OBS_MARKET_BTC_LONGS[d]):.2f}x")
        print(f"share={share}: " + "; ".join(line))

    out = {
        "days": days,
        "oi_start_usd": oi_start,
        "ratio_rubik_swap_median": ratio_med,
        "ratios": ratios,
        "swept_frac_long": {d: sim[d]["fl"] for d in sim},
        "swept_frac_short": {d: sim[d]["fs"] for d in sim},
        "obs_okx_btc_longs_usd": obs,
        "w0": W0,
        "w_new": w_new,
        "lambda_choice": lam_choice,
        "grid": {str(l): {"obj": r[0], "log_err": r[1], "w": r[2]}
                 for l, r in results.items()},
        "okx_share": OKX_SHARE,
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    with open("calibracion_datos.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nGuardado: calibracion_datos.json ({time.time()-t0:.1f}s)")
    return out


if __name__ == "__main__":
    main()
