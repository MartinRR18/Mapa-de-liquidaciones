# Comparación v1 vs v1.1 — mapa de liquidez BTC (5 dic 2026)

Pedido de Martin (5 dic 2026, 20:01 CST): construir la v1.1 con su
idea (perfil de volumen + ΔOI + decaimiento) **sin borrar la v1**, y
comparar cuál resulta más efectiva y precisa. La v1
(`mapa_liquidez.py`) no se modificó. Scripts: `mapa_liquidez_v11.py`,
`comparar.py` (backtest, datos en `comparacion_datos.json`),
`grafico.py` (mapa de calor estilo Coinglass).

## Qué cambió estructuralmente en la v1.1 y por qué

La calibración de la v1 dejó el ratio 4dic/3dic bien (1.22 vs 1.27
observado) pero el nivel sobrepredicho ~3.8x: error estructural, no
de pesos. La v1.1 ataca la estructura:

| | v1 | v1.1 |
|---|---|---|
| Ventana de entradas | 24h | 7 días (`--dias`), velas 1H paginadas |
| Precio de entrada por vela | cierre | precio típico (H+L+C)/3 (perfil de volumen) |
| Peso de cada hora | volumen | volumen × f(ΔOI/OI) × decaimiento |
| Decaimiento por antigüedad | no | exponencial, vida media 72h |
| Tiers de apalancamiento | 5x–100x | 1x–100x, fracción baja en 1x/2x/3x |
| Posiciones ya liquidadas | cuentan igual | filtro de vivas (ver abajo) |

- **f(ΔOI)** = `clamp(1 + 50·r, 0.25, 3.0)` con r = cambio relativo
  horario del OI (serie Rubik de OKX). Premia horas en que el OI
  creció (posiciones nuevas) y castiga sin anular las horas en que
  cayó (piso 0.25: aunque el OI total baje, igual se abren
  posiciones). En la ventana del backtest el |r| mediano horario fue
  0.32%, así que el factor típico va de ~0.85 a ~1.15 y solo muerde
  en horas de desplome de OI (p. ej. −6.3% el 3 dic 10:00 UTC → piso).
- **Filtro de vivas**: una posición (hora de entrada, apalancamiento)
  solo cuenta si el precio no cruzó su liquidación en las horas
  posteriores a su entrada; la masa muerta se redistribuye entre las
  vivas de cada lado. Sin esto, tras una caída la ventana larga
  atribuye OI actual a longs que ya fueron liquidados. En el
  backtest la masa muerta fue 20.6% de longs / 16.6% de shorts
  (estado 3 dic) y 34.8% / 18.9% (estado 4 dic).
- **Tiers bajos**: fracción combinada en 1x/2x/3x (reparto
  25%/35%/40% dentro de la fracción), pesos calibrados 5x–100x
  reescalados proporcionalmente al resto. Se probó 30%/45%/60%.
- Se mantiene: MM 0.4%, LONG_SHORT 0.50, bandas $500 en ±10%, mismas
  fuentes de precio/OI, solo librería estándar. La v1.1 guarda
  `mapa_hoy_v11.json` (no sobrescribe `mapa_hoy.json`).

## Backtest 3–4 dic 2026 (protocolo idéntico al de la calibración)

Estado pre-caída a las 00:00 UTC, mismo OI inicial estimado
($1,785M / $1,812M, solo OKX), mismo objetivo observado (longs BTC
de mercado × 10% participación OKX estimada: $145M / $183.5M),
mismo barrido (long si su liquidación cae en [low, open); short si
cae en (open, high]). La v1 reproduce exactamente la calibración
($569M / $694M), verificado por `comparar.py`.

Nocional long barrido predicho vs observado:

| Versión | 3 dic (obs $145M) | 4 dic (obs $183.5M) | Ratio 4/3 (obs 1.27) | Prop. longs predicha (obs 78% / 84%) |
|---|---|---|---|---|
| **v1 calibrada** | $569M (3.93x) | $694M (3.78x) | **1.22** | 97% / 87% |
| v1.1 bajo 30% | $411M (2.83x) | $404M (2.20x) | 0.98 | 99% / 100% |
| **v1.1 bajo 45% (elegida)** | **$300M (2.07x)** | **$271M (1.48x)** | 0.90 | 99% / 100% |
| v1.1 bajo 60% | $204M (1.40x) | $172M (0.94x) | 0.85 | 99% / 100% |
| v1.1 bajo 45% sin filtro | $298M (2.06x) | $279M (1.52x) | 0.94 | 94% / 91% |

Lectura por métrica:

