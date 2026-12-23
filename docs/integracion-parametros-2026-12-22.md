# Integración de parámetros vigentes — actualización amortiguada (22 dic 2026)

Aprobada por Martin el 2026-12-22. Cierra el ciclo etapa 1 → etapa 2:
desde la foto del 2026-12-22 20:00 America/Mexico_City, cada versión
predice con el estado aplicado de `datos/parametros_vigentes.json`,
leído vía `src/parametros.py` (si el archivo falta o falla, cada
script conserva sus constantes históricas). Cada snapshot guarda los
parámetros con los que predijo (`low_lev_fraction`, `half_life_h`,
`window_days`, `tilt`, `realization`, `dead_mass_return` y
`parametros_fecha`; v1 guarda `alpha` y `lev_weights`).

## Valores aplicados vs objetivo del post-ajuste

| Versión | Aplicado | Objetivo etapa 2 | Regla |
|---|---|---|---|
| v1 | alpha 0.0 | alpha −1.5 | control fijo, sin recalibrar |
| v1.1 | low_frac 0.59748 | 0.74495 | mitad de camino desde 0.45 |
| v1.2 | low_frac 0.70675 | 0.76350 | mitad de camino desde 0.65 |
| v1.3 | low 0.71416, vida media 208.3h, ventana 7.984d | igual | completo |
| v1.3.1 | low 0.71685, 202.0h, 7.958d, tilt 0.00958 | igual | completo |
| v1.4 | low 0.69920, 202.2h, 7.984d, realización 0.95241, masa muerta 0.86128 | igual | completo |

El objetivo completo queda conservado en el campo
`objetivo_post_ajuste` del JSON; `datos/post_ajuste_2026-12-22.json`
no se alteró. `src/post_ajuste.py` regenera el estado aplicado con
esta misma regla si se vuelve a correr.

## Por qué amortiguar

- El parámetro que se mueve (`low_frac`, masa en 1x–3x) no es
  apalancamiento declarado literal: es un parámetro **efectivo** de
  cuánta masa liquida lejos del precio por colateral grueso. Hyperliquid
  lo confirma: solo 6.8% del nocional declara 1x–3x y 41% declara
  21x–40x, pero 85% es margen cruzado y solo ~6.0% del nocional
  liquida a menos de 10% del precio (escaneo 2026-12-21). La dirección
  del ajuste (más masa lejana) es correcta; la lectura literal no.
- Ese parámetro efectivo probablemente depende del **régimen**
  (tasas, apetito por riesgo). Todos los eventos de calibración son
  de diciembre 2026, mismo régimen de tasas altas y
  desapalancamiento: el objetivo estima el parámetro de este régimen,
  no una constante universal. Aplicar el salto completo en v1.1
  (0.45 → 0.745) y v1.2 (0.65 → 0.763) en un paso apostaría a que
  diciembre es el estado permanente y haría converger versiones cuya
  identidad era ser hipótesis distintas.
- v1 queda como **control fijo**: si todo se mueve, se pierde la
  referencia contra la que medir la mejora.
- v1.3/v1.3.1/v1.4 cambian moderado (0.681 → 0.70–0.72), así que
  aplican completo.

## Régimen como estructura futura (documentado, no implementado)

Cuando haya eventos de otro régimen, el parámetro efectivo puede
condicionarse a termómetros rápidos de apetito por riesgo —funding
rate, crecimiento del interés abierto, volatilidad realizada, flujos
de ETF, dólar, rendimiento real de bonos— con la tasa de la Fed como
variable lenta de fondo. Eso sería una estructura nueva candidata
(versión nueva), no una recalibración. Con 8 unidades del mismo
régimen hoy no se puede estimar: solo se memorizaría la muestra.
Desde el 22 dic 2026 el recolector horario ya acumula el funding
vigente de OKX (intervalo 8h) e Hyperliquid (intervalo 1h, con
prima), crudos con su intervalo, alineado con OI y ratio long/short.

## Corrección incluida

v1.4 llamaba `v13.lev_weights()` y habría heredado el `low_frac` de
v1.3 (0.71416) en vez del suyo (0.69920); ahora pasa
`lev_weights(LOW_LEV_FRACTION)`.
