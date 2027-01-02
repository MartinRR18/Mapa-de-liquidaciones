# Calificación etapa 1 — barrido bajista 31 dic 2026 → 1 ene 2027

Calificado el 1 ene 2027 en la revisión de cierre, con la enmienda
aprobada por Martin ese mismo día
(`docs/protocolo-calificacion-2027-01-01-escala-okx-directa.md` sobre
`docs/protocolo-calificacion-2026-12-17.md`, sin retroactividad; el
evento 30→31 dic quedó con la vara anterior): **escala principal =
suma del feed directo público de OKX** (BTC-USDT-SWAP, lado barrido,
ventana 20:00→20:00 hora de Ciudad de México, desde
`datos/liquidaciones_okx_btc.jsonl` deduplicado; es un **piso**, no el
total). CoinGlass se capturó solo como referencia del mercado
completo, y el 11.6% histórico va como segundo conteo. Nivel y
dirección por separado. Sin declarar ganadora con un solo evento y sin
cambiar el default v1.2. La etapa 2 (recalibrar con toda la historia)
va aparte, en `docs/post-ajuste-2027-01-01.md`; no se mezclan los dos
números ni las escalas en una misma media geométrica. Modelo
estimado, no órdenes reales.

En palabras simples: un **long** es una posición que gana si el precio
sube; si el precio baja fuerte, la casa de cambio la cierra a la
fuerza (**liquidación**) y eso empuja el precio más abajo. Un
**short** gana si el precio baja. Calificar es comparar lo que la foto
congelada estimó que se liquidaría en las zonas barridas contra lo que
de verdad se liquidó. Un **piso** es un mínimo verificado: OKX declara
que su feed público no trae todas las liquidaciones, así que el total
real de OKX es al menos lo que suma el feed.

## El evento

- Foto/congelamiento: 31 dic 20:00 hora de Ciudad de México, BTC
  **$49,163**, seis versiones
  (`datos/snapshots/mapa_snapshot_2026-12-31_2000_v*.json`).
  Parámetros vigentes fechados 2026-12-22 (estado amortiguado). Las
  seis versiones salieron con **OKX + Hyperliquid** (interés abierto,
  OI = total de contratos abiertos, ~$4,393M; fracción OKX **~0.379**
  en todas). Por eso cada versión se baja a escala OKX multiplicando
  por su fracción ~0.379.
- Ventana: 31 dic 20:00 → 1 ene 20:00 hora de Ciudad de México.
- El detector había avisado con extremo preliminar **$47,650**
  (barrido −$1,513, apenas sobre el umbral de $1,500). El extremo
  final, verificado en velas de 15 minutos de OKX (BTC-USDT-SWAP, 96
  velas de la ventana), fue más profundo: mínimo **$46,367 en la vela
  de las 18:15 del 1 ene**; máximo $49,643.5 a las 05:00 (+$480, no
  barrido). Barrido bajista final: **−$2,796** desde $49,163, evento
  limpio. La ventana cerró en ~$47,172 (vela 19:45; colector 20:00:
  $47,133). La caída principal fue en la tarde: $48,837 a las 15:00 →
  $47,650 (vela 15:15) → $46,367 (18:15).
- Bandas barridas: longs en bandas de $500 de **$46,000 a $48,500**
  (se excluye la banda $49,000 que contiene el precio de la foto y se
  incluye la banda parcial del extremo, $46,000). El extremo quedó
  dentro del alcance de la foto (−10% ≈ $44,247). Ojo: con el extremo
  preliminar de $47,650 las bandas habrían sido solo $47,500–$48,500;
  el extremo final agrega tres bandas más ($46,000, $46,500, $47,000),
  que es donde la foto concentraba mucha masa estimada.
- Independencia: es la segunda ventana seguida con barrido bajista
  (30→31 dic también fue hacia abajo), así que hay que decirlo. No se
  marca continuación del mismo desapalancamiento porque entre ambos
  el precio se estabilizó más de un día cerca de $49,000–$49,600
  (subió hasta $49,643, arriba de la foto) y el interés abierto de
  OKX **se reconstruyó** +4.6% hasta la mañana del 1 ene (ver «qué
  cambió»): la cascada de la tarde liquidó en buena parte posiciones
  nuevas o reabiertas, no solo el resto del episodio de ayer. Entra
  como evento independiente con peso 1.0 en etapa 2, con esta salvedad
  registrada: si se leyera como continuación, su peso como evidencia
  nueva sería menor.

## Predicho (foto congelada, normalizado a escala OKX)

