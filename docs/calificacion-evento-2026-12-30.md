# Calificación etapa 1 — barrido alcista 29→30 dic 2026

Calificado el 30 dic 2026 en la revisión de cierre, con el protocolo
del 17 dic (`docs/protocolo-calificacion-2026-12-17.md`): escala
principal = liquidaciones BTC que OKX realmente reportó en CoinGlass;
escala histórica 11.6% solo como segundo conteo para comparar con los
eventos del 14–16 dic. Nivel y dirección por separado. Sin declarar
ganadora con un solo evento y sin cambiar el default v1.2. La etapa 2
(recalibrar con toda la historia) va aparte, en
`docs/post-ajuste-2026-12-30.md`; no se mezclan los dos números.
Modelo estimado, no órdenes reales.

En palabras simples: un **short** es una posición que gana si el
precio baja; si el precio sube fuerte, la casa de cambio la cierra a
la fuerza (**liquidación**) y eso empuja el precio más arriba
(**squeeze**). Un **long** gana si el precio sube. Calificar es
comparar lo que la foto congelada estimó que se liquidaría en las
zonas barridas contra lo que de verdad se liquidó.

## El evento

- Foto/congelamiento: 29 dic 20:00 hora de Ciudad de México, BTC
  **$48,174**, seis versiones
  (`datos/snapshots/mapa_snapshot_2026-12-29_2000_v*.json`).
  Parámetros vigentes fechados 2026-12-22 (estado amortiguado).
  Ojo con la mezcla de casas: v1, v1.1, v1.2, v1.3 y v1.4 salieron
  **solo con OKX** (interés abierto, OI = total de contratos
  abiertos, $1,617M); v1.3.1 salió con OKX + Hyperliquid
  ($4,285M, fracción OKX **0.377**). Por eso cada versión se baja a
  escala OKX con su propia fracción: las cinco OKX-only quedan tal
  cual (×1.0) y v1.3.1 se multiplica por 0.377.
- Ventana: 29 dic 20:00 → 30 dic 20:00 hora de Ciudad de México.
- El detector avisó el 30 dic ~16:11 con extremo $50,000 (barrido
  $1,826, sobre el umbral de $1,500), pero ese **no** fue el extremo
  final: el precio siguió subiendo en la tarde. Extremo final en
  velas de 15 minutos de OKX (BTC-USDT-SWAP, 96 velas de la ventana):
  máximo **$51,724.4 en la vela de las 19:00 del 30 dic**; mínimo
  $47,660.3 a las 22:00 del 29 dic (−$514, no barrido). Barrido
  alcista final: **+$3,550** desde $48,174, evento limpio. La ventana
  cerró en ~$50,838 (vela 19:45).
- Bandas barridas: shorts en bandas de $500 de **$48,500 a $51,500**
  (se excluye la banda $48,000 que contiene el precio de la foto y
  se incluye la banda parcial del extremo, $51,500). El extremo
  quedó dentro del alcance de la foto (+10% ≈ $52,991). En v1 la
  banda $51,500 no trae masa (foto dispersa), así que aporta $0.
- Independencia: el último evento limpio calificado fue el 23→24
  dic; hubo varias ventanas sin barrido limpio en medio, así que
  entra como evento independiente con peso 1.0 en etapa 2.

## Predicho (foto congelada, normalizado a escala OKX)

| Versión | Crudo (foto) | Escala OKX |
|---|---|---|
| v1 | $541.9M | $541.9M (×1.0) |
| v1.1 | $147.7M | $147.7M (×1.0) |
| v1.2 | $103.9M | $103.9M (×1.0) |
| v1.3 | $80.9M | $80.9M (×1.0) |
| v1.3.1 | $207.4M | $78.3M (×0.377) |
| v1.4 | $80.4M | $80.4M (×1.0) |

## Real (CoinGlass, captura ~20:07–20:08 hora de Ciudad de México)

