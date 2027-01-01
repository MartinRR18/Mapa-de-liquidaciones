# Calificación etapa 1 — barrido bajista 30→31 dic 2026

Calificado el 31 dic 2026 en la revisión de cierre, con el protocolo
del 17 dic (`docs/protocolo-calificacion-2026-12-17.md`): escala
principal = liquidaciones BTC que OKX realmente reportó en CoinGlass;
escala histórica 11.6% solo como segundo conteo para comparar con los
eventos del 14–16 dic. Nivel y dirección por separado. Sin declarar
ganadora con un solo evento y sin cambiar el default v1.2. La etapa 2
(recalibrar con toda la historia) va aparte, en
`docs/post-ajuste-2026-12-31.md`; no se mezclan los dos números.
Modelo estimado, no órdenes reales.

En palabras simples: un **long** es una posición que gana si el precio
sube; si el precio baja fuerte, la casa de cambio la cierra a la
fuerza (**liquidación**) y eso empuja el precio más abajo. Un
**short** gana si el precio baja. Calificar es comparar lo que la foto
congelada estimó que se liquidaría en las zonas barridas contra lo que
de verdad se liquidó.

## El evento

- Foto/congelamiento: 30 dic 20:00 hora de Ciudad de México, BTC
  **$50,819**, seis versiones
  (`datos/snapshots/mapa_snapshot_2026-12-30_2000_v*.json`).
  Parámetros vigentes fechados 2026-12-22 (estado amortiguado).
  Esta vez las seis versiones salieron con **OKX + Hyperliquid**
  (interés abierto, OI = total de contratos abiertos, ~$4,449M;
  fracción OKX **~0.384** en todas). Por eso cada versión se baja a
  escala OKX multiplicando por su fracción ~0.384.
- Ventana: 30 dic 20:00 → 31 dic 20:00 hora de Ciudad de México.
- El detector había avisado el 31 dic con BTC en $49,237.38 a las
  16:40 UTC (10:40 hora de Ciudad de México), barrido abajo de al
  menos ~$1,582; en esa revisión el detector OKX fallaba con HTTP
  403. El extremo real, verificado en velas de 15 minutos de OKX
  (BTC-USDT-SWAP, 96 velas de la ventana): mínimo **$48,812.4 en la
  vela de las 10:45 del 31 dic**; máximo $51,459.9 a las 23:45 del
  30 dic (+$641, no barrido). Barrido bajista final: **−$2,007**
  desde $50,819, evento limpio (umbral $1,500). La ventana cerró en
  ~$49,153 (vela 19:45; colector 20:00: $49,163).
- Bandas barridas: longs en bandas de $500 de **$48,500 a $50,000**
  (se excluye la banda $50,500 que contiene el precio de la foto y
  se incluye la banda parcial del extremo, $48,500). El extremo
  quedó dentro del alcance de la foto (−10% ≈ $45,737).
- Independencia: es la ventana inmediatamente siguiente al squeeze
  alcista 29→30 dic, pero del **lado contrario**: ayer se liquidaron
  shorts en la subida y hoy longs en la bajada; no es continuación
  del mismo desapalancamiento, así que entra como evento
  independiente con peso 1.0 en etapa 2. Salvedad: parte de los
  longs liquidados hoy pudieron abrirse durante la subida de ayer,
  después de la foto de anoche o incluso de la de anteanoche; la foto
  envejece durante la ventana, como en eventos anteriores.

## Predicho (foto congelada, normalizado a escala OKX)

| Versión | Crudo (foto) | Escala OKX |
|---|---|---|
| v1 | $449.7M | $172.6M (×0.384) |
| v1.1 | $108.4M | $41.6M (×0.384) |
| v1.2 | $75.8M | $29.1M (×0.384) |
| v1.3 | $46.2M | $17.7M (×0.384) |
| v1.3.1 | $48.0M | $18.4M (×0.384) |
| v1.4 | $46.3M | $17.8M (×0.384) |

## Real (CoinGlass, captura ~20:05–20:06 hora de Ciudad de México)

