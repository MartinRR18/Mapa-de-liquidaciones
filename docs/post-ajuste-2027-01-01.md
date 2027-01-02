# Post-ajuste 1 ene 2027 — etapa 2 del ciclo

Esquema adoptado por Martin el 2026-12-22: **versión = estructura**; recalibrar no crea versión nueva. Etapa 1: calificación real de la predicción congelada contra liquidaciones reales. Etapa 2 (este documento): cada estructura se optimiza/recalibra con **toda la historia** y se reporta su ajuste global actualizado. Esta corrida es la del 1 ene 2027, después de calificar el barrido bajista 31 dic → 1 ene (primera con la vara principal nueva del feed directo de OKX en etapa 1); **no** sobrescribe `datos/parametros_vigentes.json`: aplicar el objetivo nuevo al congelamiento lo decide Martin.

Historia: 6 eventos de calibración (3, 4, 6, 7, 9, 10 dic) + cluster 14–16 dic como **una** unidad + evento 20→21 dic con **peso 0.5** (dato real 3h28 tarde, sin desglose OKX, cambio de estado durante la ventana; ver `docs/calificacion-evento-2026-12-21-preliminar.md`) + squeeze 21→22 dic con **peso 1.0** (CoinGlass 20:06 CST, shorts BTC 24h $256.148M, escala histórica 11.6% = $29.713M) + barrido alcista 23→24 dic con **peso 1.0** (CoinGlass 20:08-20:09 CST, shorts BTC 24h $135.580M, escala histórica 11.6% = $15.727M) + barrido alcista 29→30 dic con **peso 1.0** (CoinGlass ~20:07-20:08 CST, shorts BTC 24h $351.30M, escala histórica 11.6% = $40.751M; la escala principal de etapa 1, OKX real $8.26M según CoinGlass, va en la calificación) + barrido bajista 30→31 dic con **peso 1.0** (CoinGlass ~20:05-20:06 CST, longs BTC 24h $91.950M, escala histórica 11.6% = $10.666M; escala principal de etapa 1, OKX real $6.759M según CoinGlass, va en la calificación; independiente del squeeze 29→30 por ser el lado contrario, longs liquidados) + barrido bajista 31 dic → 1 ene 2027 con **peso 1.0** (CoinGlass ~20:08-20:09 hora CDMX, longs BTC 24h $227.314M, escala histórica 11.6% = $26.368M; la escala principal de etapa 1, feed directo OKX longs $33.990M piso, va en la calificación y como serie aparte abajo, sin mezclarse en esta media; segunda ventana bajista seguida pero con estabilización y OI reconstruido entre ambas, independiente con salvedad). Total 13 unidades. Los parámetros de partida (antes) son los vigentes aplicados desde el 22 dic (`datos/parametros_vigentes.json`, estado amortiguado). Objetivo: media ponderada de (ln predicho/real)², regularizada hacia los parámetros vigentes (λ=0.02). Solo se mueven los parámetros de cada estructura; no se reoptimizan los pesos por tier (con 13 unidades eso memorizaría la muestra). En v1 se permite un solo grado de libertad: inclinación alpha de los pesos 5x–100x. El **factor** es predicho/real: 1.00x perfecto. La **media geométrica** es el error típico multiplicativo. Modelo estimado, no órdenes reales.

## Tabla comparativa (ajuste global in-sample)

| Versión | Geo antes | Geo después | LOO geo | Empeora >25% |
|---|---|---|---|---|
| v1 | 14.49x | 5.95x | 5.95x | ninguna |
| v1.1 | 2.80x | 1.12x | 1.12x | 3 dic, 4 dic, 6 dic squeeze |
| v1.2 | 1.93x | 1.08x | 1.08x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k |
| v1.3 | 1.45x | 1.05x | 1.06x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k, CPI 10 dic |
| v1.3.1 | 1.45x | 1.06x | 1.06x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k, CPI 10 dic |
| v1.4 | 1.45x | 1.06x | 1.07x | 3 dic, 4 dic, 6 dic squeeze, 7 dic bolsillo 48k, CPI 10 dic |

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
| 29->30 dic squeeze | 13.36x | 4.07x | 4.07x |
| 30->31 dic barrido | 15.54x | 3.24x | 3.24x |
| 31dic->1ene barrido | 15.49x | 7.21x | 7.21x |

## v1.1

- Parámetros antes: low_frac=0.597
- Parámetros después: low_frac=0.821

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 1.41x | 0.57x | 0.54x |
| 4 dic | 0.95x | 0.35x | 0.32x |
| 6 dic squeeze | 1.20x | 0.49x | 0.46x |
| 7 dic bolsillo 48k | 1.89x | 0.75x | 0.72x |
| FOMC 9 dic | 2.86x | 1.14x | 1.14x |
| CPI 10 dic | 2.22x | 0.87x | 0.86x |
| cluster 14-16 dic | 3.16x | 1.22x | 1.23x |
| 20->21 dic (tardío) | 6.53x | 2.66x | 2.76x |
| 21->22 dic squeeze | 4.40x | 1.76x | 1.84x |
| 23->24 dic squeeze | 4.52x | 1.73x | 1.81x |
| 29->30 dic squeeze | 3.62x | 1.51x | 1.55x |
| 30->31 dic barrido | 4.03x | 1.69x | 1.76x |
| 31dic->1ene barrido | 5.65x | 2.31x | 2.46x |