Lectura en vivo de coinglass.com/liquidations unos **7–8 minutos
después del cierre**; las ventanas son móviles a la hora de lectura
y las cifras de la sección por exchange vienen abreviadas. La tabla
por activo mostraba shorts BTC 24h $350.01M sin abreviar contra
$351.30M de la sección por exchange; se califica con la sección por
exchange, que es la que trae el desglose OKX.

- **24 h, solo BTC: shorts $351.30M**, longs $74.90M (total
  $426.20M, 82.4% shorts). **OKX: shorts $8.26M** (2.4% de los
  shorts BTC; longs $3.00M; total $11.26M). Equivalente histórico
  al 11.6%: **$40.75M**.
- **4 h, solo BTC: shorts $305.31M**, longs $48.41M (total
  $353.72M, 86.3% shorts). OKX 4 h: shorts $4.62M, longs $0.99M
  (total $5.61M). La ventana de 4 h (~16:08–20:08) sí cubre casi
  todo el barrido de la tarde (el cruce de $50,000 fue en la vela
  de las 16:00), pero sus factores no son comparables con el de
  24 h porque lo predicho es de la ventana completa.
- Todo-cripto 24 h: $775.84M (longs $173.75M, shorts $602.09M);
  4 h: $525.49M (longs $63.20M, shorts $462.29M). 123,618 traders
  liquidados en 24 h según la página; orden mayor: Gate BTC_USDT
  $39.54M.
- Desglose BTC 24 h por exchange (total / longs / shorts): Gate
  $103.13M ($2.25M / $100.89M), Binance $101.92M ($9.46M /
  $92.46M), HTX $88.83M ($44.33M / $44.50M), Hyperliquid $81.22M
  ($11.04M / $70.18M), Bybit $28.63M ($3.16M / $25.47M), **OKX
  $11.26M ($3.00M / $8.26M)**, Bitget $6.23M ($0.74M / $5.49M),
  Lighter $3.49M, Aster $1.39M, Bitfinex $0.10M.
- Desglose BTC 4 h por exchange (total / longs / shorts): Gate
  $97.68M ($0.80M / $96.88M), HTX $86.76M ($43.35M / $43.41M),
  Binance $76.30M ($1.43M / $74.87M), Hyperliquid $59.28M ($0.93M /
  $58.36M), Bybit $21.90M ($0.73M / $21.17M), **OKX $5.61M
  ($0.99M / $4.62M)**, Bitget $4.27M, Lighter $1.45M, Aster
  $0.37M, Bitfinex $0.10M.

La parte que CoinGlass atribuye a OKX en los shorts BTC (2.4%)
volvió a quedar muy por debajo del 11.6% histórico, la más baja de
estos eventos (antes 3.2–4.8%). Por eso el factor principal sale
4.93x mayor que el histórico para todas las versiones; el orden
entre versiones no cambia con la escala.

### Discrepancia entre fuentes (nueva, importante)

Desde el 29 dic en la noche corre un recolector directo del feed
público de liquidaciones de OKX
(`datos/liquidaciones_okx_btc.jsonl`, sin duplicados). En la misma
ventana 20:00→20:00 sumó **shorts BTC $39.86M** (2,757 eventos) y
longs $6.86M — es decir, **4.8x lo que CoinGlass atribuye a OKX**
($8.26M) y muy cerca del equivalente histórico 11.6% ($40.75M).
En 4 h al cierre: shorts $30.93M contra $4.62M de CoinGlass.
OKX declara que su feed público no representa el total (es un
piso), así que el total real de OKX sería **al menos** eso, no
menos. Esto sugiere que CoinGlass subcuenta fuerte las
liquidaciones de OKX (o las clasifica de otra forma), y que la
escala principal del protocolo —que desde el 17 dic usa el OKX de
CoinGlass— puede estar castigando el nivel unas 5 veces de más.
**No se cambió la vara en esta calificación**: se calificó con el
protocolo vigente y la discrepancia queda registrada para que
Martin decida si el protocolo se ajusta hacia adelante (nunca
retroactivo). Como referencia, contra el feed directo de OKX
($39.86M) los factores serían: v1 13.60x, v1.1 3.71x, v1.2 2.61x,
v1.3 2.03x, v1.3.1 1.96x, v1.4 2.02x — prácticamente los mismos
que la escala histórica 11.6%.