Lectura en vivo de coinglass.com/liquidations unos **5–6 minutos
después del cierre** (la página marcó actualización 20:05:49 hora de
Ciudad de México; la sección por exchange se leyó segundos después);
las ventanas son móviles a la hora de lectura. En 24 h la tabla por
activo y la sección por exchange coincidieron exactamente.

- **24 h, solo BTC: longs $91.95M** ($91,950,394), shorts $19.64M
  (total $111.59M, 82.4% longs). **OKX: longs $6.76M** ($6,759,270;
  7.35% de los longs BTC; shorts $3.35M; total $10.11M).
  Equivalente histórico al 11.6%: **$10.67M**.
- **4 h, solo BTC: longs $3.45M**, shorts $2.46M en la sección por
  exchange (total $5.90M; la tabla por activo, leída segundos antes,
  mostraba shorts $2.21M). OKX 4 h: longs $0.11M, shorts $0.23M
  (total $0.34M). Ojo: la ventana de 4 h (~16:05–20:05) **no cubre
  el barrido**, que fue en la mañana (mínimo 10:45); sus factores no
  son comparables con el de 24 h porque lo predicho es de la ventana
  completa y lo real de 4 h casi no trae el evento.
- Todo-cripto 24 h: $297.66M (longs $204.00M, shorts $93.67M);
  4 h: $15.76M (longs $10.16M, shorts $5.61M). 89,490 traders
  liquidados en 24 h según la página; orden mayor: Hyperliquid
  ZEC-USD short $11.60M (no BTC).
- Desglose BTC 24 h por exchange (total / longs / shorts):
  Hyperliquid $43.25M ($41.68M / $1.57M), Binance $31.03M
  ($22.48M / $8.54M), Gate $11.16M ($9.15M / $2.01M), **OKX $10.11M
  ($6.76M / $3.35M)**, Bybit $9.19M ($7.48M / $1.70M), HTX $3.30M
  ($1.65M / $1.65M), Bitget $2.81M ($2.19M / $0.62M), Aster $0.61M,
  Lighter $0.14M, Bitfinex $0.
- Desglose BTC 4 h por exchange (total / longs / shorts): Binance
  $3.34M ($1.93M / $1.41M), Gate $0.80M ($0.63M / $0.17M), Bybit
  $0.67M ($0.51M / $0.15M), Hyperliquid $0.37M ($0.02M / $0.36M),
  **OKX $0.34M ($0.11M / $0.23M)**, HTX $0.23M, Bitget $0.12M,
  Aster $0.03M, Lighter $0.01M, Bitfinex $0.

La parte que CoinGlass atribuye a OKX en los longs BTC (7.35%)
quedó por debajo del 11.6% histórico, pero **menos lejos** que en los
eventos recientes (2.4–4.8% en los squeezes). Por eso el factor
principal sale solo 1.58x mayor que el histórico para todas las
versiones; el orden entre versiones no cambia con la escala.

### Discrepancia entre fuentes (sigue abierta)

El recolector directo del feed público de liquidaciones de OKX
(`datos/liquidaciones_okx_btc.jsonl`, sin duplicados) sumó en la
misma ventana 20:00→20:00 **longs BTC $23.64M** (1,960 eventos;
$20.05M solo entre las 08:00 y las 11:00, las horas del barrido) y
shorts $5.76M — es decir, **3.5x lo que CoinGlass atribuye a OKX**
($6.76M) y **2.2x el equivalente histórico 11.6%** ($10.67M). OKX
declara que su feed público no representa el total (es un piso), así
que el total real de OKX sería al menos eso. Como el 30 dic, esto
sugiere que CoinGlass subcuenta las liquidaciones de OKX (o las
clasifica de otra forma). **No se cambió la vara en esta
calificación**: se calificó con el protocolo vigente (OKX según
CoinGlass como escala principal) y la discrepancia queda registrada.
La decisión pendiente de Martin —si el feed directo de OKX pasa a ser
la escala principal hacia adelante— **no está aprobada** y no se
aplicó; tampoco el post-ajuste amortiguado del 30 dic. Como
referencia, contra el feed directo ($23.64M) los factores serían:
v1 7.30x, v1.1 1.76x, v1.2 1.23x, v1.3 0.75x, v1.3.1 0.78x, v1.4
0.75x — con esa vara v1.2 sería la más cercana y v1.3/v1.4
subpredecirían ~25%. La vara cambia el veredicto de nivel; por eso
la decisión es de Martin y no se tomó aquí.