## v1.2

- Parámetros antes: low_frac=0.707
- Parámetros después: low_frac=0.826

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.98x | 0.55x | 0.53x |
| 4 dic | 0.63x | 0.34x | 0.31x |
| 6 dic squeeze | 0.84x | 0.48x | 0.45x |
| 7 dic bolsillo 48k | 1.30x | 0.72x | 0.70x |
| FOMC 9 dic | 1.97x | 1.10x | 1.10x |
| CPI 10 dic | 1.52x | 0.84x | 0.83x |
| cluster 14-16 dic | 2.14x | 1.17x | 1.19x |
| 20->21 dic (tardío) | 4.54x | 2.56x | 2.66x |
| 21->22 dic squeeze | 3.04x | 1.70x | 1.78x |
| 23->24 dic squeeze | 3.05x | 1.67x | 1.74x |
| 29->30 dic squeeze | 2.55x | 1.45x | 1.49x |
| 30->31 dic barrido | 2.85x | 1.64x | 1.70x |
| 31dic->1ene barrido | 3.94x | 2.23x | 2.37x |

## v1.3

- Parámetros antes: low_frac=0.714, half_life_h=208, window_days=7.984
- Parámetros después: low_frac=0.764, half_life_h=226, window_days=9.833

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.93x | 0.67x | 0.64x |
| 4 dic | 0.55x | 0.41x | 0.37x |
| 6 dic squeeze | 0.63x | 0.48x | 0.45x |
| 7 dic bolsillo 48k | 0.91x | 0.69x | 0.67x |
| FOMC 9 dic | 1.40x | 1.04x | 1.05x |
| CPI 10 dic | 0.94x | 0.69x | 0.66x |
| cluster 14-16 dic | 1.67x | 1.19x | 1.21x |
| 20->21 dic (tardío) | 3.22x | 2.31x | 2.41x |
| 21->22 dic squeeze | 2.52x | 1.97x | 2.11x |
| 23->24 dic squeeze | 1.98x | 1.37x | 1.43x |
| 29->30 dic squeeze | 1.98x | 1.42x | 1.47x |
| 30->31 dic barrido | 1.75x | 1.14x | 1.17x |
| 31dic->1ene barrido | 3.61x | 2.49x | 2.75x |

## v1.3.1

- Parámetros antes: low_frac=0.717, half_life_h=202, window_days=7.958, tilt=0.010
- Parámetros después: low_frac=0.765, half_life_h=215, window_days=9.833, tilt=0.018

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.96x | 0.74x | 0.69x |
| 4 dic | 0.57x | 0.46x | 0.36x |
| 6 dic squeeze | 0.61x | 0.44x | 0.39x |
| 7 dic bolsillo 48k | 0.88x | 0.65x | 0.60x |
| FOMC 9 dic | 1.36x | 0.99x | 0.98x |
| CPI 10 dic | 0.95x | 0.72x | 0.69x |
| cluster 14-16 dic | 1.71x | 1.27x | 1.32x |
| 20->21 dic (tardío) | 3.30x | 2.48x | 2.63x |
| 21->22 dic squeeze | 2.40x | 1.80x | 2.02x |
| 23->24 dic squeeze | 1.90x | 1.28x | 1.33x |
| 29->30 dic squeeze | 1.91x | 1.34x | 1.39x |
| 30->31 dic barrido | 1.77x | 1.20x | 1.26x |
| 31dic->1ene barrido | 3.67x | 2.64x | 3.24x |

## v1.4

- Parámetros antes: low_frac=0.699, half_life_h=202, window_days=7.984, realization=0.952, dead=0.861
- Parámetros después: low_frac=0.747, half_life_h=227, window_days=9.792, realization=0.939, dead=0.888

| Unidad | Antes | Después | LOO (fuera) |
|---|---|---|---|
| 3 dic | 0.92x | 0.68x | 0.64x |
| 4 dic | 0.54x | 0.41x | 0.36x |
| 6 dic squeeze | 0.63x | 0.48x | 0.45x |
| 7 dic bolsillo 48k | 0.91x | 0.69x | 0.67x |
| FOMC 9 dic | 1.39x | 1.04x | 1.04x |
| CPI 10 dic | 0.93x | 0.69x | 0.66x |
| cluster 14-16 dic | 1.66x | 1.19x | 1.21x |
| 20->21 dic (tardío) | 3.21x | 2.32x | 2.41x |
| 21->22 dic squeeze | 2.51x | 1.98x | 2.11x |
| 23->24 dic squeeze | 1.96x | 1.37x | 1.48x |
| 29->30 dic squeeze | 1.97x | 1.43x | 1.49x |
| 30->31 dic barrido | 1.75x | 1.15x | 1.26x |
| 31dic->1ene barrido | 3.59x | 2.51x | 2.84x |