## Nivel (cuánto): factor = predicho / real

Un factor de 1.00x sería perfecto; 9.48x significa que la versión
predijo 9.48 veces lo que CoinGlass atribuye a OKX.

| Versión | Predicho OKX | Factor principal (vs OKX CoinGlass $8.26M) | Factor histórico 11.6% (vs $40.75M) |
|---|---|---|---|
| v1 | $541.9M | **65.60x** | 13.30x |
| v1.1 | $147.7M | **17.88x** | 3.62x |
| v1.2 | $103.9M | **12.58x** | 2.55x |
| v1.3 | $80.9M | **9.79x** | 1.98x |
| v1.3.1 | $78.3M | **9.48x** | 1.92x |
| v1.4 | $80.4M | **9.74x** | 1.97x |

Todas sobrepredicen en ambas escalas. La más cercana a 1 en este
evento fue **v1.3.1**, seguida de v1.4 y v1.3, prácticamente
empatadas (9.48–9.79x principal; 1.92–1.98x histórico) — el mismo
orden y casi los mismos factores históricos que en el 23→24 dic.
Contra su madre en este evento: v1.2 mejora a v1.1, v1.3 mejora a
v1.2, v1.3.1 mejora a v1.3 y v1.4 mejora a v1.3 (pero queda detrás
de v1.3.1). Ninguna empeoró contra su madre. Aun así, **no se
declara ganadora ni cambia el default v1.2**: es un solo evento y
la regla de aceptación de Martin pide mejorar la media geométrica
(el promedio multiplicativo del error entre eventos) contando
todos los eventos, sin empeorar ninguno más de 25% y con
parámetros estables dejando un evento fuera por turno. Eso se ve
en etapa 2, aparte.

Nivel con ventana 4 h (vs OKX CoinGlass shorts $4.62M): v1
117.29x, v1.1 31.97x, v1.2 22.49x, v1.3 17.50x, v1.3.1 16.94x,
v1.4 17.41x. No comparables con 24 h: lo predicho cubre la
ventana completa.

## Dirección (hacia dónde, separada del nivel)

Neto de la foto (arriba = shorts estimados sobre el precio, abajo =
longs estimados bajo el precio, ventana ±10%; dentro de ±10% se
dice "sin llamada clara"):

- v1: $613.7M arriba vs $666.4M abajo → sin llamada clara (8.6%
  más abajo)
- v1.1: $174.3M vs $190.3M → sin llamada clara (9.2% más abajo)
- v1.2: $122.6M vs $132.9M → sin llamada clara (8.4% más abajo)
- v1.3: $97.5M vs $120.2M → llamada hacia abajo ✗ (23.3% más
  abajo)
- v1.3.1: $250.0M vs $324.5M → llamada hacia abajo ✗ (29.8% más
  abajo)
- v1.4: $97.0M vs $119.5M → llamada hacia abajo ✗ (23.2% más
  abajo)

El barrido fue hacia **arriba** y **ninguna versión lo llamó**:
tres sin llamada clara (v1, v1.1, v1.2, cargadas levemente abajo)
y tres cargadas hacia abajo, la contraria. Es el tercer barrido
alcista limpio seguido que ninguna versión llama hacia arriba
(21→22, 23→24 y este). En nivel v1.3.1 fue la mejor y en dirección
la más cargada al lado equivocado; por eso nivel y dirección se
reportan separados. El mapa marca combustible, no dirección.

## Qué cambió durante la ventana de 24 h (colector horario)

Filas del colector (`datos/historicos/snapshots.jsonl`) de cada
hora. BingX excluido por serie sospechosa. Hyperliquid faltó en
las filas de la noche del 29 dic (lectura incompleta).

