# Calificación etapa 1 — squeeze alcista 21→22 dic 2026

Calificado el 22 dic 2026 en la revisión de cierre, con el protocolo
del 17 dic (`docs/protocolo-calificacion-2026-12-17.md`): escala
principal = liquidaciones BTC que OKX realmente reportó en CoinGlass;
escala histórica 11.6% solo como segundo conteo para comparar con los
eventos del 14–16 dic. Nivel y dirección por separado. Sin declarar
ganadora con un solo evento y sin cambiar el default v1.2. La etapa 2
(recalibrar con toda la historia) va aparte, en
`docs/post-ajuste-2026-12-22-noche.md`; no se mezclan los dos números.
Modelo estimado, no órdenes reales.

En palabras simples: un **short** es una posición que gana si el
precio baja; si el precio sube fuerte, la casa de cambio la cierra a
la fuerza (**liquidación**) y eso empuja el precio más arriba
(**squeeze**). Un **long** gana si el precio sube. Calificar es
comparar lo que la foto congelada estimó que se liquidaría en las
zonas barridas contra lo que de verdad se liquidó.

## El evento

- Foto/congelamiento: 21 dic 20:00 hora de Ciudad de México, BTC
  **$44,983**, seis versiones
  (`datos/snapshots/mapa_snapshot_2026-12-21_2000_v*.json`), OKX +
  Hyperliquid, interés abierto (OI, total de contratos abiertos)
  ~$3,511M. Fracción OKX de la foto: **0.403** (se usa para bajar lo
  predicho, que suma dos casas, a escala de una sola, OKX).
- Ventana: 21 dic 20:00 → 22 dic 20:00 hora de Ciudad de México.
- El detector avisó a las 14:41 con máximo $46,858 (barrido $1,875,
  sobre el umbral de $1,500), pero ese **no** fue el extremo final:
  el precio siguió subiendo. Extremo final en velas de 15 minutos de
  OKX (BTC-USDT-SWAP, 96 velas de la ventana): máximo **$49,577.9 en
  la vela de las 16:15 del 22 dic**; mínimo $44,609 a las 00:30
  (−$374, no barrido). Barrido alcista final: **+$4,595**, evento
  limpio de sobra. El salto empezó en la vela de las 14:15
  ($45,425 → cierre $46,582) y al cierre de la ventana BTC estaba en
  ~$47,200, ya de vuelta desde el pico.
- Bandas barridas: shorts en bandas de $500 de **$45,000 a $49,000**
  (se excluye la banda $44,500 que contiene el precio de la foto).
  Salvedad: el extremo entró a la banda $49,500, pero la foto solo
  llega a +10% del precio ($49,481), así que esa banda no existe en
  la foto y no suma a lo predicho; lo real sí incluye liquidaciones
  de ahí arriba.

## Predicho (foto congelada, normalizado a escala OKX ×0.403)

| Versión | Crudo (OKX+HL) | Escala OKX |
|---|---|---|
| v1 | $1,390.1M | $560.4M |
| v1.1 | $469.1M | $189.1M |
| v1.2 | $269.4M | $108.5M |
| v1.3 | $217.0M | $87.5M |
| v1.3.1 | $189.9M | $76.6M |
| v1.4 | $203.7M | $82.1M |

## Real (CoinGlass, captura 20:06 hora de Ciudad de México)

Lectura en vivo de coinglass.com/liquidations, página actualizada
20:06:19, unos **6 minutos después del cierre**; las ventanas son
móviles a la hora de lectura. Justo después de las 20:00 hubo una
oleada de liquidaciones long: entre la primera lectura y la del
desglose por exchange, los longs BTC 24h subieron de $88.60M a
$92.70M, pero los **shorts quedaron prácticamente iguales**
($256.147M → $256.148M), así que el lado calificado no se movió con
el retraso. Se califica con la lectura del desglose por exchange.

- **24 h, solo BTC: shorts $256.15M**, longs $92.70M (total $348.85M,
  73.4% shorts). **OKX: shorts $11.34M** (4.4% de los shorts BTC;
  longs $5.92M; total $17.27M, 4.9% del total). Equivalente histórico
  al 11.6%: **$29.71M**.
