# Calificación del primer evento limpio — mapa de liquidez BTC, 13–14 dic 2026

Calificado el 14 dic 2026 ~20:07 CST según `protocolo-proxima-prueba-v12.md`,
sin cambiar parámetros ni versiones congeladas. Modelo estimado, no órdenes
reales. Es el primer evento limpio desde que empezaron los congelamientos
diarios el 11 dic, y la primera lectura fuera de muestra de v1.2/v1.3/v1.3.1
con snapshot congelado previo.

## El evento

- Congelamiento: 13 dic 20:00 CST, BTC $47,215, cinco versiones
  (`datos/snapshots/mapa_snapshot_2026-12-13_2000_v*.json`), OKX +
  Hyperliquid, OI ~$3,545M (OKX $1,528M + Hyperliquid ~$2,016M).
  Fracción OKX del snapshot: **0.4312** (verificada en los cinco JSON).
- Ventana: 13 dic 20:00 CST → 14 dic 20:00 CST.
- Extremo final (velas 15m OKX BTC-USDT-SWAP, 96 velas de la ventana):
  mínimo **$45,020 a las 16:45 CST del 14 dic**; no bajó de $45,000, así
  que las bandas barridas no se extienden. Máximo previo $47,880 a las
  20:30 CST del 13 dic (+$665). Barrido bajista: **−$2,195** ≥ $1,500 →
  evento limpio.
- Bandas barridas: longs en $45,000–$46,500 (se excluye la banda $47,000
  que contiene el precio del congelamiento; se incluye la parcial del
  extremo, $45,000), misma convención de la calificación FOMC/CPI.

## Predicho (snapshot congelado, normalizado a escala OKX ×0.4312)

| Versión | Crudo (OKX+HL) | Escala OKX |
|---|---|---|
| v1 | $766.8M | $330.6M |
| v1.1 | $297.7M | $128.4M |
| v1.2 | $170.6M | $73.6M |
| v1.3 | $131.0M | $56.5M |
| v1.3.1 | $143.9M | $62.0M |

Consistente con la hoja preliminar
(`~/workspace/proactivity/evento-limpio-14dic-preliminar.md`).

## Real (CoinGlass, lectura en vivo 14 dic 20:06–20:07 CST)

Captura directa en coinglass.com/liquidations, ~6 min después del cierre;
ventanas móviles a la hora de lectura (la de 24 h cubre casi exactamente
la ventana del congelamiento, corrida 6 min).

- **24 h, solo BTC: longs $248.53M**, shorts $20.26M (total $268.79M,
  92.5% longs). Equivalente OKX al 11.6% del protocolo: **$28.83M**
  (sensibilidad 10–13%: $24.85–32.31M).
- **4 h, solo BTC: longs $151.09M**, shorts $5.03M. Equivalente OKX al
  11.6%: **$17.53M** (sensibilidad 10–13%: $15.11–19.64M). La ventana de
  4 h (16:06–20:06 CST) captura la cascada de la tarde, no todo el
  barrido de 24 h; se reporta por separado, como manda el protocolo.
- Todo-cripto 24 h: $561.11M (longs $485.90M, 86.6%); 4 h: $272.29M.
- Desglose BTC 24 h por exchange: Hyperliquid $112.42M (41.8%), Binance
  $67.35M (25.1%), Gate $36.21M (13.5%), Bybit $24.19M (9.0%), **OKX
  $10.29M (3.8%; longs $8.95M, 3.6% de los longs BTC)**, Bitget $9.73M.
  En 4 h OKX fue $4.33M (2.8%; longs $4.07M).

**Advertencia de escala:** la participación real de OKX en las
liquidaciones BTC de este evento (3.6% de longs en 24 h, 2.7% en 4 h)
quedó muy por debajo del 11.6% supuesto en el protocolo (medido en OI el
5 dic) y fuera de la sensibilidad 10–13%. La calificación principal usa
el 11.6% pre-registrado, sin cambiar la regla tras ver el dato; pero si
se comparara contra los longs OKX efectivamente reportados ($8.95M), los
factores de nivel serían ~3.2x mayores (v1.3: 6.3x en vez de 1.96x). El
orden entre versiones no cambia, porque el divisor es común. Queda como
pregunta abierta si OKX subreporta liquidaciones o si su participación
real cayó; no se resuelve con un evento.

## Nivel (principal, 24 h): factor = predicho / real eq. OKX