| Versión | Crudo (foto) | Escala OKX |
|---|---|---|
| v1 | $1,092.95M | $414.58M (×0.379) |
| v1.1 | $393.00M | $149.07M (×0.379) |
| v1.2 | $273.82M | $103.87M (×0.379) |
| v1.3 | $251.03M | $95.22M (×0.379) |
| v1.3.1 | $255.33M | $96.87M (×0.379) |
| v1.4 | $249.47M | $94.64M (×0.379) |

## Real principal: feed directo de OKX (piso)

Suma deduplicada de `datos/liquidaciones_okx_btc.jsonl` en la ventana
20:00→20:00: **longs BTC $33.99M** (2,701 eventos; $14.63M solo en la
hora de las 15:00 y $8.62M en la de las 18:00, las horas de la
cascada) y shorts $4.99M (561 eventos deduplicados). Es un **piso**:
el total real de OKX es al menos eso.

Cobertura: el respaldo horario silencioso corrió bien todas las horas
de la ventana salvo la pasada de las 19:01 del 1 ene (HTTP 403 de
OKX), recuperada en la pasada de las 20:00, y el tablero siguió
escribiendo eventos hasta las 19:51. No se detectó hueco de cobertura
en la ventana, así que el piso no se declara parcial; sigue siendo
piso por diseño del feed, no por hueco nuestro. Las horas sin eventos
registrados (20:00 del 31 dic, 01:00, 02:00 y 04:00 del 1 ene)
fueron horas de precio lateral o subiendo, con pasadas del respaldo
exitosas.

## Referencia: CoinGlass (captura ~20:08–20:09 hora de Ciudad de México)

Lectura en vivo de coinglass.com/liquidations unos **8–9 minutos
después del cierre** (la página marcó actualización 20:09:01 hora de
Ciudad de México); las ventanas son móviles a la hora de lectura.
CoinGlass ya **no** es la escala principal; va como referencia del
mercado completo.

- **24 h, solo BTC: longs $227.31M** ($227,314,213), shorts $20.59M
  (total ~$247.90M, 91.7% longs). **OKX según CoinGlass: longs
  $8.73M** ($8,725,268; 3.84% de los longs BTC; shorts $1.58M; total
  $10.31M). Equivalente histórico al 11.6%: **$26.37M**.
- **4 h, solo BTC: longs $97.52M**, shorts $6.60M (total $104.12M,
  93.7% longs). OKX 4 h: longs $4.08M, shorts $1.09M (total $5.18M).
  La ventana de 4 h (~16:08–20:08) sí cubre la parte más fuerte de la
  cascada (el mínimo fue 18:15), pero no el arranque de las
  14:45–15:30 ni la caída de la mañana; sus cifras no se comparan
  contra lo predicho de la ventana completa.
- Todo-cripto 24 h: $465.24M (longs $399.04M, shorts $66.20M); 4 h:
  $208.28M (longs $191.34M, shorts $16.93M). 92,532 traders
  liquidados en 24 h; orden mayor: Hyperliquid BTC-USD long $11.16M.
- Desglose BTC 24 h por exchange (total / longs / shorts):
  Hyperliquid $86.90M ($86.45M / $0.44M), Binance $78.82M ($72.32M /
  $6.50M), Bybit $29.13M ($26.72M / $2.40M), HTX $16.20M ($8.12M /
  $8.08M), Gate $15.69M ($14.73M / $0.96M), **OKX $10.31M ($8.73M /
  $1.58M)**, Bitget $4.77M ($4.32M / $0.45M), Lighter $4.76M ($4.74M /
  $0.02M), Aster $1.32M, Bitfinex ~$0.
- Desglose BTC 4 h por exchange (total / longs / shorts):
  Hyperliquid $48.32M ($47.93M / $0.39M), Binance $24.97M ($22.51M /
  $2.46M), Bybit $10.81M ($9.92M / $0.89M), Gate $6.14M ($5.68M /
  $0.46M), **OKX $5.18M ($4.08M / $1.09M)**, Lighter $4.29M, HTX
  $2.34M, Bitget $1.69M, Aster $0.38M, Bitfinex ~$0.

La discrepancia de fuentes se repitió por tercer evento seguido: el
feed directo de OKX sumó longs $33.99M, es decir **3.9x lo que
CoinGlass atribuye a OKX** ($8.73M) y 1.29x el equivalente histórico
11.6% ($26.37M). Como el feed directo es un piso, el total real de
OKX es al menos $33.99M; CoinGlass sigue subcontando a OKX (o
clasificándolo de otra forma). Por eso la vara principal nueva es el
feed directo, como aprobó Martin hoy.