- **4 h, solo BTC: shorts $82.96M**, longs $55.31M (total $138.27M).
  OKX 4 h: shorts $3.14M, longs $3.88M (total $7.02M). La ventana de
  4 h (16:06–20:06) se pierde casi toda la subida (14:15–16:15) y
  captura la bajada desde el pico, por eso hay tantos longs; se
  reporta aparte y sus factores no son comparables con el de 24 h.
- Todo-cripto 24 h: $679.15M (longs $250.40M, shorts $428.75M);
  4 h: $211.75M (longs $95.34M, shorts $116.41M).
- Desglose BTC 24 h por exchange (total / longs / shorts): Binance
  $139.33M ($38.98M / $100.35M), Hyperliquid $91.70M ($27.15M /
  $64.54M), Bybit $40.37M ($7.20M / $33.17M), Gate $26.17M ($5.09M /
  $21.08M), Bitget $19.35M ($3.21M / $16.14M), **OKX $17.27M
  ($5.92M / $11.34M)**, HTX $8.72M, Aster $4.47M, Lighter $1.43M,
  Bitfinex $0.04M.

La parte real de OKX en los shorts BTC (4.4%) volvió a quedar muy por
debajo del 11.6% histórico, igual que en los longs del 14–16 dic
(3.4–4.8%). Por eso el factor principal sale 2.62x mayor que el
histórico para todas las versiones; el orden entre versiones no
cambia con la escala.

## Nivel (cuánto): factor = predicho / real

Un factor de 1.00x sería perfecto; 6.75x significa que la versión
predijo 6.75 veces lo que de verdad se liquidó en OKX.

| Versión | Predicho OKX | Factor principal (vs OKX real $11.34M) | Factor histórico 11.6% (vs $29.71M) |
|---|---|---|---|
| v1 | $560.4M | **49.40x** | 18.86x |
| v1.1 | $189.1M | **16.67x** | 6.36x |
| v1.2 | $108.5M | **9.57x** | 3.65x |
| v1.3 | $87.5M | **7.72x** | 2.95x |
| v1.3.1 | $76.6M | **6.75x** | 2.58x |
| v1.4 | $82.1M | **7.24x** | 2.76x |

Todas sobrepredicen, y por mucho en la escala principal. La más
cercana a 1 en este evento fue **v1.3.1**, seguida de v1.4 y v1.3;
es el primer evento donde v1.3.1 queda por delante de v1.3 en nivel
(en el cluster 14–16 y en el 20→21 dic v1.3 quedó primera). Contra
su madre en este evento: v1.2 mejora a v1.1, v1.3 mejora a v1.2,
v1.3.1 mejora a v1.3 y v1.4 mejora a v1.3 (pero queda detrás de
v1.3.1). Ninguna empeoró contra su madre. Aun así, **no se declara
ganadora ni cambia el default v1.2**: es un solo evento y la regla de
aceptación de Martin pide mejorar la media geométrica (el promedio
multiplicativo del error entre eventos) contando todos los eventos,
sin empeorar ninguno más de 25% y con parámetros estables dejando un
evento fuera por turno.

Nivel con ventana 4 h (vs OKX shorts $3.14M): v1 178.5x, v1.1 60.2x,
v1.2 34.6x, v1.3 27.9x, v1.3.1 24.4x, v1.4 26.2x. No comparables:
la ventana corta no cubre la subida, solo la bajada desde el pico.

## Dirección (hacia dónde, separada del nivel)

Neto de la foto (arriba = shorts estimados sobre el precio, abajo =
longs estimados bajo el precio, ventana ±10%; dentro de ±10% se dice
"sin llamada clara"):

- v1: $1,390M arriba vs $1,348M abajo → sin llamada clara (3.1% más
  arriba, el único que cargaba hacia arriba, apenas)
