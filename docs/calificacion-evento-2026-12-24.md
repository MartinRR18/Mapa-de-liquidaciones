# Calificación etapa 1 — barrido alcista 23→24 dic 2026

Calificado el 24 dic 2026 en la revisión de cierre, con el protocolo
del 17 dic (`docs/protocolo-calificacion-2026-12-17.md`): escala
principal = liquidaciones BTC que OKX realmente reportó en CoinGlass;
escala histórica 11.6% solo como segundo conteo para comparar con los
eventos del 14–16 dic. Nivel y dirección por separado. Sin declarar
ganadora con un solo evento y sin cambiar el default v1.2. La etapa 2
(recalibrar con toda la historia) va aparte, en
`docs/post-ajuste-2026-12-24.md`; no se mezclan los dos números.
Modelo estimado, no órdenes reales.

En palabras simples: un **short** es una posición que gana si el
precio baja; si el precio sube fuerte, la casa de cambio la cierra a
la fuerza (**liquidación**) y eso empuja el precio más arriba
(**squeeze**). Un **long** gana si el precio sube. Calificar es
comparar lo que la foto congelada estimó que se liquidaría en las
zonas barridas contra lo que de verdad se liquidó.

## El evento

- Foto/congelamiento: 23 dic 20:00 hora de Ciudad de México, BTC
  **$47,086** (v1–v1.2) / **$47,051** (v1.3–v1.4, generadas segundos
  después), seis versiones
  (`datos/snapshots/mapa_snapshot_2026-12-23_2000_v*.json`), OKX +
  Hyperliquid, interés abierto (OI, total de contratos abiertos)
  ~$3,833M. Fracción OKX de la foto: **0.400** (se usa para bajar lo
  predicho, que suma dos casas, a escala de una sola, OKX).
  Parámetros vigentes fechados 2026-12-22 (estado amortiguado).
- Ventana: 23 dic 20:00 → 24 dic 20:00 hora de Ciudad de México.
- El detector avisó el 24 dic 07:11 con extremo $48,754 (barrido
  $1,668, sobre el umbral de $1,500), pero ese **no** fue el extremo
  final: el precio siguió subiendo. Extremo final en velas de 15
  minutos de OKX (BTC-USDT-SWAP, 96 velas de la ventana): máximo
  **$49,970 en la vela de las 10:15 del 24 dic**; mínimo $46,981 a
  las 23:30 del 23 dic (−$105, no barrido). Barrido alcista final:
  **+$2,884** desde $47,086, evento limpio. El salto grande fue en
  las velas de 08:45–09:00 ($48,461 → máximo $49,899); después bajó
  hasta ~$48,200 a las 14:00 y volvió a subir, cerrando la ventana
  en ~$49,524 (vela 19:45).
- Bandas barridas: shorts en bandas de $500 de **$47,500 a $49,500**
  (se excluye la banda $47,000 que contiene el precio de la foto y
  se incluye la banda parcial del extremo, $49,500). A diferencia
  del squeeze 21→22 dic, el extremo quedó dentro del alcance de la
  foto (+10% ≈ $51,800), así que no hay banda faltante.
- Independencia: no es ventana seguida del squeeze 21→22 dic (hubo
  la ventana 22→23 dic en medio y el precio volvió a $47,086 en la
  foto), así que entra como evento independiente con peso 1.0 en
  etapa 2, aunque es el segundo barrido alcista en tres días.

## Predicho (foto congelada, normalizado a escala OKX ×0.400)

| Versión | Crudo (OKX+HL) | Escala OKX |
|---|---|---|
| v1 | $985.3M | $394.5M |
| v1.1 | $177.4M | $71.0M |
| v1.2 | $119.7M | $47.9M |
| v1.3 | $77.6M | $31.1M |
| v1.3.1 | $74.6M | $29.9M |
| v1.4 | $77.1M | $30.9M |

## Real (CoinGlass, captura 20:08–20:09 hora de Ciudad de México)

Lectura en vivo de coinglass.com/liquidations, página actualizada
20:08:26, unos **8–9 minutos después del cierre**; las ventanas son
móviles a la hora de lectura. Las secciones de la página actualizan
a distinto ritmo: el ranking por moneda mostraba shorts BTC 24h
$135.19M contra $135.58M de la sección por exchange; se califica con
la sección por exchange, que es la que trae el desglose OKX.

- **24 h, solo BTC: shorts $135.58M**, longs $43.81M (total $179.39M,
  75.6% shorts). **OKX: shorts $4.29M** (3.2% de los shorts BTC;
  longs $3.62M; total $7.91M). Equivalente histórico al 11.6%:
  **$15.73M**.
