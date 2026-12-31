#!/usr/bin/env python3
"""
Gráfico mapa de calor de liquidaciones BTC estilo Coinglass.
Martin, 5 dic 2026. Uso:
  python3 grafico.py [--horas 24] [--version 11] [--dias 7]
                     [--banda 500] [--salida mapa_calor.html] [--no-abrir]
  En Windows: py grafico.py

Genera un HTML autocontenido (canvas, sin librerías externas, sin
pip install) y lo abre en el navegador por defecto: precio en el eje
Y, tiempo en el eje X, brillo = intensidad estimada de liquidaciones
(morado -> amarillo), línea de precio encima, y a la derecha las
barras del mapa actual por nivel (longs abajo, shorts arriba).

Cómo se reconstruye el eje de tiempo
------------------------------------
Para cada hora de las últimas N horas se reconstruye el mapa tal como
habría sido a esa hora, con velas 1H históricas de OKX y la serie
horaria Rubik de OI, usando la lógica de la versión elegida:
- --version 131: lógica v1.3.1 (v1.3 + asimetría por ratio long/short
  de cuentas OKX, tilt 0.036; cada columna usa el ratio de su hora)
- --version 13: lógica v1.3 (parámetros Optuna: 68.1% en 1x-3x,
  vida media 133h, ventana 7.7 días)
- --version 12 (default): lógica v1.2 (v1.1 recalibrada, 65% en 1x-3x)
- --version 11: lógica v1.1 (ventana 7 días, precio típico,
  volumen x f(ΔOI) x decaimiento, filtro de vivas, tiers 1x-100x).
  Es el default porque en el backtest 3-4 dic 2026 la v1.1 fue mucho
  más precisa en el nivel ($M por banda: error 2.07x/1.48x vs
  3.93x/3.78x de la v1), que es lo que el gráfico muestra; la v1 fue
  mejor en el ratio entre días y en la proporción de longs
  (ver comparacion-v1-v11.md).
- --version 1: lógica v1 (entradas 24h por cierre ponderado por
  volumen, pesos calibrados 5x-100x, sin filtro de vivas).

La columna más reciente se calcula igual que la corrida en vivo de
esa versión (precio actual y OI total de las fuentes que respondan:
en la PC de Martin las 4; en la VM de Charry solo OKX), así que
cuadra con mapa_liquidez.py / mapa_liquidez_v11.py. Las columnas
históricas escalan el OI total actual según la serie Rubik de OKX
(supuesto: la participación de cada exchange en el OI total se
mantiene constante en la ventana; en la VM, donde solo responde OKX,
la escala es 1 y no hay supuesto).

Honestidad (también va en la leyenda del gráfico): es un modelo
estimado, no órdenes reales; el brillo es relativo dentro del gráfico
(raíz cuadrada de la intensidad, normalizado al máximo), no
comparable entre gráficos ni entre versiones.

Función importable: mostrar_mapa_liquidez(...) devuelve un dict con
la ruta del HTML y el resumen de la columna actual.
Solo librería estándar.
"""
import argparse, json, math, os, sys, time, webbrowser

import mapa_liquidez_v11 as v11
import parametros as _parametros

HOUR = 3600000
DAY = 24 * HOUR

# version -> (fracción 1x-3x, vida media h, ventana días). Valores
# vigentes desde datos/parametros_vigentes.json (2026-12-22, ciclo
# etapa1->etapa2); constantes solo como respaldo si falta el archivo.
PARAMS = {
    "11": (0.597476806640625, 72.0, 7.0),
    "12": (0.7067489624023438, 72.0, 7.0),
    "13": (0.7141574073074339, 208.33518545249413, 7.984028230084201),
    "131": (0.7168543873274303, 202.03850566627128, 7.958334566765611),
}
LS_TILT = 0.009582873113763223
for _ver, _clave in (("11","v1.1"),("12","v1.2"),("13","v1.3"),("131","v1.3.1")):
    _p, _fecha = _parametros.cargar(_clave)
    if _p:
        _lf, _hl, _wd = PARAMS[_ver]
        PARAMS[_ver] = (float(_p.get("low_frac", _lf)),
                        float(_p.get("half_life_h", _hl)),
                        float(_p.get("window_days", _wd)))
        if _ver == "131" and _p.get("tilt") is not None:
            LS_TILT = float(_p["tilt"])