| Momento (hora CDMX) | BTC | OI OKX | Ratio largos/cortos OKX | Cuentas long Bitget |
|---|---|---|---|---|
| 29 dic 20:00 (foto) | $48,174 | $1,617M | 2.08 | 70.1% |
| 30 dic 12:00 (antes, lateral) | $48,365 | $1,604M (−0.8%) | 1.86 | 68.8% |
| 30 dic 15:00 (antes del barrido) | $48,250 | $1,587M (−1.9%) | 1.92 | 69.0% |
| 30 dic 16:00 (cruce $50,000) | $48,825 | $1,597M (−1.3%) | 1.92 | 69.0% |
| 30 dic 18:00 (subida) | $49,941 | $1,607M (−0.6%) | 1.76 | 69.3% |
| 30 dic 19:00 (pico $51,724) | $50,987 | $1,658M (+2.5%) | 1.68 | 68.6% |
| 30 dic 20:00 (cierre) | $50,819 | $1,706M (+5.5%) | 1.58 | 68.8% |

Lectura: el interés abierto de OKX estuvo casi plano o levemente
abajo hasta las 18:00 y **subió al final** (+5.5% foto→cierre,
+7.5% desde las 15:00); en Hyperliquid también subió en la tarde
($2,705M a las 16:00 → $2,743M al cierre). No hubo vaciado neto:
las posiciones liquidadas fueron reemplazadas y superadas por
posiciones nuevas abiertas durante el movimiento, que la foto no
contaba. El ratio largos/cortos de OKX bajó de 2.08 a 1.58 y las
cuentas long de Bitget de 70.1% a 68.8%: después del barrido las
cuentas quedaron menos cargadas a long que en la foto. Como en los
eventos anteriores, parte del error de nivel es que la foto
envejece durante la ventana — posiciones que la foto contaba como
liquidables se cerraron, agregaron margen o fueron reemplazadas —
y no solo parámetros. Aun con posiciones nuevas inflando lo real,
todas las versiones sobrepredijeron en ambas escalas.

## Salvedades

- Captura CoinGlass 7–8 minutos después del cierre; las ventanas
  son móviles, las cifras por exchange vienen abreviadas y las
  secciones difieren un poco entre sí (shorts BTC 24h $350.01M en
  tabla por activo vs $351.30M por exchange). Se calificó con la
  sección por exchange.
- Discrepancia CoinGlass vs feed directo de OKX (ver arriba): el
  protocolo vigente manda calificar con el OKX de CoinGlass, pero
  el feed directo sugiere que esa cifra subcuenta ~5x. Queda como
  decisión de Martin si la escala principal cambia hacia adelante.
- Posiciones abiertas durante el propio movimiento también se
  liquidan y no estaban en la foto (infla lo real; aun así todas
  sobrepredijeron). También se liquidaron $74.90M de longs en las
  bajadas; no entran en el lado calificado.
- Desde esta máquina Binance y Bybit no responden; la foto fue
  OKX-only en cinco versiones y OKX+Hyperliquid en v1.3.1, y por
  eso se normaliza a escala OKX con la fracción de cada foto.

## Fuentes

- Fotos y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-29_2000_v*.json`,
  `docs/protocolo-calificacion-2026-12-17.md`).
- Extremo: API pública de velas de 15 minutos de OKX
  (BTC-USDT-SWAP), 96 velas de la ventana (máximo $51,724.4 vela
  19:00, mínimo $47,660.3 vela 22:00, hora de Ciudad de México).
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura
  en vivo 30 dic ~20:07–20:08 hora de Ciudad de México (BTC shorts
  24 h $351.30M, OKX shorts $8.26M; desglose completo arriba).
- Feed directo OKX: `datos/liquidaciones_okx_btc.jsonl` (shorts
  $39.86M en la ventana, sin duplicados).
- Colector horario: `datos/historicos/snapshots.jsonl`.