- **4 h, solo BTC: shorts $14.90M**, longs $1.77M (total $16.67M,
  cifras abreviadas de la página). OKX 4 h: shorts $0.91M, longs
  $0.36M (total $1.28M). La ventana de 4 h (16:09–20:09) no cubre el
  salto de la mañana (08:45–10:15), solo la segunda subida de la
  tarde; se reporta aparte y sus factores no son comparables con el
  de 24 h.
- Todo-cripto 24 h: $382.54M (longs $110.75M, shorts $271.79M);
  4 h: $29.30M (longs $5.01M, shorts $24.28M). 67,084 traders
  liquidados en 24 h según la página.
- Desglose BTC 24 h por exchange (total / longs / shorts): Binance
  $62.09M ($18.21M / $43.88M), Hyperliquid $47.75M ($6.69M /
  $41.06M), Bybit $22.71M ($5.71M / $17.00M), Gate $15.78M ($3.41M /
  $12.38M), Bitget $8.81M ($1.81M / $7.00M), **OKX $7.91M ($3.62M /
  $4.29M)**, HTX $7.75M ($3.88M / $3.88M), Aster $5.79M ($0.22M /
  $5.56M), Lighter $0.69M, Bitfinex $0.09M.
- Desglose BTC 4 h por exchange (total / longs / shorts, abreviado):
  Binance $6.69M ($0.85M / $5.84M), Hyperliquid $2.80M ($0.04M /
  $2.76M), Bybit $1.91M ($0.25M / $1.66M), Gate $1.87M ($0.08M /
  $1.79M), Bitget $1.61M ($0.02M / $1.58M), **OKX $1.28M ($0.36M /
  $0.91M)**, HTX $0.28M, Aster $0.13M, Lighter $0.09M, Bitfinex $0.

La parte real de OKX en los shorts BTC (3.2%) volvió a quedar muy por
debajo del 11.6% histórico, igual que en los eventos anteriores
(3.4–4.8%). Por eso el factor principal sale 3.67x mayor que el
histórico para todas las versiones; el orden entre versiones no
cambia con la escala.

## Nivel (cuánto): factor = predicho / real

Un factor de 1.00x sería perfecto; 6.97x significa que la versión
predijo 6.97 veces lo que de verdad se liquidó en OKX.

| Versión | Predicho OKX | Factor principal (vs OKX real $4.29M) | Factor histórico 11.6% (vs $15.73M) |
|---|---|---|---|
| v1 | $394.5M | **91.99x** | 25.08x |
| v1.1 | $71.0M | **16.57x** | 4.52x |
| v1.2 | $47.9M | **11.18x** | 3.05x |
| v1.3 | $31.1M | **7.25x** | 1.98x |
| v1.3.1 | $29.9M | **6.97x** | 1.90x |
| v1.4 | $30.9M | **7.20x** | 1.96x |

Todas sobrepredicen, y por mucho en la escala principal. La más
cercana a 1 en este evento fue **v1.3.1**, seguida de v1.4 y v1.3,
prácticamente empatadas (6.97–7.25x principal; 1.90–1.98x histórico).
Contra su madre en este evento: v1.2 mejora a v1.1, v1.3 mejora a
v1.2, v1.3.1 mejora a v1.3 y v1.4 mejora a v1.3 (pero queda detrás
de v1.3.1). Ninguna empeoró contra su madre. Aun así, **no se declara
ganadora ni cambia el default v1.2**: es un solo evento y la regla de
aceptación de Martin pide mejorar la media geométrica (el promedio
multiplicativo del error entre eventos) contando todos los eventos,
sin empeorar ninguno más de 25% y con parámetros estables dejando un
evento fuera por turno. Eso se ve en etapa 2, aparte.

Nivel con ventana 4 h (vs OKX shorts $0.91M): v1 431.3x, v1.1 77.7x,
v1.2 52.4x, v1.3 34.0x, v1.3.1 32.7x, v1.4 33.8x. No comparables:
la ventana corta no cubre el salto de la mañana.

## Dirección (hacia dónde, separada del nivel)

Neto de la foto (arriba = shorts estimados sobre el precio, abajo =
longs estimados bajo el precio, ventana ±10%; dentro de ±10% se dice
"sin llamada clara"):

- v1: $1,206M arriba vs $1,554M abajo → llamada hacia abajo ✗
  (28.8% más abajo)
