# Post-ajuste noche 22 dic 2026 — etapa 2 del ciclo

Esquema adoptado por Martin el 2026-12-22: **versión = estructura**; recalibrar no crea versión nueva. Etapa 1: calificación real de la predicción congelada contra liquidaciones reales. Etapa 2 (este documento): cada estructura se optimiza/recalibra con **toda la historia** y se reporta su ajuste global actualizado. Esta corrida es la de la noche del 22 dic, después de calificar el squeeze 21→22 dic; **no** sobrescribe `datos/parametros_vigentes.json`: aplicar el objetivo nuevo al congelamiento lo decide Martin.

Historia: 6 eventos de calibración (3, 4, 6, 7, 9, 10 dic) + cluster 14–16 dic como **una** unidad + evento 20→21 dic con **peso 0.5** (dato real 3h28 tarde, sin desglose OKX, cambio de estado durante la ventana; ver `docs/calificacion-evento-2026-12-21-preliminar.md`) + squeeze 21→22 dic con **peso 1.0** (CoinGlass 20:06 CST, shorts BTC 24h $256.148M, escala histórica 11.6% = $29.713M para no mezclar varas; la escala principal de etapa 1, OKX real $11.344M, va en la calificación). Total 9 unidades. Objetivo: media ponderada de (ln predicho/real)², regularizada hacia los parámetros vigentes (λ=0.02). Solo se mueven los parámetros de cada estructura; no se reoptimizan los pesos por tier (con 9 unidades eso memorizaría la muestra). En v1 se permite un solo grado de libertad: inclinación alpha de los pesos 5x–100x. El **factor** es predicho/real: 1.00x perfecto. La **media geométrica** es el error típico multiplicativo. Modelo estimado, no órdenes reales.

## Tabla comparativa (ajuste global in-sample)

| Versión | Geo antes | Geo después | LOO geo | Empeora >25% |
|---|---|---|---|---|
| v1 | 13.49x | 6.18x | 6.18x | ninguna |
| v1.1 | 3.41x | 1.22x | 1.22x | 4 dic |
| v1.2 | 1.94x | 1.12x | 1.12x | 3 dic, 4 dic, 6 dic squeeze |
| v1.3 | 1.48x | 1.09x | 1.09x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k |
| v1.3.1 | 1.49x | 1.10x | 1.08x | 4 dic, 6 dic squeeze, 7 dic bolsillo 48k |
| v1.4 | 1.39x | 1.09x | 1.09x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k |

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

## v1.1

- Parámetros antes: low_frac=0.450
- Parámetros después: low_frac=0.766

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 2.07x | 0.77x | 0.73x |
| 4 dic | 1.48x | 0.48x | 0.42x |
| 6 dic squeeze | 1.73x | 0.65x | 0.61x |
| 7 dic bolsillo 48k | 2.80x | 1.00x | 0.99x |
| FOMC 9 dic | 4.25x | 1.53x | 1.59x |
| CPI 10 dic | 3.32x | 1.17x | 1.18x |
| cluster 14-16 dic | 4.81x | 1.64x | 1.73x |
| 20->21 dic (tardío) | 9.52x | 3.54x | 3.79x |
| 21->22 dic squeeze | 6.48x | 2.36x | 2.60x |

## v1.2

- Parámetros antes: low_frac=0.650
- Parámetros después: low_frac=0.782

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 1.20x | 0.71x | 0.67x |
| 4 dic | 0.79x | 0.44x | 0.39x |
| 6 dic squeeze | 1.02x | 0.61x | 0.57x |
| 7 dic bolsillo 48k | 1.59x | 0.93x | 0.91x |
| FOMC 9 dic | 2.42x | 1.41x | 1.46x |
| CPI 10 dic | 1.87x | 1.08x | 1.09x |
| cluster 14-16 dic | 2.65x | 1.51x | 1.59x |
| 20->21 dic (tardío) | 5.55x | 3.27x | 3.49x |
| 21->22 dic squeeze | 3.72x | 2.18x | 2.39x |

## v1.3