def _ls_series():
    """Serie horaria del ratio long/short de cuentas OKX {ts_ms: ratio}.
    {} si falla (la v1.3.1 cae a ratio 1.0 = sin inclinación)."""
    try:
        d = v11.get_json("https://www.okx.com/api/v5/rubik/stat/contracts/"
                         "long-short-account-ratio?ccy=BTC&period=1H")
        return {int(r[0]): float(r[1]) for r in d["data"]}
    except Exception as e:
        print(f"[aviso] ratio LS no disponible, v1.3.1 sin inclinación: {e}",
              file=sys.stderr)
        return {}


def _v131_bands(price, oi_usd, entries, window, band, ratio):
    """Bandas v1.3.1: fracción 1x-3x inclinada por lado según el ratio
    LS (lado saturado en cuentas = más apalancado), igual que
    mapa_liquidez_v131.py."""
    low_frac = PARAMS["131"][0]
    tilt = LS_TILT * math.log(ratio) if ratio and ratio > 0 else 0.0
    lf_l = min(0.95, max(0.05, low_frac - tilt))
    lf_s = min(0.95, max(0.05, low_frac + tilt))
    wl, ws = v11.lev_weights(lf_l), v11.lev_weights(lf_s)
    idx = {int(r[0]): i for i, r in enumerate(window)}
    suf_min, suf_max = v11._suffix_extremes(window)
    masas, tot_l, tot_s = [], 0.0, 0.0
    for ts, tp, share in entries:
        i = idx.get(ts)
        lm, sm = {}, {}
        for lev in wl:
            liq = tp * (1 - 1 / lev + v11.MM)
            viva = not (i is not None and suf_min[i] is not None
                        and suf_min[i] <= liq)
            lm[lev] = share * wl[lev] if viva else 0.0
            tot_l += lm[lev]
        for lev in ws:
            liq = tp * (1 + 1 / lev - v11.MM)
            viva = not (i is not None and suf_max[i] is not None
                        and suf_max[i] >= liq)
            sm[lev] = share * ws[lev] if viva else 0.0
            tot_s += sm[lev]
        masas.append((lm, sm))
    lo, hi = price * 0.90, price * 1.10
    bands = {}
    for (ts, tp, share), (lm, sm) in zip(entries, masas):
        for lev, m in lm.items():
            liq = tp * (1 - 1 / lev + v11.MM)
            if m > 0 and tot_l > 0 and lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["long_usd"] += oi_usd * 0.5 * m / tot_l
        for lev, m in sm.items():
            liq = tp * (1 + 1 / lev - v11.MM)
            if m > 0 and tot_s > 0 and lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["short_usd"] += oi_usd * 0.5 * m / tot_s
    return bands


def _v1_bands(price, oi_usd, entries, band):
    """Mapa con lógica v1: entradas = [(precio_cierre, share)] con
    share ponderado por volumen, pesos calibrados 5x-100x, sin filtro
    de vivas. (La columna actual usa las entradas tal como las trae
    mapa_liquidez.py: /market/candles limit=24, incluida la hora en
    curso; las históricas usan horas completas.)"""
    lo, hi = price * 0.90, price * 1.10
    bands = {}
    for entry, share in entries:
        for lev, w in v11.LEV_WEIGHTS_CAL.items():
            liq = entry * (1 - 1 / lev + v11.MM)
            if lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["long_usd"] += oi_usd * v11.LONG_SHORT * share * w
            liq = entry * (1 + 1 / lev - v11.MM)
            if lo <= liq <= hi:
                b = math.floor(liq / band) * band
                bands.setdefault(b, {"long_usd": 0.0, "short_usd": 0.0})
                bands[b]["short_usd"] += oi_usd * (1 - v11.LONG_SHORT) * share * w
    return bands


