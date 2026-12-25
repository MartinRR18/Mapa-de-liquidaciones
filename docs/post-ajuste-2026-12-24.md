# Post-ajuste 24 dic 2026 — etapa 2 del ciclo

Esquema adoptado por Martin el 2026-12-22: **versión = estructura**; recalibrar no crea versión nueva. Etapa 1: calificación real de la predicción congelada contra liquidaciones reales. Etapa 2 (este documento): cada estructura se optimiza/recalibra con **toda la historia** y se reporta su ajuste global actualizado. Esta corrida es la del 24 dic, después de calificar el barrido alcista 23→24 dic; **no** sobrescribe `datos/parametros_vigentes.json`: aplicar el objetivo nuevo al congelamiento lo decide Martin.

Historia: 6 eventos de calibración (3, 4, 6, 7, 9, 10 dic) + cluster 14–16 dic como **una** unidad + evento 20→21 dic con **peso 0.5** (dato real 3h28 tarde, sin desglose OKX, cambio de estado durante la ventana; ver `docs/calificacion-evento-2026-12-21-preliminar.md`) + squeeze 21→22 dic con **peso 1.0** (CoinGlass 20:06 CST, shorts BTC 24h $256.148M, escala histórica 11.6% = $29.713M) + barrido alcista 23→24 dic con **peso 1.0** (CoinGlass 20:08-20:09 CST, shorts BTC 24h $135.580M, escala histórica 11.6% = $15.727M; la escala principal de etapa 1, OKX real $4.288M, va en la calificación). Total 10 unidades. Los parámetros de partida (antes) son los vigentes aplicados desde el 22 dic (`datos/parametros_vigentes.json`, estado amortiguado). Objetivo: media ponderada de (ln predicho/real)², regularizada hacia los parámetros vigentes (λ=0.02). Solo se mueven los parámetros de cada estructura; no se reoptimizan los pesos por tier (con 10 unidades eso memorizaría la muestra). En v1 se permite un solo grado de libertad: inclinación alpha de los pesos 5x–100x. El **factor** es predicho/real: 1.00x perfecto. La **media geométrica** es el error típico multiplicativo. Modelo estimado, no órdenes reales.

## Tabla comparativa (ajuste global in-sample)

| Versión | Geo antes | Geo después | LOO geo | Empeora >25% |
|---|---|---|---|---|
| v1 | 14.41x | 6.45x | 6.45x | ninguna |
| v1.1 | 2.45x | 1.14x | 1.13x | 4 dic, 6 dic squeeze |
| v1.2 | 1.68x | 1.09x | 1.09x | 3 dic, 4 dic, 6 dic squeeze |
| v1.3 | 1.26x | 1.06x | 1.07x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k, CPI 10 dic |
| v1.3.1 | 1.25x | 1.07x | 1.06x | 3 dic, 6 dic squeeze, 7 dic bolsillo 48k, CPI 10 dic |
| v1.4 | 1.25x | 1.06x | 1.07x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k, CPI 10 dic |

LOO = leave-one-event-out: recalibrar sin una unidad y predecirla, por turno. Es la medida honesta de poder predictivo, separada del ajuste global in-sample (que siempre sale optimista porque califica sobre los mismos eventos con los que se ajustó).

## v1

- Parámetros antes: alpha=0.000
- Parámetros después: alpha=-1.500

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 3.93x | 2.35x | 2.35x |
| 4 dic | 3.78x | 4.30x | 4.30x |
| 6 dic squeeze | 13.20x | 5.31x | 5.31x |
| 7 dic bolsillo 48k | 27.30x | 10.76x | 10.76x |
| FOMC 9 dic | 17.56x | 6.52x | 6.52x |
| CPI 10 dic | 16.82x | 5.95x | 5.95x |
| cluster 14-16 dic | 14.52x | 5.51x | 5.51x |
| 20->21 dic (tardío) | 34.12x | 14.53x | 14.53x |
| 21->22 dic squeeze | 18.90x | 7.33x | 7.33x |
| 23->24 dic squeeze | 26.16x | 9.46x | 9.46x |

## v1.1

- Parámetros antes: low_frac=0.597
- Parámetros después: low_frac=0.793

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 1.41x | 0.67x | 0.64x |
| 4 dic | 0.95x | 0.42x | 0.37x |
| 6 dic squeeze | 1.20x | 0.57x | 0.54x |
| 7 dic bolsillo 48k | 1.89x | 0.88x | 0.86x |
| FOMC 9 dic | 2.86x | 1.33x | 1.37x |
| CPI 10 dic | 2.22x | 1.02x | 1.02x |
| cluster 14-16 dic | 3.16x | 1.43x | 1.48x |
| 20->21 dic (tardío) | 6.53x | 3.10x | 3.28x |
| 21->22 dic squeeze | 4.40x | 2.06x | 2.22x |
| 23->24 dic squeeze | 4.51x | 2.03x | 2.19x |

## v1.2