| Versión | Predicho OKX | Real eq. OKX | Factor | Sensibilidad 10–13% |
|---|---|---|---|---|
| v1 | $330.6M | $28.83M | **11.47x** | 10.23–13.30x |
| v1.1 | $128.4M | $28.83M | **4.45x** | 3.97–5.17x |
| v1.2 | $73.6M | $28.83M | **2.55x** | 2.28–2.96x |
| v1.3 | $56.5M | $28.83M | **1.96x** | 1.75–2.27x |
| v1.3.1 | $62.0M | $28.83M | **2.15x** | 1.92–2.49x |

Todas sobrepredicen. La más cercana a 1 en escala logarítmica es la
**v1.3 (1.96x)**, seguida de v1.3.1 (2.15x), v1.2 (2.55x), v1.1 (4.45x)
y v1 (11.47x).

Nivel con ventana 4 h (real eq. OKX $17.53M): v1 18.86x, v1.1 7.33x,
v1.2 4.20x, v1.3 3.22x, v1.3.1 3.54x. Factores mayores porque la
ventana corta no cubre todo el barrido; el orden entre versiones es el
mismo que en 24 h.

## Dirección (separada del nivel)

Neto del snapshot congelado (arriba vs abajo, ±10%):

- v1: $1,292M arriba vs $1,267M abajo → leve inclinación al alza
  (−2.0% neto a la baja; dentro de la banda ±10%, sin llamada clara) ✗
- v1.1: $405M vs $513M → abajo ✓
- v1.2: $234M vs $294M → abajo ✓
- v1.3: $174M vs $254M → abajo ✓
- v1.3.1: $157M vs $279M → abajo ✓

El barrido fue a la baja: v1.1–v1.3.1 acertaron la inclinación; la v1 no.
El mapa marca combustible, no dirección; se reporta aparte.

## Lectura preliminar con la regla de Martin (no es decisión)

- Contra su padre en este evento: v1.2 mejora a v1.1 (2.55x vs 4.45x),
  v1.3 mejora a v1.2 (1.96x vs 2.55x, −23% de factor), v1.3.1 empeora
  levemente a v1.3 (2.15x vs 1.96x, +9.7%, dentro del límite de 25% por
  evento). Ninguna versión empeoró >25% contra su padre en este evento.
- Suma ilustrativa a los 6 eventos previos (media geométrica de 7, con
  los 6 primeros dentro de muestra para v1.2–v1.3.1): v1 ~10.03x,
  v1.1 ~2.66x, v1.2 ~1.51x, v1.3 ~1.15x, v1.3.1 ~1.17x. Es aritmética
  de referencia, no una recalificación formal de los eventos viejos ni
  una prueba leave-one-out.
- **Un solo evento no declara ganadora ni cambia el default v1.2.**
  v1.3 quedó primera en nivel en su primer examen fuera de muestra, pero
  con un factor ~2x (y ~6.3x contra OKX reportado), lejos del 1.05x
  dentro de muestra: el ajuste Optuna no se traslada intacto, como se
  esperaba. v1.3 vs v1.3.1 sigue siendo empate práctico (1.96x vs
  2.15x). Falta más muestra fuera de muestra para aplicar la regla
  completa (mejora geométrica en todos los eventos, ninguno empeora
  >25% vs padre, leave-one-out estable).

## Caveats

- Posiciones abiertas durante el propio movimiento también se liquidan y
  no estaban en el snapshot (infla lo real; aun así todas
  sobrepredijeron).
- La participación OKX en liquidaciones se aproximó con el 11.6% de OI
  del protocolo; la observada fue 3.6% en longs BTC (ver advertencia de
  escala). Esto mueve el nivel absoluto, no el orden.
- Desde esta máquina Binance (451) y Bybit (403) no responden; el
  snapshot es OKX+Hyperliquid y por eso se normalizó a escala OKX.
- CoinGlass se leyó en vivo a las 20:06–20:07 CST; entre widgets hubo
  diferencias menores por actualización (BTC longs 24 h $248.53M en la
  tabla por moneda vs $248.47M en el desglose por exchange).
- Extremo medido en velas 15m OKX; otros venues pueden marcar mínimos
  ligeramente distintos sin cambiar las bandas (el mínimo quedó $20
  arriba de $45,000).

## Fuentes

- Snapshots y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-13_2000_v*.json`,
  `docs/protocolo-proxima-prueba-v12.md`).
- Extremo: API pública de velas 15m de OKX (BTC-USDT-SWAP), consultada
  14 dic ~20:05 CST.
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura en
  vivo 14 dic 20:06–20:07 CST (BTC longs 24 h $248.53M, 4 h $151.09M;
  desglose por exchange incluido arriba).