- Parámetros antes: low_frac=0.681, half_life_h=133, window_days=7.700
- Parámetros después: low_frac=0.741, half_life_h=183, window_days=7.958

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 1.06x | 0.83x | 0.80x |
| 4 dic | 0.65x | 0.49x | 0.43x |
| 6 dic squeeze | 0.78x | 0.58x | 0.54x |
| 7 dic bolsillo 48k | 1.14x | 0.84x | 0.81x |
| FOMC 9 dic | 1.76x | 1.28x | 1.32x |
| CPI 10 dic | 1.24x | 0.86x | 0.83x |
| cluster 14-16 dic | 2.06x | 1.51x | 1.66x |
| 20->21 dic (tardío) | 4.06x | 2.95x | 3.16x |
| 21->22 dic squeeze | 2.99x | 2.28x | 2.52x |

## v1.3.1

- Parámetros antes: low_frac=0.681, half_life_h=133, window_days=7.700, tilt=0.036
- Parámetros después: low_frac=0.745, half_life_h=167, window_days=7.958, tilt=0.031

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 1.22x | 0.95x | 0.92x |
| 4 dic | 0.78x | 0.58x | 0.46x |
| 6 dic squeeze | 0.69x | 0.51x | 0.42x |
| 7 dic bolsillo 48k | 1.02x | 0.74x | 0.69x |
| FOMC 9 dic | 1.61x | 1.17x | 1.20x |
| CPI 10 dic | 1.31x | 0.92x | 0.89x |
| cluster 14-16 dic | 2.29x | 1.66x | 1.81x |
| 20->21 dic (tardío) | 4.47x | 3.26x | 3.64x |
| 21->22 dic squeeze | 2.59x | 1.95x | 2.40x |

## v1.4

- Parámetros antes: low_frac=0.681, half_life_h=133, window_days=7.700, realization=0.960, dead=0.850
- Parámetros después: low_frac=0.725, half_life_h=180, window_days=7.958, realization=0.947, dead=0.835

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 1.00x | 0.83x | 0.80x |
| 4 dic | 0.61x | 0.48x | 0.43x |
| 6 dic squeeze | 0.73x | 0.58x | 0.54x |
| 7 dic bolsillo 48k | 1.08x | 0.83x | 0.81x |
| FOMC 9 dic | 1.65x | 1.27x | 1.31x |
| CPI 10 dic | 1.16x | 0.86x | 0.82x |
| cluster 14-16 dic | 1.93x | 1.49x | 1.65x |
| 20->21 dic (tardío) | 3.82x | 2.94x | 3.19x |
| 21->22 dic squeeze | 2.80x | 2.26x | 2.51x |

## Limitaciones y pendientes

- El evento 20→21 dic entró con peso 0.5 y escala histórica 11.6% por falta de desglose OKX; no es evidencia de la misma calidad que un evento bien capturado al cierre.
- v1.1 y v1.2 son la misma estructura (difieren solo en el low_frac inicial); al recalibrar con la misma historia sus parámetros tienden a converger. Se reportan ambas por continuidad del congelamiento.
- Este objetivo **no se aplicó** al congelamiento: `datos/parametros_vigentes.json` sigue con el estado amortiguado aprobado el 22 dic (`docs/integracion-parametros-2026-12-22.md`). Aplicar esto, y con qué amortiguación, lo decide Martin.
- El squeeze 21→22 dic entró en escala histórica 11.6% por comparabilidad con cluster y 20→21 dic; en escala principal OKX real su factor es 2.62x mayor para todas las versiones (el orden no cambia).
- En v1 la inclinación alpha pegó contra su cota (-1.5): ni inclinando todos los pesos hacia apalancamiento bajo su estructura (entradas 24h, sin tiers 1x-3x, sin filtro de vivas) baja de ~6x. Es el techo de esa estructura, no un problema de parámetros.
- Varias versiones empeoran >25% en algún evento temprano (3/4/6 dic) al recalibrar: el ajuste global baja el nivel para acomodar cluster y 20-21 dic, donde todas sobrepredecían, y eso aleja de 1 los eventos donde ya estaban cerca. Es el compromiso variacional visible: mejora el conjunto, no cada evento.
- Nada se subió a GitHub en esta corrida; el default del gráfico sigue siendo v1.2.