## Nivel (cuánto): factor = predicho / real

Un factor de 1.00x sería perfecto; 2.78x significa que la versión
predijo 2.78 veces el piso verificado de OKX. Como el real principal
es un piso, estos factores son un **techo** del error: si el total
real de OKX es mayor que el piso, el factor verdadero es menor.

| Versión | Predicho OKX | Factor principal (vs feed directo $33.99M, piso) | Factor histórico 11.6% (vs $26.37M) |
|---|---|---|---|
| v1 | $414.58M | **12.20x** | 15.72x |
| v1.1 | $149.07M | **4.39x** | 5.65x |
| v1.2 | $103.87M | **3.06x** | 3.94x |
| v1.3 | $95.22M | **2.80x** | 3.61x |
| v1.3.1 | $96.87M | **2.85x** | 3.67x |
| v1.4 | $94.64M | **2.78x** | 3.59x |

**Todas sobrepredicen**, incluso contra el piso del feed directo (que
es la vara más favorable de las tres para el modelo, porque su real
es el más grande). La más cercana a 1 en este evento fue **v1.4**
(2.78x), prácticamente empatada con v1.3 (2.80x) y v1.3.1 (2.85x);
el orden entre versiones es el mismo en las dos escalas, porque la
escala multiplica a todas por el mismo factor. Contra su madre en
este evento: v1.2 mejora a v1.1, v1.3 mejora a v1.2, v1.3.1 empeora
apenas contra v1.3 y v1.4 mejora apenas a v1.3. Aun así, **no se
declara ganadora ni cambia el default v1.2**: es un solo evento y la
regla de aceptación de Martin pide mejorar la media geométrica (el
promedio multiplicativo del error entre eventos) contando todos los
eventos, sin empeorar ninguno más de 25% y con parámetros estables
dejando un evento fuera por turno. Eso se ve en etapa 2, aparte.

Lectura honesta del nivel: el barrido fue profundo (−$2,796, seis
bandas) y aun así lo liquidado en OKX quedó ~2.8 veces abajo de lo
que estiman las versiones finas. Parte es el piso (el total real de
OKX es mayor que $33.99M, no sabemos cuánto) y parte es el modelo:
la foto concentra mucha masa estimada en las bandas $46,000–$47,500,
y el precio las barrió sin que se liquidara todo eso en OKX.

## Dirección (hacia dónde, separada del nivel)

Neto de la foto (arriba = shorts estimados sobre el precio, abajo =
longs estimados bajo el precio, ventana ±10%; dentro de ±10% de
diferencia neta se dice "sin llamada clara"):

- v1: $1,601.0M arriba vs $1,503.2M abajo → **sin llamada clara**
  (neto −3.2%; de hecho cargaba un poco hacia arriba)
- v1.1: $348.2M vs $474.4M → llamada hacia abajo ✓ (36.3% más abajo)
- v1.2: $238.1M vs $330.5M → llamada hacia abajo ✓ (38.8% más abajo)
- v1.3: $192.7M vs $313.9M → llamada hacia abajo ✓ (62.9% más abajo)
- v1.3.1: $185.9M vs $318.7M → llamada hacia abajo ✓ (71.4% más abajo)
- v1.4: $191.0M vs $311.8M → llamada hacia abajo ✓ (63.2% más abajo)

El barrido fue hacia **abajo** y **v1.1–v1.4 lo llamaron**; v1 no
llamó. Pero la salvedad de siempre sigue en pie: la foto viene
cargada hacia abajo casi siempre (acertó en los barridos bajistas
30→31 dic y este, y no llamó ninguno de los tres barridos alcistas
limpios anteriores). Eso es sesgo de la foto, no una llamada de
dirección confiable. El mapa marca combustible, no dirección. En
nivel v1.4/v1.3 fueron las más cercanas y en dirección casi todas
dijeron lo mismo; por eso nivel y dirección se reportan separados.

## Qué cambió durante la ventana de 24 h (colector horario)

Filas del colector (`datos/historicos/snapshots.jsonl`) de cada hora.
BingX excluido por serie sospechosa. Hyperliquid faltó en las filas
de 08:00 y 10:00–12:00, y OKX falló con HTTP 403 en la fila de las
19:00 (ya con el mínimo hecho).