- Parámetros antes: low_frac=0.707
- Parámetros después: low_frac=0.800

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.98x | 0.64x | 0.61x |
| 4 dic | 0.63x | 0.40x | 0.36x |
| 6 dic squeeze | 0.84x | 0.55x | 0.52x |
| 7 dic bolsillo 48k | 1.30x | 0.84x | 0.82x |
| FOMC 9 dic | 1.97x | 1.28x | 1.31x |
| CPI 10 dic | 1.52x | 0.98x | 0.98x |
| cluster 14-16 dic | 2.14x | 1.37x | 1.42x |
| 20->21 dic (tardío) | 4.54x | 2.98x | 3.15x |
| 21->22 dic squeeze | 3.04x | 1.98x | 2.13x |
| 23->24 dic squeeze | 3.04x | 1.95x | 2.10x |

## v1.3

- Parámetros antes: low_frac=0.714, half_life_h=208, window_days=7.984
- Parámetros después: low_frac=0.746, half_life_h=263, window_days=7.981

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.93x | 0.81x | 0.78x |
| 4 dic | 0.55x | 0.47x | 0.41x |
| 6 dic squeeze | 0.63x | 0.54x | 0.50x |
| 7 dic bolsillo 48k | 0.91x | 0.77x | 0.74x |
| FOMC 9 dic | 1.40x | 1.18x | 1.19x |
| CPI 10 dic | 0.94x | 0.77x | 0.73x |
| cluster 14-16 dic | 1.67x | 1.42x | 1.49x |
| 20->21 dic (tardío) | 3.22x | 2.71x | 2.86x |
| 21->22 dic squeeze | 2.52x | 2.16x | 2.47x |
| 23->24 dic squeeze | 1.93x | 1.59x | 1.78x |

## v1.3.1

- Parámetros antes: low_frac=0.717, half_life_h=202, window_days=7.958, tilt=0.010
- Parámetros después: low_frac=0.749, half_life_h=229, window_days=7.970, tilt=0.028

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.96x | 0.91x | 0.89x |
| 4 dic | 0.57x | 0.55x | 0.44x |
| 6 dic squeeze | 0.61x | 0.48x | 0.41x |
| 7 dic bolsillo 48k | 0.88x | 0.70x | 0.65x |
| FOMC 9 dic | 1.36x | 1.09x | 1.10x |
| CPI 10 dic | 0.95x | 0.82x | 0.79x |
| cluster 14-16 dic | 1.71x | 1.56x | 1.70x |
| 20->21 dic (tardío) | 3.30x | 3.00x | 3.29x |
| 21->22 dic squeeze | 2.40x | 1.88x | 2.31x |
| 23->24 dic squeeze | 1.85x | 1.43x | 1.55x |

## v1.4

- Parámetros antes: low_frac=0.699, half_life_h=202, window_days=7.984, realization=0.952, dead=0.861
- Parámetros después: low_frac=0.728, half_life_h=254, window_days=8.083, realization=0.945, dead=0.827

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.92x | 0.81x | 0.78x |
| 4 dic | 0.54x | 0.46x | 0.42x |
| 6 dic squeeze | 0.63x | 0.54x | 0.51x |
| 7 dic bolsillo 48k | 0.91x | 0.77x | 0.75x |
| FOMC 9 dic | 1.39x | 1.18x | 1.20x |
| CPI 10 dic | 0.93x | 0.77x | 0.73x |
| cluster 14-16 dic | 1.66x | 1.43x | 1.48x |
| 20->21 dic (tardío) | 3.21x | 2.72x | 2.87x |
| 21->22 dic squeeze | 2.51x | 2.17x | 2.47x |
| 23->24 dic squeeze | 1.91x | 1.57x | 1.78x |

## Limitaciones y pendientes

- El evento 20→21 dic entró con peso 0.5 y escala histórica 11.6% por falta de desglose OKX; no es evidencia de la misma calidad que un evento bien capturado al cierre.
- v1.1 y v1.2 son la misma estructura (difieren solo en el low_frac inicial); al recalibrar con la misma historia sus parámetros tienden a converger. Se reportan ambas por continuidad del congelamiento.
- Este objetivo **no se aplicó** al congelamiento: `datos/parametros_vigentes.json` sigue con el estado amortiguado aprobado el 22 dic (`docs/integracion-parametros-2026-12-22.md`). Aplicar esto, y con qué amortiguación, lo decide Martin.
- El squeeze 21→22 dic entró en escala histórica 11.6% por comparabilidad con cluster y 20→21 dic; en escala principal OKX real su factor es 2.62x mayor para todas las versiones (el orden no cambia).
- El barrido 23→24 dic entró igual, en escala histórica 11.6%; en escala principal OKX real ($4.288M, 3.2% de los shorts BTC) su factor de etapa 1 es 3.67x mayor para todas las versiones.
- En v1 la inclinación alpha pegó contra su cota (-1.5): ni inclinando todos los pesos hacia apalancamiento bajo su estructura (entradas 24h, sin tiers 1x-3x, sin filtro de vivas) baja de ~6x. Es el techo de esa estructura, no un problema de parámetros.
- Varias versiones empeoran >25% en algún evento temprano (3/4/6 dic) al recalibrar: el ajuste global baja el nivel para acomodar cluster y 20-21 dic, donde todas sobrepredecían, y eso aleja de 1 los eventos donde ya estaban cerca. Es el compromiso variacional visible: mejora el conjunto, no cada evento.
- Nada se subió a GitHub en esta corrida; el default del gráfico sigue siendo v1.2.
