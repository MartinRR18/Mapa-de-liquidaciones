# Calificación del tercer barrido limpio consecutivo — mapa de liquidez BTC, 15–16 dic 2026

Calificado el 16 dic 2026 ~20:07 hora de Ciudad de México, con el mismo
protocolo que Martin aprobó el 15 dic para el evento anterior: escala
11.6% pre-registrada como principal (es decir, se supone que OKX, una de
las casas de cambio donde se opera BTC, concentra el 11.6% de las
liquidaciones, y esa cifra se fijó antes de ver el dato real para no
mover la portería después), longs OKX efectivamente reportados por
CoinGlass como sensibilidad (una segunda cuenta de referencia, para ver
cuánto cambia el resultado si se usa el dato real de OKX en vez del
supuesto), y el evento marcado **no independiente** (ver abajo). Sin
cambiar parámetros ni versiones congeladas, sin declarar ganadora y sin
cambiar el default v1.2 (la versión que se usa por defecto en la
gráfica). Modelo estimado, no órdenes reales.

En palabras simples: un **long** es una posición que gana si el precio
sube; un **short** gana si baja. **Liquidar** es que la casa cierra la
posición a la fuerza cuando el precio va en contra y se acaba el
margen. El mapa estima cuánto dinero en longs se liquidaría si el
precio baja hasta cierta zona; calificar es comparar ese estimado
contra lo que de verdad se liquidó.

## El evento

- Congelamiento (la foto del mapa guardada la noche anterior, que ya no
  se toca): 15 dic 20:00 hora de Ciudad de México, BTC $44,550, cinco
  versiones (`datos/snapshots/mapa_snapshot_2026-12-15_2000_v*.json`),
  OKX + Hyperliquid, OI ~$3,366M. OI es el interés abierto: el total de
  contratos abiertos. Fracción OKX del snapshot: **0.405** (OKX era el
  40.5% de ese OI; se usa para bajar lo predicho, que suma dos casas, a
  escala de una sola, OKX).
- Ventana: 15 dic 20:00 → 16 dic 20:00 hora de Ciudad de México.
- Extremo final (velas de 15 minutos de OKX, BTC-USDT-SWAP, las 96 velas
  de la ventana): mínimo **$42,466.4 en la vela de las 12:15 del 16
  dic**; máximo **$45,369 en la vela de las 19:30 del 16 dic** (+$819
  sobre el congelamiento, en el rebote fuerte de antes del cierre, que
  liquidó muchos shorts). Barrido bajista: **−$2,084** ≥ $1,500 →
  evento limpio (un movimiento grande y claro, suficiente para
  calificar).
- Qué cambió vs la hoja preliminar: en la mañana se conocía un mínimo
  de $42,613 (12:29); el mínimo final en velas OKX quedó más abajo,
  **$42,466.4, por debajo de $42,500**. Por eso se suma la banda de
  $42,000 a lo predicho (una banda es un escalón de precio de $500; la
  banda $42,000 cubre de $42,000 a $42,500, y el precio entró en ella).
- Bandas barridas: longs en $42,000–$44,000 (se excluye la banda
  $44,500 que contiene el precio del congelamiento; se incluye la
  parcial del extremo, $42,000), misma convención de siempre.

## Predicho (snapshot congelado, normalizado a escala OKX ×0.405)

| Versión | Crudo (OKX+HL) | Escala OKX |
|---|---|---|
| v1 | $931.9M | $377.8M |
| v1.1 | $294.9M | $119.6M |
| v1.2 | $160.6M | $65.1M |
| v1.3 | $122.7M | $49.7M |
| v1.3.1 | $139.1M | $56.4M |

Recalculado desde los snapshots congelados al cierre, ya con la banda
$42,000 incluida. Sin esa banda (la hoja preliminar de la mañana, bandas
$42,500–$44,000) era: v1 $345.8M, v1.1 $91.9M, v1.2 $50.1M, v1.3
$37.9M, v1.3.1 $43.0M.

## Real (CoinGlass, lectura en vivo 16 dic 20:07 hora de Ciudad de México)

Captura directa en coinglass.com/liquidations, ~7 minutos después del
cierre; las ventanas son móviles a la hora de lectura (la de 24 h cubre
casi exactamente la ventana del congelamiento, corrida 7 minutos). La
primera lectura, a las 20:06, dio BTC longs 24 h $158.21M y shorts
$133.23M; un minuto después ya eran $158.74M y $138.72M: las cifras se
estaban moviendo rápido por el rebote de la tarde-noche. Se califica
con la lectura consolidada de las 20:07.