- v1.1: $263M vs $382M → llamada hacia abajo ✗ (45.6% más abajo)
- v1.2: $177M vs $267M → llamada hacia abajo ✗ (50.5% más abajo)
- v1.3: $127M vs $218M → llamada hacia abajo ✗ (71.4% más abajo)
- v1.3.1: $122M vs $224M → llamada hacia abajo ✗ (83.3% más abajo)
- v1.4: $126M vs $217M → llamada hacia abajo ✗ (72.1% más abajo)

El barrido fue hacia **arriba** y **las seis versiones cargaban
hacia abajo**, la contraria, y esta vez ni siquiera hubo "sin llamada
clara": es el segundo barrido alcista seguido que ninguna versión
llama (en el 21→22 dic tres no llamaron y tres cargaron abajo). En
nivel v1.3.1 fue la mejor y en dirección la más cargada al lado
equivocado; por eso nivel y dirección se reportan separados. El mapa
marca combustible, no dirección.

## Qué cambió durante la ventana de 24 h (colector horario)

Filas del colector (`datos/historicos/snapshots.jsonl`) de cada hora.
BingX excluido por serie sospechosa. Hyperliquid faltó en la fila de
las 10:00 (lectura incompleta), así que no entra en esa comparación.

| Momento (hora CDMX) | BTC | OI OKX en BTC | Ratio largos/cortos OKX | Cuentas long Bitget |
|---|---|---|---|---|
| 23 dic 20:00 (foto) | $47,086 | 32,594 BTC | 2.38 | 74.2% |
| 24 dic 07:00 (antes del aviso) | $48,474 | 33,865 BTC (+3.9%) | 1.94 | 72.0% |
| 24 dic 09:00 (salto) | $49,052 | 34,219 BTC (+5.0%) | 1.84 | 71.1% |
| 24 dic 12:00 (después del pico) | $49,530 | 34,898 BTC (+7.1%) | 1.50 | 68.5% |
| 24 dic 16:00 (bajada de la tarde) | $48,559 | 33,476 BTC (+2.7%) | 1.61 | 68.7% |
| 24 dic 20:00 (cierre) | $49,507 | 33,689 BTC (+3.4%) | 1.65 | 69.0% |

Lectura: no hubo vaciado neto de posiciones, al contrario: el
interés abierto de OKX en BTC **subió** durante la subida (+5.0% a
las 09:00, +7.1% a las 12:00) y cerró +3.4% sobre la foto; en
Hyperliquid también subió ($2,299M → $2,391M foto→cierre). Las
posiciones liquidadas o cerradas fueron reemplazadas y superadas por
posiciones nuevas abiertas durante el movimiento, que la foto no
contaba. El ratio largos/cortos de OKX bajó de 2.38 a 1.65 y las
cuentas long de Bitget de 74.2% a 69.0%: después del barrido las
cuentas quedaron menos cargadas a long que en la foto. Como en los
eventos anteriores, parte del error de nivel es que la foto envejece
durante la ventana — posiciones que la foto contaba como liquidables
se cerraron, agregaron margen o fueron reemplazadas — y no solo
parámetros. Aun con posiciones nuevas inflando lo real, todas las
versiones sobrepredijeron.

## Salvedades

- Captura CoinGlass 8–9 minutos después del cierre; las ventanas son
  móviles y las secciones de la página difieren un poco entre sí
  (shorts BTC 24h $135.19M en ranking vs $135.58M por exchange). Se
  calificó con la sección por exchange.
- Posiciones abiertas durante el propio movimiento también se
  liquidan y no estaban en la foto (infla lo real; aun así todas
  sobrepredijeron). También se liquidaron $43.81M de longs en las
  bajadas desde los picos; no entran en el lado calificado.
- Desde esta máquina Binance y Bybit no responden; la foto es
  OKX+Hyperliquid y por eso se normaliza a escala OKX.
- Sigue abierta la pregunta de si OKX subreporta liquidaciones o su
  participación real es así de baja (3.2% de los shorts hoy, la más
  baja registrada en estos eventos).

## Fuentes

- Fotos y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-23_2000_v*.json`,
  `docs/protocolo-calificacion-2026-12-17.md`).
- Extremo: API pública de velas de 15 minutos de OKX
  (BTC-USDT-SWAP), 96 velas de la ventana (máximo $49,970 vela
  10:15, mínimo $46,981 vela 23:30, hora de Ciudad de México).
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura
  en vivo 24 dic 20:08–20:09 hora de Ciudad de México (BTC shorts
  24 h $135.58M, OKX shorts $4.29M; desglose completo arriba).
- Colector horario: `datos/historicos/snapshots.jsonl`.