- v1.1: $469M vs $502M → sin llamada clara (6.9% más abajo)
- v1.2: $269M vs $287M → sin llamada clara (6.5% más abajo)
- v1.3: $217M vs $242M → llamada hacia abajo ✗ (11.7% más abajo)
- v1.3.1: $190M vs $278M → llamada hacia abajo ✗ (46.6% más abajo)
- v1.4: $204M vs $228M → llamada hacia abajo ✗ (11.7% más abajo)

El barrido fue hacia **arriba** y **ninguna versión lo llamó**: tres
sin llamada clara y tres cargadas hacia abajo, la contraria. En nivel
v1.3.1 fue la mejor y en dirección fue la más cargada al lado
equivocado; por eso nivel y dirección se reportan separados. El mapa
marca combustible, no dirección.

## Qué cambió durante la ventana de 24 h (colector horario)

Filas del colector (`datos/historicos/snapshots.jsonl`) más cercanas
a cada momento. BingX excluido por serie sospechosa. Hyperliquid
faltó en la fila del cierre (lectura incompleta), así que no entra en
esa comparación.

| Momento (hora CDMX) | BTC | OI OKX en BTC | Ratio largos/cortos OKX | Cuentas long Bitget |
|---|---|---|---|---|
| 21 dic 20:00 (foto) | $44,939 | 31,562 BTC | 2.79 | 76.6% |
| 22 dic 14:00 (antes del salto) | $45,361 | 31,353 BTC (−0.7%) | 2.52 | 73.9% |
| 22 dic 16:00 (cerca del pico $49,578 de las 16:15) | $47,949 | 30,466 BTC (−3.5%) | 2.48 | 74.5% |
| 22 dic 20:00 (cierre) | $47,183 | 31,172 BTC (−1.2%) | 2.07 | 72.2% |

Lectura: antes del salto el mercado estaba parecido a la foto
(interés abierto en BTC casi igual, cuentas algo menos cargadas a
long que en la foto). Durante la subida el interés abierto de OKX en
BTC bajó solo 3.5% y al cierre ya había recuperado casi todo: no
hubo un vaciado neto de posiciones, las que se liquidaron o cerraron
fueron en buena parte reemplazadas por posiciones nuevas (en
Hyperliquid el interés abierto en BTC incluso subió 6.4% foto→16:00).
El ratio largos/cortos de OKX bajó de 2.79 a 2.07 al cierre: después
del squeeze las cuentas quedaron menos cargadas a long que en la
foto. Como en el evento anterior, parte del error de nivel es que la
foto envejece durante la ventana — posiciones que la foto contaba
como liquidables se cerraron, agregaron margen o fueron reemplazadas
— y no solo parámetros.

## Salvedades

- Captura CoinGlass 6 minutos después del cierre; los shorts del
  lado calificado no se movieron entre lecturas, los longs sí
  (+$4.1M por la oleada posterior al cierre).
- El extremo ($49,578) quedó fuera del alcance de la foto (+10% =
  $49,481): lo predicho no incluye la banda $49,500 y lo real sí
  incluye liquidaciones de ahí. Aun con eso, todas sobrepredicen.
- Posiciones abiertas durante el propio movimiento también se
  liquidan y no estaban en la foto (infla lo real; aun así todas
  sobrepredijeron). También se liquidaron $92.70M de longs en la
  bajada desde el pico; no entran en el lado calificado.
- Desde esta máquina Binance y Bybit no responden; la foto es
  OKX+Hyperliquid y por eso se normaliza a escala OKX.
- Sigue abierta la pregunta de si OKX subreporta liquidaciones o su
  participación real es así de baja (4.4% de los shorts hoy).

## Fuentes

- Fotos y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-21_2000_v*.json`,
  `docs/protocolo-calificacion-2026-12-17.md`).
- Extremo: API pública de velas de 15 minutos de OKX
  (BTC-USDT-SWAP), 96 velas de la ventana (máximo $49,577.9 vela
  16:15, mínimo $44,609 vela 00:30, hora de Ciudad de México).
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura
  en vivo 22 dic 20:06 hora de Ciudad de México (BTC shorts 24 h
  $256.15M, OKX shorts $11.34M; desglose completo arriba).
- Colector horario: `datos/historicos/snapshots.jsonl`.