- **24 h, solo BTC: longs $158.74M**, shorts $138.72M (total $297.46M,
  53.4% longs; el rebote a $45,369 liquidó casi tantos shorts como
  longs liquidó la caída). Equivalente OKX al 11.6% del protocolo:
  **$18.41M** (sensibilidad 10–13%: $15.87–20.64M).
- **4 h, solo BTC: longs $3.13M**, shorts $76.11M. Equivalente OKX al
  11.6%: **$0.36M**. La ventana de 4 h (16:07–20:07) ya no captura la
  caída de la mañana; captura el rebote, por eso casi todo son shorts.
  Se reporta por separado, como manda el protocolo, y sus factores no
  son comparables con el de 24 h.
- Todo-cripto 24 h: $562.71M (longs $330.73M, shorts $231.98M); 4 h:
  $111.40M (longs $9.44M, shorts $101.96M).
- Desglose BTC 24 h por exchange (total / longs / shorts): Hyperliquid
  $98.98M ($39.49M / $59.49M, 33.3%), Binance $76.83M ($44.46M /
  $32.37M, 25.8%), Bitget $52.28M ($38.85M / $13.43M, 17.6%), Bybit
  $28.06M ($13.78M / $14.28M, 9.4%), Gate $16.81M ($10.48M / $6.34M,
  5.7%), **OKX $11.93M (4.0% del total; longs $5.38M, 3.4% de los longs
  BTC; shorts $6.55M)**, HTX $5.97M, Aster $3.43M, Lighter $3.09M,
  Bitfinex $69.45K.

**Advertencia de escala (tercer evento seguido):** la parte real de OKX
en las liquidaciones BTC volvió a quedar muy por debajo del 11.6%
supuesto: **3.4% de los longs en 24 h** (3.6% el 14 dic, 4.8% el 15
dic). La calificación principal usa el 11.6% pre-registrado, sin mover
la portería, para que los tres eventos sean comparables; la
sensibilidad contra los longs OKX efectivamente reportados ($5.38M) da
factores ~3.42x mayores. El orden entre versiones no cambia con la
escala, porque el divisor (lo real contra lo que se divide) es el mismo
para todas.

## Nivel (cuánto): factor = predicho / real equivalente OKX

Un factor de 1.00x sería perfecto; 2.70x significa que la versión
predijo 2.7 veces lo que de verdad se liquidó.

| Versión | Predicho OKX | Real eq. OKX | Factor | Sensibilidad 10–13% | Vs OKX real ($5.38M) |
|---|---|---|---|---|---|
| v1 | $377.8M | $18.41M | **20.52x** | 18.31–23.80x | 70.23x |
| v1.1 | $119.6M | $18.41M | **6.49x** | 5.79–7.53x | 22.22x |
| v1.2 | $65.1M | $18.41M | **3.54x** | 3.16–4.10x | 12.11x |
| v1.3 | $49.7M | $18.41M | **2.70x** | 2.41–3.13x | 9.24x |
| v1.3.1 | $56.4M | $18.41M | **3.06x** | 2.73–3.55x | 10.49x |

Todas sobrepredicen, y por más que en los dos eventos anteriores
(v1.3: 1.96x el 14 dic, 1.63x el 15 dic, 2.70x hoy; v1.2: 2.55x,
2.01x, 3.54x). La más cercana a 1 sigue siendo la **v1.3 (2.70x)**,
seguida de v1.3.1 (3.06x), v1.2 (3.54x), v1.1 (6.49x) y v1 (20.52x) —
el mismo orden de los tres días. Parte de que el factor subió es que lo
real fue menor ($158.74M de longs BTC contra $248.53M y $181.07M) pese
a un barrido parecido, y parte es que al bajar de $42,500 se sumó la
banda $42,000 a lo predicho.

Nivel con ventana 4 h (real eq. OKX $0.36M): v1 1,041.7x, v1.1 329.6x,
v1.2 179.6x, v1.3 137.1x, v1.3.1 155.6x. No comparables: la ventana
corta no cubre la caída, solo el rebote; el orden entre versiones es el
mismo.

## Dirección (hacia dónde, separada del nivel)