## Nivel (cuánto): factor = predicho / real

Un factor de 1.00x sería perfecto; 2.62x significa que la versión
predijo 2.62 veces lo que CoinGlass atribuye a OKX.

| Versión | Predicho OKX | Factor principal (vs OKX CoinGlass $6.76M) | Factor histórico 11.6% (vs $10.67M) |
|---|---|---|---|
| v1 | $172.6M | **25.53x** | 16.18x |
| v1.1 | $41.6M | **6.16x** | 3.90x |
| v1.2 | $29.1M | **4.30x** | 2.73x |
| v1.3 | $17.7M | **2.62x** | 1.66x |
| v1.3.1 | $18.4M | **2.72x** | 1.72x |
| v1.4 | $17.8M | **2.63x** | 1.67x |

Todas sobrepredicen en ambas escalas. La más cercana a 1 en este
evento fue **v1.3**, prácticamente empatada con v1.4 (2.62x vs 2.63x
principal; 1.66x vs 1.67x histórico), seguida de v1.3.1 (2.72x).
Contra su madre en este evento: v1.2 mejora a v1.1, v1.3 mejora a
v1.2, v1.3.1 empeora apenas contra v1.3 y v1.4 empata con v1.3.
Aun así, **no se declara ganadora ni cambia el default v1.2**: es un
solo evento y la regla de aceptación de Martin pide mejorar la media
geométrica (el promedio multiplicativo del error entre eventos)
contando todos los eventos, sin empeorar ninguno más de 25% y con
parámetros estables dejando un evento fuera por turno. Eso se ve en
etapa 2, aparte.

## Dirección (hacia dónde, separada del nivel)

Neto de la foto (arriba = shorts estimados sobre el precio, abajo =
longs estimados bajo el precio, ventana ±10%; dentro de ±10% se dice
"sin llamada clara"):

- v1: $888.9M arriba vs $1,676.6M abajo → llamada hacia abajo ✓
  (88.6% más abajo)
- v1.1: $306.5M vs $503.0M → llamada hacia abajo ✓ (64.1% más abajo)
- v1.2: $204.9M vs $355.3M → llamada hacia abajo ✓ (73.4% más abajo)
- v1.3: $178.3M vs $296.7M → llamada hacia abajo ✓ (66.4% más abajo)
- v1.3.1: $174.7M vs $295.6M → llamada hacia abajo ✓ (69.2% más abajo)
- v1.4: $176.3M vs $295.9M → llamada hacia abajo ✓ (67.9% más abajo)

El barrido fue hacia **abajo** y **las seis versiones lo llamaron**,
con la foto cargada fuerte hacia abajo en todas. Contraste con los
tres barridos alcistas limpios anteriores (21→22, 23→24 y 29→30
dic), que ninguna versión llamó hacia arriba: la foto viene cargada
hacia abajo casi siempre, así que acierta cuando el barrido es hacia
abajo y no cuando es hacia arriba. Eso no es una llamada de dirección
confiable; es el sesgo de la foto. El mapa marca combustible, no
dirección. En nivel v1.3 fue la mejor y en dirección todas dijeron
lo mismo; por eso nivel y dirección se reportan separados.

## Qué cambió durante la ventana de 24 h (colector horario)

Filas del colector (`datos/historicos/snapshots.jsonl`) de cada hora.
BingX excluido por serie sospechosa. OKX falló con HTTP 403 en las
filas de 06:00 a 10:00 (sin OI ni ratio de OKX justo antes y durante
la caída) y Hyperliquid faltó en varias filas; la fila posterior al
mínimo llegó a las 11:19, no a las 11:00.