## Limitaciones y pendientes

- El evento 20→21 dic entró con peso 0.5 y escala histórica 11.6% por falta de desglose OKX; no es evidencia de la misma calidad que un evento bien capturado al cierre.
- v1.1 y v1.2 son la misma estructura (difieren solo en el low_frac inicial); al recalibrar con la misma historia sus parámetros tienden a converger. Se reportan ambas por continuidad del congelamiento.
- Este objetivo **no se aplicó** al congelamiento: `datos/parametros_vigentes.json` sigue con el estado amortiguado aprobado el 22 dic (`docs/integracion-parametros-2026-12-22.md`). Aplicar esto, y con qué amortiguación, lo decide Martin.
- El squeeze 21→22 dic entró en escala histórica 11.6% por comparabilidad con cluster y 20→21 dic; en escala principal OKX real su factor es 2.62x mayor para todas las versiones (el orden no cambia).
- El barrido 23→24 dic entró igual, en escala histórica 11.6%; en escala principal OKX real ($4.288M, 3.2% de los shorts BTC) su factor de etapa 1 es 3.67x mayor para todas las versiones.
- El barrido 29→30 dic entró igual, en escala histórica 11.6%; en escala principal OKX real según CoinGlass ($8.26M, 2.4% de los shorts BTC) su factor de etapa 1 es 4.93x mayor para todas las versiones. Ojo: el feed directo de liquidaciones de OKX sumó $39.86M de shorts BTC en la ventana, muy cerca del equivalente histórico $40.75M y 4.8x lo que CoinGlass atribuye a OKX; la discrepancia entre fuentes queda registrada en la calificación y no se resolvió aquí.
- El barrido 30→31 dic entró igual, en escala histórica 11.6%; en escala principal OKX real según CoinGlass ($6.759M, 7.35% de los longs BTC) su factor de etapa 1 es 1.58x mayor para todas las versiones. Ojo: el feed directo de liquidaciones de OKX sumó $23.64M de longs BTC en la ventana, 3.5x lo que CoinGlass atribuye a OKX y 2.2x el equivalente histórico $10.666M; la discrepancia entre fuentes queda registrada en la calificación y no se resolvió aquí.
- El barrido 31 dic → 1 ene 2027 entró en escala histórica 11.6% ($26.368M) para que el ajuste global siga comparable con toda la historia; su etapa 1 ya se calificó con la vara principal nueva aprobada por Martin el 1 ene 2027 (feed directo OKX, longs $33.990M, piso). Serie aparte en vara principal nueva (factores predicho/real de la foto congelada, techo del error porque el real es piso): v1 12.20x, v1.1 4.39x, v1.2 3.06x, v1.3 2.80x, v1.3.1 2.85x, v1.4 2.78x. Es el primer evento en la vara nueva: todavía no hay ajuste global en esa escala y no se mezcla con la histórica en una misma media geométrica. CoinGlass atribuyó a OKX longs $8.725M (3.84% de los longs BTC), 3.9x abajo del feed directo, tercer evento seguido con la discrepancia. Las decisiones pendientes de Martin (aplicar el post-ajuste amortiguado, centro de masa, piloto de libro de órdenes, colector de flujo agresivo) no están aprobadas y no se aplicaron.
- En v1 la inclinación alpha pegó contra su cota (-1.5): ni inclinando todos los pesos hacia apalancamiento bajo su estructura (entradas 24h, sin tiers 1x-3x, sin filtro de vivas) baja de ~6x. Es el techo de esa estructura, no un problema de parámetros.
- Varias versiones empeoran >25% en algún evento temprano (3/4/6 dic) al recalibrar: el ajuste global baja el nivel para acomodar cluster y 20-21 dic, donde todas sobrepredecían, y eso aleja de 1 los eventos donde ya estaban cerca. Es el compromiso variacional visible: mejora el conjunto, no cada evento.
- En esta corrida se refrescó la serie Rubik (OI horario OKX) del caché de reconstrucción, que estaba detenida el 22 dic: sin refrescar, el factor antes del 30→31 dic salía ~40% abajo de la foto congelada en v1.1–v1.4 (la foto usó Rubik vivo); con el refresco queda a ~5% de la etapa 1 (v1.3: 1.75x reconstruido vs 1.66x foto, escala histórica). Esto mueve apenas los factores reconstruidos de eventos recientes (p. ej. 29→30 dic v1.3: 2.08x → 1.98x, igual a su etapa 1); no reescribe ninguna calificación pasada.
- Nada se subió a GitHub en esta corrida; el default del gráfico sigue siendo v1.2.