Neto del snapshot congelado (arriba = shorts estimados sobre el precio
vs abajo = longs estimados bajo el precio, en la ventana de ±10%
alrededor del precio):

- v1: $1,286M abajo vs $1,122M arriba → abajo ✓ (14.6% más abajo)
- v1.1: $384M vs $307M → abajo ✓ (25.0% más)
- v1.2: $209M vs $182M → abajo ✓ (14.8% más)
- v1.3: $161M vs $134M → abajo ✓ (20.4% más)
- v1.3.1: $183M vs $118M → abajo ✓ (54.5% más)

El barrido fue a la baja y **las cinco versiones cargaban más abajo que
arriba**, así que las cinco apuntaron al lado que el precio barrió
(v1 y v1.2 apenas fuera de la banda de ±10% que se usa para decir "sin
llamada clara"). El mapa marca combustible, no dirección; se reporta
aparte del nivel.

## Lectura con la regla de Martin (no es decisión)

- Contra su padre en este evento: v1.2 mejora a v1.1 (3.54x vs 6.49x),
  v1.3 mejora a v1.2 (2.70x vs 3.54x, −24% de factor), v1.3.1 empeora
  a v1.3 (3.06x vs 2.70x, +14%, dentro del límite de 25% por evento).
  Ninguna versión empeoró >25% contra su padre.
- **Evento no independiente:** es la continuación del mismo
  desapalancamiento de los eventos del 13–14 y 14–15 dic (el
  desapalancamiento es la salida forzada de posiciones apalancadas, es
  decir, abiertas con dinero prestado; tres ventanas seguidas del mismo
  episodio, con posiciones ya parcialmente liquidadas en los días
  anteriores). En simple: no es una prueba nueva y separada, es el
  mismo examen en su tercer día, así que contarlo como muestra nueva
  inflaría la confianza. Por eso **no se suma a la media geométrica
  como muestra independiente**; la media geométrica es el promedio
  multiplicativo de los factores de error (promedia "cuántas veces se
  pasó" en vez de sumar y dividir, para que un factor enorme no tape a
  los demás). Queda calificado descriptivamente, igual que el del 15
  dic.
- **No se declara ganadora ni cambia el default v1.2.** v1.3 quedó
  primera en nivel por tercer evento seguido, pero los tres son el
  mismo episodio y hoy todas sobrepredijeron por más (2.70x la mejor).
  v1.3 vs v1.3.1 sigue sin resolverse. Falta muestra de episodios
  independientes para aplicar la regla completa.

## Caveats (salvedades)

- Posiciones abiertas durante el propio movimiento también se liquidan
  y no estaban en el snapshot (infla lo real; aun así todas
  sobrepredijeron).
- La participación OKX en liquidaciones se aproximó con el 11.6% de OI
  del protocolo; la observada fue 3.4% en longs BTC (3.6% y 4.8% los
  días anteriores). Esto mueve el nivel absoluto, no el orden. Sigue
  abierta la pregunta de si OKX subreporta o su participación real
  cayó.
- Desde esta máquina Binance y Bybit no responden; el snapshot es
  OKX+Hyperliquid y por eso se normalizó a escala OKX.
- CoinGlass se leyó en vivo a las 20:07 (primera lectura 20:06); entre
  widgets y entre lecturas hubo diferencias por actualización rápida
  durante el rebote (BTC longs 24 h $158.74M en la tabla por moneda vs
  $158.75M en el desglose por exchange; shorts 24 h $133.23M a las
  20:06 → $138.72M a las 20:07).
- Extremo medido en velas de 15 minutos de OKX; el mínimo quedó $34 por
  debajo de $42,500, lo que sumó la banda $42,000 completa a lo
  predicho aunque el precio solo entró en su parte alta.

## Fuentes

- Snapshots y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-15_2000_v*.json`,
  `docs/protocolo-proxima-prueba-v12.md`).
- Extremo: API pública de velas de 15 minutos de OKX (BTC-USDT-SWAP),
  consultada 16 dic ~20:06 hora de Ciudad de México (96 velas, mínimo
  $42,466.4 vela 12:15, máximo $45,369 vela 19:30).
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura en
  vivo 16 dic 20:07 hora de Ciudad de México (BTC longs 24 h $158.74M,
  4 h $3.13M; desglose por exchange incluido arriba).