| Momento (hora CDMX) | BTC | OI OKX | Ratio largos/cortos OKX | Cuentas long Bitget |
|---|---|---|---|---|
| 30 dic 20:00 (foto) | $50,819 | $1,706M | 1.58 | 68.8% |
| 31 dic 02:00 (OI pico) | $51,193 | $1,824M (+6.9%) | 1.40 | 65.1% |
| 31 dic 08:00 (antes de la caída) | $50,910 | — (403) | — | 64.5% |
| 31 dic 10:00 (caída en curso) | $49,727 | — (403) | — | 64.8% |
| 31 dic 11:19 (después del mínimo $48,812) | $49,119 | $1,694M (−0.7% vs foto) | 1.71 | 67.9% |
| 31 dic 20:00 (cierre) | $49,163 | $1,666M (−2.3% vs foto) | 2.04 | 70.9% |

Lectura: el interés abierto de OKX **subió** en la noche (+6.9% hasta
las 02:00, con el precio lateral cerca de $51,000: posiciones nuevas
que la foto no contaba) y para después del mínimo ya estaba de vuelta
en el nivel de la foto ($1,694M a las 11:19, −7.1% desde el pico) y
cerró abajo ($1,666M, −2.3%). En Hyperliquid el OI subió de $2,743M
en la foto a $2,906M a las 11:19 y cerró en $2,726M. El ratio
largos/cortos de OKX bajó de 1.58 a ~1.40 antes de la caída y subió
a 1.71 después del mínimo y 2.04 al cierre; las cuentas long de
Bitget bajaron de 68.8% a 64.5% y terminaron en 70.9%: después del
barrido las cuentas quedaron **más** cargadas a long que en la foto,
señal de compras en la caída y/o cierre de shorts, no solo de longs
liquidados. Como en los eventos anteriores, parte del error de nivel
es que la foto envejece durante la ventana — posiciones que la foto
contaba como liquidables se cerraron, agregaron margen o fueron
reemplazadas — y no solo parámetros. Aun con posiciones nuevas
inflando lo real, todas las versiones sobrepredijeron en ambas
escalas.

## Salvedades

- Captura CoinGlass 5–6 minutos después del cierre; las ventanas son
  móviles y las secciones se refrescan en momentos ligeramente
  distintos (en 4 h difirieron en shorts por una orden en vivo de
  segundos). En 24 h ambas secciones coincidieron.
- Discrepancia CoinGlass vs feed directo de OKX (ver arriba): el
  protocolo vigente manda calificar con el OKX de CoinGlass, pero el
  feed directo sugiere que esa cifra subcuenta ~3.5x en este evento.
  Queda como decisión pendiente de Martin si la escala principal
  cambia hacia adelante; no se aplicó ningún cambio de escala ni de
  parámetros en esta calificación.
- Posiciones abiertas durante la noche y el propio movimiento también
  se liquidan y no estaban en la foto (infla lo real; aun así todas
  sobrepredijeron en las escalas del protocolo). También se
  liquidaron $19.64M de shorts en las subidas; no entran en el lado
  calificado.
- Desde esta máquina Binance y Bybit no responden; la foto fue
  OKX + Hyperliquid en las seis versiones, y por eso se normaliza a
  escala OKX con la fracción de cada foto (~0.384).
- El colector horario perdió las lecturas de OKX de 06:00 a 10:00
  (HTTP 403) y algunas de Hyperliquid; la lectura del estado durante
  la caída es parcial.

## Fuentes

- Fotos y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-30_2000_v*.json`,
  `docs/protocolo-calificacion-2026-12-17.md`).
- Extremo: API pública de velas de 15 minutos de OKX
  (BTC-USDT-SWAP), 96 velas de la ventana (mínimo $48,812.4 vela
  10:45, máximo $51,459.9 vela 23:45, hora de Ciudad de México).
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura
  en vivo 31 dic ~20:05–20:06 hora de Ciudad de México (BTC longs
  24 h $91.95M, OKX longs $6.76M; desglose completo arriba).
- Feed directo OKX: `datos/liquidaciones_okx_btc.jsonl` (longs
  $23.64M en la ventana, sin duplicados).
- Colector horario: `datos/historicos/snapshots.jsonl`.