| Momento (hora CDMX) | BTC | OI OKX | Ratio largos/cortos OKX | Cuentas long Bitget |
|---|---|---|---|---|
| 31 dic 20:00 (foto) | $49,163 | $1,666M | 2.04 | 70.9% |
| 1 ene 06:00 (OI pico OKX) | $49,422 | $1,743M (+4.6%) | 2.07 | 70.8% |
| 1 ene 14:00 (antes de la cascada) | $49,056 | $1,729M (+3.8%) | 2.06 | 69.9% |
| 1 ene 15:00 (cascada en curso) | $48,790 | $1,714M | 2.03 | 70.1% |
| 1 ene 16:00 | $47,757 | $1,619M (−2.8% vs foto) | 2.12 | 69.9% |
| 1 ene 18:00 (cerca del mínimo $46,367) | $47,379 | $1,593M (−4.4%) | 2.26 | 71.2% |
| 1 ene 20:00 (cierre) | $47,133 | $1,583M (−5.0%) | 2.36 | 71.5% |

Lectura: el interés abierto de OKX **subió** durante la noche y la
mañana (+4.6% hasta las 06:00, con el precio lateral arriba de la
foto: posiciones nuevas que la foto no contaba, cargadas a long según
el ratio ~2.05) y se desplomó con la cascada de la tarde: de $1,729M
a las 14:00 a $1,583M al cierre (−8.4% en seis horas). En
Hyperliquid el OI cerró en $2,486M (−8.8% vs foto) y en Gate en
$1,895M (−8.5%). El ratio largos/cortos de OKX subió de 2.04 a 2.36 y
las cuentas long de Bitget de 70.9% a 71.5%: después del barrido las
cuentas quedaron **más** cargadas a long que en la foto, señal de
compras en la caída y/o cierre de shorts, no solo de longs
liquidados. Como en los eventos anteriores, parte del error de nivel
es que la foto envejece durante la ventana — posiciones que la foto
contaba como liquidables se cerraron, agregaron margen o fueron
reemplazadas — y no solo parámetros. Aun con posiciones nuevas
inflando lo real, todas las versiones sobrepredijeron en las dos
escalas.

## Salvedades

- El real principal es un **piso** del feed público de OKX, no su
  total; los factores principales son techo del error. Sin hueco de
  cobertura detectado en la ventana (respaldo horario bien salvo
  19:01, recuperado 20:00).
- Captura CoinGlass 8–9 minutos después del cierre; las ventanas son
  móviles (en 24 h los longs coincidieron entre secciones y los
  shorts difirieron en ~$4 mil). CoinGlass es solo referencia desde
  hoy; su atribución a OKX quedó 3.9x abajo del feed directo, tercer
  evento seguido con la misma discrepancia.
- Posiciones abiertas durante la noche, la mañana y el propio
  movimiento también se liquidan y no estaban en la foto (infla lo
  real; aun así todas sobrepredijeron). También se liquidaron
  $20.59M de shorts BTC según CoinGlass en las subidas; no entran en
  el lado calificado.
- Desde esta máquina Binance y Bybit no responden; la foto fue
  OKX + Hyperliquid en las seis versiones, y por eso se normaliza a
  escala OKX con la fracción de cada foto (~0.379).
- Independencia con salvedad (ver «El evento»): segunda ventana
  bajista seguida, pero con estabilización, subida sobre la foto y
  OI reconstruido entre ambas.
- El colector horario perdió algunas lecturas de Hyperliquid y la de
  OKX de las 19:00 (HTTP 403); la lectura del estado es parcial en
  esas horas.

## Fuentes

- Fotos y protocolos en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-31_2000_v*.json`,
  `docs/protocolo-calificacion-2027-01-01-escala-okx-directa.md`,
  `docs/protocolo-calificacion-2026-12-17.md`).
- Extremo: API pública de velas de 15 minutos de OKX
  (BTC-USDT-SWAP), 96 velas de la ventana (mínimo $46,367 vela 18:15,
  máximo $49,643.5 vela 05:00, hora de Ciudad de México).
- Real principal: feed directo público de OKX,
  `datos/liquidaciones_okx_btc.jsonl` deduplicado (longs $33.99M en
  la ventana, 2,701 eventos; piso, no total). Cobertura:
  log del respaldo horario en
  `~/workspace/goals/btc-liquidity-map-calibration/hidden_files/recolector-liquidaciones-okx.log`.
- Referencia: CoinGlass, https://www.coinglass.com/liquidations,
  lectura en vivo 1 ene ~20:08–20:09 hora de Ciudad de México (BTC
  longs 24 h $227.31M, OKX longs $8.73M; desglose completo arriba).
- Colector horario: `datos/historicos/snapshots.jsonl`.