def _v1_live_entries():
    """Entradas v1 en vivo, idénticas a fetch_entry_distribution() de
    mapa_liquidez.py. Devuelve [(cierre, share)] o None si falla."""
    try:
        d = v11.get_json(f"{v11.OKX}/api/v5/market/candles"
                         f"?instId=BTC-USDT-SWAP&bar=1H&limit=24")
        rows = [(float(r[4]), float(r[6])) for r in d["data"]]
        tot = sum(v for _, v in rows)
        if tot > 0:
            return [(p, v / tot) for p, v in rows]
    except Exception as e:
        print(f"[aviso] velas v1 en vivo fallaron, uso horas completas: {e}",
              file=sys.stderr)
    return None


def _column_bands(t_ms, price, oi_usd, candles_all, rubik,
                  version, dias, band, ls_series=None):
    """Bandas del mapa reconstruido a la hora t_ms."""
    if version in PARAMS:
        low_frac, half_life, _ = PARAMS[version]
        start = t_ms - int(dias * 24) * HOUR
        window = [r for r in candles_all if start <= int(r[0]) < t_ms]
        entries = v11.build_entries(window, rubik, t_ms,
                                    half_life_h=half_life)
        if not entries:
            return {}
        if version == "131":
            ratio = _rubik_le(ls_series, t_ms) if ls_series else None
            return _v131_bands(price, oi_usd, entries, window, band,
                               ratio or 1.0)
        return v11.build_map(price, oi_usd, entries, window,
                             v11.lev_weights(low_frac), band=band)
    else:
        window = [r for r in candles_all if t_ms - DAY <= int(r[0]) < t_ms]
        if not window:
            return {}
        tot = sum(float(r[6]) for r in window)
        if tot <= 0:
            return {}
        entries = [(float(r[4]), float(r[6]) / tot) for r in window]
        return _v1_bands(price, oi_usd, entries, band)


def _rubik_le(rubik, t_ms):
    """Valor Rubik en el último punto <= t_ms (None si no hay)."""
    cand = [t for t in rubik if t <= t_ms]
    return rubik[max(cand)] if cand else None