- **Nivel ($M absolutos): gana la v1.1 en todo el rango probado.**
  El error baja de ~3.85x (v1) a 2.50x / 1.75x / 1.15x (media
  geométrica) con fracción baja 30% / 45% / 60%. Es el arreglo
  estructural que los pesos solos no podían hacer.
- **Ratio entre días (forma): gana la v1** (1.22 vs 0.85–0.98 de la
  v1.1; observado 1.27). La v1.1 predice que el 4 dic se barrió
  igual o menos que el 3 dic, y fue al revés. Causa identificable:
  el OI se reconstruyó *durante* el 3 dic (posiciones nuevas y
  frágiles abiertas en plena caída, liquidadas el 4 dic); un modelo
  de foto pre-caída no las ve, y la ventana de 24h de la v1 las
  aproxima por accidente porque el volumen gigante del 3 dic domina
  su distribución de entradas del 4 dic. El decaimiento, el piso de
  ΔOI y el filtro de vivas de la v1.1, correctos en sí, retiran
  justo esa masa.
- **Proporción de longs: gana la v1** (97%/87% vs 99%/100%; obs
  78%/84%). Sin filtro la v1.1 mejora a 94%/91%: el filtro elimina
  los shorts preexistentes que ya murieron en los rebotes previos y
  deja casi ninguno para barrer ($2.7M/$1.2M predichos vs ~$62M/$36M
  implícitos en OKX). Los shorts liquidados esos días se abrieron
  durante las caídas; ninguna foto pre-caída los genera. Es el mismo
  límite estructural ya documentado en la calibración, amplificado.
- **El filtro de vivas aporta poco al nivel** ($300M vs $298M el
  3 dic; $271M vs $279M el 4 dic, al 45%): la renormalización
  redistribuye la masa muerta entre sobrevivientes. Su valor es de
  realismo (no contar posiciones muertas en el mapa en vivo), no de
  ajuste del backtest.

### Fracción baja elegida: 45% (con caveat in-sample)

El 60% ajusta mejor el nivel en estos 2 puntos (1.40x/0.94x), pero
elegirlo por eso es ajuste **in-sample**: los mismos 2 puntos que
miden son los que eligen. Además es frágil al supuesto de
participación OKX: si la participación real fuera 15% en vez de 10%,
el objetivo sube a $217.5M/$275M y el 60% subpredice (0.94x/0.63x),
mientras el 45% queda en 1.38x/0.98x; si fuera 8%, el 45% queda en
2.58x/1.85x. El 45% es el punto medio del rango probado, corta el
error de nivel a menos de la mitad sin comprometerse con el extremo,
y es un prior defendible (~mitad del OI en ≤3x es compatible con el
peso de market makers y basis trades en el OI de perps). La
comparación real **out-of-sample** será el próximo evento limpio de
liquidaciones, con ambas versiones congeladas de antemano.

## Corrida en vivo comparada (6 dic 2026, 02:03 UTC)

Mismo precio y OI para ambas: BTC $43,487 (CoinGecko), OI solo OKX
$1,357M desde esta VM (Binance 451, Bybit 403; Hyperliquid
intermitente: respondió en algunas corridas posteriores, ~$2,242M).

| | v1 | v1.1 |
|---|---|---|
| Arriba (shorts ±10%) | $439M | $56M |
| Abajo (longs ±10%) | $462M | $98M |
| Dirección | más abajo (ratio 1.05) | más abajo (ratio 1.75) |
| Bolsillo long mayor | $42,500 ($82.7M) | $40,000 ($20.9M) |
| Bolsillo short mayor | $45,000 ($74.7M) | $46,000 ($11.9M) |
| Masa dentro de ±10% | $901M (66% del OI) | $154M (11% del OI) |

Dónde discrepan y por qué:

- **Dirección: coinciden** (imán abajo). La señal de la v1.1 es más
  marcada en ratio, pero sobre montos mucho menores.
- **Montos: difieren ~5–8x.** La v1.1 pone 45% del OI en 1x–3x,
  cuyas liquidaciones quedan casi todas fuera de ±10%, y su ventana
  de 7 días incluye entradas pre-caída ya muertas o lejanas. La v1
  concentra dos tercios del OI dentro de ±10%. El backtest dice que
  la v1 sobrepredice el nivel ~3.8x, así que los montos de la v1.1
  están más cerca de la realidad, aunque probablemente aún altos
  (error residual ~1.5–2x al 45%).
- **Ubicación de bolsillos**: la v1 los pone pegados al precio
  (longs $41,500–42,500; shorts $44,000–45,000, entradas de 24h); la
  v1.1 más lejos (longs $39,500–41,000; shorts $45,500–46,500,
  sobrevivientes de menor apalancamiento y entradas más viejas).
