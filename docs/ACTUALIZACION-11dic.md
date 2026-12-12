# Actualización 11 dic 2026 — v1.2, v1.3 y v1.3.1

El zip anterior (6 dic) solo traía v1 y v1.1. Este paquete trae las
cinco versiones que hoy corren en paralelo, el gráfico extendido y
los documentos de la calibración. Todo sigue siendo solo biblioteca
estándar de Python: nada que instalar.

## Qué correr (Windows: `py`, macOS/Linux: `python3`)

Mapa en texto, una versión por script:

```
py mapa_liquidez.py          # v1   (control congelado)
py mapa_liquidez_v11.py      # v1.1 (control congelado)
py mapa_liquidez_v12.py      # v1.2 (default actual)
py mapa_liquidez_v13.py      # v1.3 (parámetros Optuna)
py mapa_liquidez_v131.py     # v1.3.1 (v1.3 + ratio long/short)
```

Gráfico de calor estilo Coinglass (abre el navegador):

```
py grafico.py                # v1.2, el default de hoy
py grafico.py --version 13   # v1.3
py grafico.py --version 131  # v1.3.1, ratio LS de cada hora
py grafico.py --version 11   # v1.1
py grafico.py --version 1    # v1
```

El default del gráfico sigue siendo v1.2 a propósito: v1.3 y v1.3.1
están en paralelo hasta que el próximo evento limpio fuera de muestra
las califique (congelamiento diario 20:00 CST ya programado).

## Por qué correrlo en tu PC

Desde la máquina de Charry solo responde OKX (Binance 451 por región,
Bybit 403 por IP de datacenter, Hyperliquid intermitente), así que
los montos absolutos van subestimados y hay que normalizar a escala
OKX. En tu PC respondieron los cuatro venues ($11,570M de OI total
el 5 dic): la escala es la real y la comparación contra CoinGlass es
directa. Lo que no cambia: las entradas siguen viniendo de velas OKX
aplicadas a todo el OI y la distribución de apalancamiento sigue
supuesta. Escala real, misma forma estimada.

## Documentos incluidos

- `hitos-y-rendimiento.md` — cronograma y error por versión
  (v1 9.81x → v1.3 1.05x, este último dentro de muestra).
- `propuesta-general-y-variantes.md` — regla formal de validación,
  ablaciones y qué pasó / no pasó.
- `modelos-liquidacion-recalibracion.md` — cómo se recalibró v1.2.
- `calificacion-fomc-cpi-2026-12-11.md` — calificación formal FOMC/CPI.
- `README.md` — el original del 6 dic (v1/v1.1); esta nota lo
  actualiza sin reescribirlo.