def mostrar_mapa_liquidez(horas=24, version="12", dias=None, banda=500,
                          salida="mapa_calor.html", abrir=True, json_salida=None):
    """Genera el mapa de calor y (salvo abrir=False) lo abre en el
    navegador. Devuelve dict con ruta, precio, fuentes OI, arriba/abajo
    de la columna actual y metadatos. dias=None usa la ventana propia
    de la versión (7d en v1.1/v1.2, 7.7d en v1.3/v1.3.1)."""
    version = str(version)
    if version not in ("1",) + tuple(PARAMS):
        raise ValueError("version debe ser '1', '11', '12', '13' o '131'")
    if dias is None:
        dias = PARAMS[version][2] if version in PARAMS else 7.0
    price_now, price_src = v11.fetch_price()
    oi_sources = v11.fetch_oi(price_now)
    if not oi_sources:
        raise SystemExit("Sin OI de ninguna fuente: no se puede construir el mapa.")
    total_oi_now = sum(oi_sources.values())

    end_ms = int(time.time() * 1000) // HOUR * HOUR
    window_h = int(dias * 24) if version in PARAMS else 24
    fetch_start = end_ms - (horas + window_h) * HOUR
    candles_all = v11.fetch_candles_range(fetch_start, end_ms)
    if not candles_all:
        raise SystemExit("Sin velas OKX: no se puede reconstruir el gráfico.")
    rubik = v11.fetch_rubik_oi()
    rubik_now = _rubik_le(rubik, end_ms) if rubik else None
    ls_series = _ls_series() if version == "131" else None
    close_by_ts = {int(r[0]): float(r[4]) for r in candles_all}

    columns = []
    for i in range(horas):
        t_ms = end_ms - (horas - 1 - i) * HOUR
        if i == horas - 1:
            # Columna actual: idéntica a la corrida en vivo.
            price_i, oi_i = price_now, total_oi_now
        else:
            price_i = close_by_ts.get(t_ms - HOUR)
            if price_i is None:
                continue
            r_t = _rubik_le(rubik, t_ms) if rubik else None
            oi_i = (total_oi_now * r_t / rubik_now
                    if (r_t and rubik_now) else total_oi_now)
        bands = _column_bands(t_ms, price_i, oi_i, candles_all, rubik,
                              version, dias, banda, ls_series)
        if i == horas - 1 and version == "1":
            # Columna actual v1: mismas entradas que mapa_liquidez.py
            # (incluye la hora en curso) para cuadrar con la corrida
            # en vivo; si el fetch falla queda la de horas completas.
            live_entries = _v1_live_entries()
            if live_entries:
                bands = _v1_bands(price_i, oi_i, live_entries, banda)
        columns.append({"t_ms": t_ms, "price": price_i, "oi_usd": oi_i,
                        "bands": bands})
    if not columns:
        raise SystemExit("No se pudo reconstruir ninguna columna.")

    last = columns[-1]
    up = sum(v["short_usd"] for b, v in last["bands"].items()
             if b >= last["price"])
    down = sum(v["long_usd"] for b, v in last["bands"].items()
               if b < last["price"])

    # Eje Y común: cubre precios de la ventana ±10%, en bandas.
    prices = [c["price"] for c in columns]
    y_lo = math.floor(min(prices) * 0.90 / banda) * banda
    y_hi = math.ceil(max(prices) * 1.10 / banda) * banda
    band_levels = list(range(int(y_lo), int(y_hi) + banda, banda))
    max_cell = 0.0
    for c in columns:
        for v in c["bands"].values():
            max_cell = max(max_cell, v["long_usd"] + v["short_usd"])

    data = {
        "version": version, "horas": horas, "dias": dias, "banda": banda,
        "low_frac_pct": (round(PARAMS[version][0] * 100, 1)
                         if version in PARAMS else None),
        "half_life_h": PARAMS[version][1] if version in PARAMS else None,
        "price_now": price_now, "price_src": price_src,
        "oi_sources": oi_sources, "total_oi_now": total_oi_now,
        "up_usd": up, "down_usd": down, "max_cell_usd": max_cell,
        "band_levels": band_levels,
        "columns": [{
            "t_ms": c["t_ms"], "price": c["price"], "oi_usd": c["oi_usd"],
            "cells": {str(b): [round(v["long_usd"]), round(v["short_usd"])]
                      for b, v in c["bands"].items()},
        } for c in columns],
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "generated_local": time.strftime("%Y-%m-%d %H:%M %Z"),
    }
    if json_salida:
        # Snapshot para el tablero: SIN parametros del modelo (ni
        # fraccion, vida media, ventana ni tilt) para lectores.
        limpio = {k: data[k] for k in ("version","horas","banda","price_now",
                   "price_src","oi_sources","total_oi_now","up_usd","down_usd",
                   "max_cell_usd","band_levels","columns","generated",
                   "generated_local")}
        limpio["nota"] = ("Modelo estimado, no ordenes reales. Fuentes OI en "
                          "oi_sources (sin Binance ni Bybit en esta maquina): montos "
                          "subestiman. Brillo relativo dentro del grafico, "
                          "normalizado a la celda maxima; no comparable "
                          "entre dias ni versiones.")
        tmp = json_salida + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(limpio, f, ensure_ascii=False)
        os.replace(tmp, json_salida)
    html = _HTML.replace("__DATA__", json.dumps(data))
    with open(salida, "w", encoding="utf-8") as f:
        f.write(html)
    ruta = os.path.abspath(salida)
    print(f"BTC ${price_now:,.0f} ({price_src})  OI total "
          f"${total_oi_now/1e6:,.0f}M de {', '.join(oi_sources)}  "
          f"[gráfico v{version}, {horas}h]")
    print(f"Columna actual: arriba (shorts) ${up/1e6:,.0f}M | "
          f"abajo (longs) ${down/1e6:,.0f}M")
    print(f"Guardado: {ruta}")
    if abrir:
        webbrowser.open("file://" + ruta)
    return {"ruta": ruta, "price": price_now, "oi_sources": oi_sources,
            "total_oi_usd": total_oi_now, "up_usd": up, "down_usd": down,
            "version": version, "horas": horas, "columns": len(columns)}