- La v1 muestra longs *sobre* el precio ($43,500: $46.9M;
  $44,000: $30.9M): posiciones que ya habrían sido liquidadas. La
  v1.1 no, por el filtro de vivas.
- Referencia externa: Martin corrió la v1 en su PC (México) y le
  respondieron las 4 fuentes (OKX $1,343M, Binance $4,982M, Bybit
  $3,022M, Hyperliquid $2,223M; total $11,570M, BTC $43,311):
  arriba $3,738M vs abajo $3,964M, ratio 1.06, consistente con el
  1.05 de la v1 solo-OKX. La dirección no depende de la fuente.

## Gráfico mapa de calor (`grafico.py`)

Pedido extra de Martin: gráfico estilo Coinglass. `grafico.py`
genera un HTML autocontenido (canvas, solo librería estándar, sin
pip install; corre igual en Windows/macOS/Linux) y lo abre en el
navegador: precio en Y, tiempo en X (24 columnas horarias por
default, `--horas`), brillo morado→amarillo = intensidad estimada,
línea de precio encima, barras del mapa actual a la derecha (longs
abajo, shorts arriba), tooltip por celda y leyenda honesta en el
propio gráfico (modelo estimado, versión y ventana usadas, fuentes
de OI que respondieron, brillo relativo dentro del gráfico).

- Default `--version 11`: el gráfico muestra $M por banda y ahí la
  v1.1 es la más precisa en nivel. `--version 1` usa la lógica v1.
- Cada columna reconstruye el mapa de esa hora (velas 1H OKX + serie
  Rubik). La columna actual se calcula igual que la corrida en vivo
  de la versión (precio y OI total en vivo, las 4 fuentes en la PC
  de Martin); las históricas escalan ese OI según la serie Rubik
  (supuesto: participación por exchange constante en la ventana).
- Verificación (6 dic 2026, esta VM): HTML generado con datos
  reales, 24 columnas, línea de precio y bandas presentes. Columna
  actual vs corrida en vivo, espalda con espalda: v1.1 arriba
  $55.6M / abajo $96.5M en ambos (diferencia $0.02–0.03M); v1 arriba
  $385.4M / abajo $500.2M en ambos (diferencia $0.00M). Ojo: desde
  esta VM Hyperliquid responde de forma intermitente (timeout en
  algunas corridas), así que el OI total puede saltar entre corridas
  seguidas; en la PC de Martin respondieron las 4 fuentes.

## Veredicto

Con la evidencia disponible (2 días de backtest + corrida en vivo):

- **La v1.1 es más precisa en lo que el mapa entrega**: montos $M
  por banda y nivel total en riesgo (error ~1.5–2.1x vs ~3.8x).
  Es la recomendada por defecto para leer el mapa y el gráfico.
- **La v1 es mejor en forma relativa entre días y en proporción de
  longs**, por accidente de su ventana corta frente al flujo
  intradía. Si la pregunta es "¿hoy se barrería más o menos que
  ayer?", la v1 respondió mejor en este episodio.
- Ninguna domina todas las métricas y la elección de la fracción
  baja (45%) es in-sample. Mantener ambas corriendo en paralelo
  hasta el próximo evento es lo correcto; la v1 no se borró.

## Límites y qué falta para la comparación out-of-sample

1. **Dos puntos de backtest, ambos del mismo episodio** (caída
   continua 3–4 dic). Falta un evento independiente: otra caída (o
   un squeeze de shorts, que probaría el lado que hoy ninguna
   versión genera) con liquidaciones publicadas.
2. **Protocolo sugerido**: antes del próximo evento, congelar ambas
   versiones (sin tocar parámetros), guardar `mapa_hoy.json` y
   `mapa_hoy_v11.json` del estado pre-evento, y comparar el barrido
   predicho contra lo publicado. Recién ahí la fracción baja y el
   veredicto dejan de ser in-sample.
3. El objetivo sigue siendo mercado × 10% de participación OKX
   estimada; OKX borra sus liquidaciones ejecutadas a las ~24h, así
   que un objetivo directo exige capturarlas el mismo día del evento.
4. Solo OKX (y Hyperliquid intermitente) desde esta VM; desde la PC
   de Martin las 4 fuentes responden y los montos absolutos suben
   ~8.5x. Las comparaciones de nivel de este reporte son solo-OKX.
5. Supuestos que quedan: entradas y apalancamiento independientes,
   LONG_SHORT 0.50 fijo, reparto 25/35/40 dentro de la fracción
   baja, vida media de decaimiento 72h sin calibrar, f(ΔOI) con
   parámetros a criterio. Cada uno es un candidato a sensibilidad
   futura, no a ajuste silencioso.