_HTML = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Mapa de calor de liquidaciones BTC (estimado)</title>
<style>
  body { background:#0d0d17; color:#e8e8f0; font-family:system-ui,Arial,sans-serif;
         margin:16px; }
  h1 { font-size:18px; margin:0 0 4px 0; }
  .sub { color:#a0a0b8; font-size:13px; margin-bottom:10px; }
  #wrap { position:relative; max-width:1280px; }
  canvas { width:100%; height:auto; display:block; background:#12081f; }
  #tip { position:absolute; pointer-events:none; background:rgba(10,10,20,.92);
         border:1px solid #555; border-radius:4px; padding:6px 8px;
         font-size:12px; display:none; white-space:pre; z-index:5; }
  .leyenda { max-width:1280px; color:#b8b8cc; font-size:12.5px; line-height:1.55;
             margin-top:12px; border-top:1px solid #333; padding-top:10px; }
  .leyenda b { color:#e8e8f0; }
</style>
</head>
<body>
<h1>Mapa de calor de liquidaciones BTC — estimado, estilo Coinglass</h1>
<div class="sub" id="sub"></div>
<div id="wrap">
  <canvas id="cv" width="1280" height="720"></canvas>
  <div id="tip"></div>
</div>
<div class="leyenda" id="leyenda"></div>
<script>
const D = __DATA__;
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const W = cv.width, H = cv.height;
const M = {l:78, r:210, t:18, b:44};           // márgenes; derecha = barras
const plotW = W - M.l - M.r, plotH = H - M.t - M.b;
const levels = D.band_levels, banda = D.banda;
const yLo = levels[0], yHi = levels[levels.length-1] + banda;
const nCol = D.columns.length;
const colW = plotW / nCol;
const yPix = p => M.t + plotH * (1 - (p - yLo) / (yHi - yLo));
const cellH = plotH * banda / (yHi - yLo);

// Escala morado -> amarillo (tipo inferno)
const STOPS = [[0,'#160a2e'],[0.25,'#4b1478'],[0.45,'#932667'],
               [0.65,'#dd513a'],[0.82,'#fca636'],[1,'#f0f921']];
function hexRgb(h){return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),
                           parseInt(h.slice(5,7),16)];}
function color(t){
  t = Math.max(0, Math.min(1, t));
  for (let i=1;i<STOPS.length;i++){
    if (t <= STOPS[i][0]){
      const [t0,c0]=STOPS[i-1], [t1,c1]=STOPS[i];
      const f=(t-t0)/(t1-t0), a=hexRgb(c0), b=hexRgb(c1);
      return `rgb(${a.map((v,j)=>Math.round(v+(b[j]-v)*f)).join(',')})`;
    }
  }
  return STOPS[STOPS.length-1][1];
}
const fmtM = x => '$' + (x/1e6).toLocaleString('en-US',{maximumFractionDigits:0}) + 'M';
const fmtP = p => '$' + Math.round(p).toLocaleString('en-US');

// Fondo y celdas del mapa de calor
ctx.fillStyle = color(0); ctx.fillRect(M.l, M.t, plotW, plotH);
D.columns.forEach((c,i)=>{
  const x = M.l + i*colW;
  for (const [bStr,[lng,shrt]] of Object.entries(c.cells)){
    const b = parseFloat(bStr), tot = lng + shrt;
    if (tot <= 0) continue;
    ctx.fillStyle = color(Math.sqrt(tot / D.max_cell_usd));
    ctx.fillRect(x, yPix(b+banda), Math.ceil(colW), Math.ceil(cellH));
  }
});

// Eje Y: precios cada ~10 bandas
ctx.fillStyle = '#c8c8dc'; ctx.font = '12px system-ui,Arial';
ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
const stepY = Math.max(1, Math.round(levels.length/12));
levels.forEach((b,i)=>{
  if (i % stepY) return;
  const y = yPix(b + banda/2);
  ctx.fillText(fmtP(b), M.l - 8, y);
  ctx.strokeStyle = 'rgba(255,255,255,0.07)';
  ctx.beginPath(); ctx.moveTo(M.l, y); ctx.lineTo(M.l+plotW, y); ctx.stroke();
});

// Eje X: horas (hora local del navegador)
ctx.textAlign = 'center'; ctx.textBaseline = 'top';
const stepX = Math.max(1, Math.round(nCol/8));
D.columns.forEach((c,i)=>{
  if (i % stepX && i !== nCol-1) return;
  const d = new Date(c.t_ms);
  const hh = String(d.getHours()).padStart(2,'0') + ':00';
  ctx.fillText(hh, M.l + (i+0.5)*colW, M.t + plotH + 8);
});

// Línea de precio
ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2; ctx.beginPath();
D.columns.forEach((c,i)=>{
  const x = M.l + (i+0.5)*colW, y = yPix(c.price);
  i ? ctx.lineTo(x,y) : ctx.moveTo(x,y);
});
ctx.stroke();
const last = D.columns[nCol-1];
ctx.fillStyle = '#fff';
ctx.beginPath(); ctx.arc(M.l+(nCol-0.5)*colW, yPix(last.price), 4, 0, 7); ctx.fill();

// Barras del mapa actual a la derecha (longs abajo, shorts arriba)
const bx = M.l + plotW + 14, bw = M.r - 70;
let maxBar = 0;
for (const [bStr,[lng,shrt]] of Object.entries(last.cells))
  maxBar = Math.max(maxBar, lng, shrt);
ctx.textAlign = 'left'; ctx.font = '11px system-ui,Arial';
for (const [bStr,[lng,shrt]] of Object.entries(last.cells)){
  const b = parseFloat(bStr), y = yPix(b+banda), h = Math.max(2, cellH-1);
  if (b < last.price && lng > 0){
    ctx.fillStyle = '#3fa7ff';
    ctx.fillRect(bx, y, bw*lng/maxBar, h);
    ctx.fillStyle = '#c8c8dc';
    ctx.fillText(fmtM(lng), bx + bw*lng/maxBar + 4, y + h/2);
  }
  if (b >= last.price && shrt > 0){
    ctx.fillStyle = '#ff5a5a';
    ctx.fillRect(bx, y, bw*shrt/maxBar, h);
    ctx.fillStyle = '#c8c8dc';
    ctx.fillText(fmtM(shrt), bx + bw*shrt/maxBar + 4, y + h/2);
  }
}
ctx.fillStyle = '#e8e8f0'; ctx.font = 'bold 12px system-ui,Arial';
ctx.fillText('Mapa actual', bx, M.t - 6);
ctx.font = '11px system-ui,Arial';
ctx.fillStyle = '#ff5a5a'; ctx.fillText('■ shorts arriba', bx, M.t + plotH + 8);
ctx.fillStyle = '#3fa7ff'; ctx.fillText('■ longs abajo', bx + 105, M.t + plotH + 8);

// Tooltip
const tip = document.getElementById('tip');
cv.addEventListener('mousemove', ev=>{
  const r = cv.getBoundingClientRect();
  const x = (ev.clientX - r.left) * W / r.width;
  const y = (ev.clientY - r.top) * H / r.height;
  const i = Math.floor((x - M.l) / colW);
  if (i < 0 || i >= nCol || y < M.t || y > M.t + plotH){ tip.style.display='none'; return; }
  const p = yLo + (1 - (y - M.t)/plotH) * (yHi - yLo);
  const b = Math.floor(p / banda) * banda;
  const c = D.columns[i];
  const cell = c.cells[String(b)] || [0,0];
  const d = new Date(c.t_ms);
  tip.textContent =
    d.toLocaleString() + '\n' +
    'banda ' + fmtP(b) + '–' + fmtP(b+banda) + '\n' +
    'longs ' + fmtM(cell[0]) + ' · shorts ' + fmtM(cell[1]) + '\n' +
    'precio ' + fmtP(c.price);
  tip.style.display = 'block';
  tip.style.left = (ev.clientX - r.left + 14) + 'px';
  tip.style.top = (ev.clientY - r.top + 14) + 'px';
});
cv.addEventListener('mouseleave', ()=> tip.style.display='none');

// Subtítulo y leyenda honesta
const fuentes = Object.keys(D.oi_sources).join(', ');
document.getElementById('sub').textContent =
  'BTC ' + fmtP(D.price_now) + ' (' + D.price_src + ') · OI total ' +
  fmtM(D.total_oi_now) + ' (' + fuentes + ') · arriba ' + fmtM(D.up_usd) +
  ' vs abajo ' + fmtM(D.down_usd) + ' · generado ' + D.generated_local;
document.getElementById('leyenda').innerHTML =
  '<b>Modelo estimado, no órdenes reales.</b> Ningún exchange centralizado ' +
  'publica el precio de liquidación de cada posición; esto reparte el open ' +
  'interest con una distribución de apalancamiento asumida. Versión del modelo: ' +
  '<b>v' + ({'11':'1.1','12':'1.2','13':'1.3','131':'1.3.1'}[D.version] || '1') + '</b>' +
  (D.version !== '1'
    ? ' (ventana de entradas ' + D.dias + ' días, precio típico, volumen×f(ΔOI)×' +
      'decaimiento vida media ' + D.half_life_h + 'h, filtro de posiciones vivas, tiers 1x–100x con ' + D.low_frac_pct + '% en 1x–3x' +
      (D.version === '131' ? ', inclinado por lado según el ratio long/short de cuentas OKX de cada hora' : '') + ').'
    : ' (entradas 24h por cierre ponderado por volumen, pesos calibrados 5x–100x).') +
  ' Cada columna reconstruye el mapa de esa hora con velas 1H de OKX y la serie ' +
  'Rubik de OI; la columna actual usa el precio y el OI total en vivo (' + fuentes +
  '), y las históricas escalan ese OI según la serie Rubik (supuesto: participación ' +
  'de cada exchange constante en la ventana). <b>El brillo es relativo dentro de ' +
  'este gráfico</b> (raíz cuadrada de la intensidad, normalizado a la celda máxima: ' +
  fmtM(D.max_cell_usd) + '), no comparable con otros gráficos ni con Coinglass. ' +
  'Bandas de ' + fmtP(D.banda) + ', ±10% del precio de cada hora.';
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horas", type=int, default=24,
                    help="columnas horarias a reconstruir (default 24)")
    ap.add_argument("--version", choices=("1", "11", "12", "13", "131"),
                    default="12",
                    help="lógica del modelo: 1, 11, 12, 13 o 131 "
                         "(default 12; 13/131 en paralelo hasta el "
                         "próximo evento fuera de muestra)")
    ap.add_argument("--dias", type=float, default=None,
                    help="ventana de entradas en días (default: la de "
                         "la versión, 7 o 7.7)")
    ap.add_argument("--banda", type=int, default=500)
    ap.add_argument("--salida", default="mapa_calor.html")
    ap.add_argument("--json-salida", default=None,
                    help="escribe snapshot JSON sin parametros para el tablero")
    ap.add_argument("--no-abrir", action="store_true",
                    help="genera el HTML sin abrir el navegador")
    args = ap.parse_args()
    mostrar_mapa_liquidez(horas=args.horas, version=args.version,
                          dias=args.dias, banda=args.banda,
                          salida=args.salida, abrir=not args.no_abrir,
                          json_salida=args.json_salida)


if __name__ == "__main__":
    main()
