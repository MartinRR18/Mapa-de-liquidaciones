# Calificación del segundo barrido limpio — mapa de liquidez BTC, 14–15 dic 2026

Calificado el 15 dic 2026 ~20:06 CST según `protocolo-proxima-prueba-v12.md`
y la decisión de Martin del 15 dic 13:38 CST (antes de ver el dato real):
escala 11.6% pre-registrada como principal, longs OKX efectivamente
reportados como sensibilidad, y el evento marcado **no independiente**
(continuación del mismo desapalancamiento del 13–14 dic), por lo que **no
se suma a la media geométrica como muestra independiente**. Sin cambiar
parámetros ni versiones congeladas. Modelo estimado, no órdenes reales.

## El evento

- Congelamiento: 14 dic 20:00 CST, BTC $45,543, cinco versiones
  (`datos/snapshots/mapa_snapshot_2026-12-14_2000_v*.json`), OKX +
  Hyperliquid, OI ~$3,623M. Fracción OKX del snapshot: **0.396**
  (verificada en los JSON: 0.39608–0.39617 según versión).
- Ventana: 14 dic 20:00 CST → 15 dic 20:00 CST.
- Extremo final (velas 15m OKX BTC-USDT-SWAP, 96 velas de la ventana):
  mínimo **$43,651.9 en la vela de las 00:45 CST del 15 dic**; máximo
  **$46,150 en la vela de las 06:30 CST** (+$607 sobre el congelamiento,
  en el rebote posterior). Barrido bajista: **−$1,891** ≥ $1,500 → evento
  limpio.
- Qué cambió vs la hoja preliminar: el mínimo final quedó algo más abajo
  que los $43,689 de las 00:56 CST conocidos en la mañana (−$1,854
  preliminar), pero **no bajó de $43,500**, así que las bandas barridas y
  lo predicho no cambian. El máximo del rebote en velas OKX ($46,150)
  quedó arriba de los ~$45,806 preliminares.
- Bandas barridas: longs en $43,500–$45,000 (se excluye la banda $45,500
  que contiene el precio del congelamiento; se incluye la parcial del
  extremo, $43,500), misma convención de siempre.

## Predicho (snapshot congelado, normalizado a escala OKX ×0.396)

| Versión | Crudo (OKX+HL) | Escala OKX |
|---|---|---|
| v1 | $697.8M | $276.4M |
| v1.1 | $198.9M | $78.8M |
| v1.2 | $106.3M | $42.1M |
| v1.3 | $86.4M | $34.2M |
| v1.3.1 | $99.4M | $39.4M |

Recalculado desde los snapshots congelados al cierre; consistente con la
hoja preliminar (`~/workspace/proactivity/evento-limpio-15dic-preliminar.md`).

## Real (CoinGlass, lectura en vivo 15 dic 20:06 CST)

Captura directa en coinglass.com/liquidations, ~6 min después del cierre;
ventanas móviles a la hora de lectura (la de 24 h cubre casi exactamente
la ventana del congelamiento, corrida 6 min).

- **24 h, solo BTC: longs $181.07M**, shorts $114.97M (total $296.04M,
  61.2% longs; el rebote a $46,150 liquidó muchos shorts). Equivalente
  OKX al 11.6% del protocolo: **$21.00M** (sensibilidad 10–13%:
  $18.11–23.54M).
- **4 h, solo BTC: longs $22.58M**, shorts $2.51M. Equivalente OKX al
  11.6%: **$2.62M**. La ventana de 4 h (16:06–20:06 CST) ya no captura el
  barrido de la madrugada; se reporta por separado, como manda el
  protocolo, y sus factores no son comparables con el de 24 h.
- Todo-cripto 24 h: $508.93M (longs $324.33M); 4 h: $60.43M.
- Desglose BTC 24 h por exchange: Hyperliquid $117.02M (39.5%), Binance
  $83.98M (28.4%), Bybit $27.98M (9.5%), Gate $27.42M (9.3%), Bitget
  $15.51M (5.2%), **OKX $13.95M (4.7% del total; longs $8.73M, 4.8% de
  los longs BTC)**, HTX $4.61M, Aster $3.97M, Lighter $1.58M.

**Advertencia de escala (segundo evento seguido):** la participación real
de OKX en las liquidaciones BTC volvió a quedar muy por debajo del 11.6%
supuesto: **4.8% de los longs en 24 h** (ayer 3.6%). La calificación
principal usa el 11.6% pre-registrado, sin mover la portería, para que
ambos eventos sean comparables; la sensibilidad contra los longs OKX
efectivamente reportados ($8.73M) da factores ~2.41x mayores. El orden
entre versiones no cambia con la escala, porque el divisor es común.

## Nivel (principal, 24 h): factor = predicho / real eq. OKX

| Versión | Predicho OKX | Real eq. OKX | Factor | Sensibilidad 10–13% | Vs OKX real ($8.73M) |
|---|---|---|---|---|---|
| v1 | $276.4M | $21.00M | **13.16x** | 11.74–15.26x | 31.66x |
| v1.1 | $78.8M | $21.00M | **3.75x** | 3.35–4.35x | 9.03x |
| v1.2 | $42.1M | $21.00M | **2.01x** | 1.79–2.33x | 4.83x |
| v1.3 | $34.2M | $21.00M | **1.63x** | 1.45–1.89x | 3.92x |
| v1.3.1 | $39.4M | $21.00M | **1.87x** | 1.67–2.17x | 4.51x |

Todas sobrepredicen también en este evento. La más cercana a 1 en escala
logarítmica es la **v1.3 (1.63x)**, seguida de v1.3.1 (1.87x), v1.2
(2.01x), v1.1 (3.75x) y v1 (13.16x) — el mismo orden que en el evento
del 13–14 dic, con factores algo menores en v1.1–v1.3.1.

Nivel con ventana 4 h (real eq. OKX $2.62M): v1 105.5x, v1.1 30.08x,
v1.2 16.08x, v1.3 13.06x, v1.3.1 15.03x. No comparables: la ventana
corta no cubre el barrido; el orden entre versiones es el mismo.

## Dirección (separada del nivel)

Neto del snapshot congelado (arriba vs abajo, ±10%):

- v1: $1,295M arriba vs $1,068M abajo → inclinación al alza ✗
- v1.1: $399M vs $356M → alza (apenas fuera de la banda ±10%) ✗
- v1.2: $237M vs $191M → alza ✗
- v1.3: $170M vs $157M → dentro de ±10%, sin llamada clara —
- v1.3.1: $155M vs $181M → abajo ✓

El barrido fue a la baja: solo la v1.3.1 (asimetría LS) mantuvo la
inclinación bajista; v1/v1.1/v1.2 se voltearon arriba tras el primer
barrido y v1.3 no llamó. Contraste con el 13–14 dic, donde v1.1–v1.3.1
acertaron. El mapa marca combustible, no dirección; se reporta aparte.

## Lectura con la regla de Martin (no es decisión)

- Contra su padre en este evento: v1.2 mejora a v1.1 (2.01x vs 3.75x),
  v1.3 mejora a v1.2 (1.63x vs 2.01x, −19% de factor), v1.3.1 empeora a
  v1.3 (1.87x vs 1.63x, +15%, dentro del límite de 25% por evento).
  Ninguna versión empeoró >25% contra su padre.
- **Evento no independiente:** es la continuación del mismo
  desapalancamiento del 13–14 dic (ventanas consecutivas, posiciones ya
  parcialmente liquidadas en el primer evento). Por decisión de Martin
  del 15 dic 13:38 CST **no se suma a la media geométrica como muestra
  independiente**; queda calificado descriptivamente.
- **No se declara ganadora ni cambia el default v1.2.** v1.3 quedó
  primera en nivel por segundo evento seguido, pero ambos son el mismo
  episodio; v1.3 vs v1.3.1 sigue sin resolverse (1.63x vs 1.87x aquí,
  1.96x vs 2.15x ayer, y v1.3.1 fue la única que acertó dirección hoy).
  Falta muestra fuera de muestra de episodios independientes para aplicar
  la regla completa.

## Caveats

- Posiciones abiertas durante el propio movimiento también se liquidan y
  no estaban en el snapshot (infla lo real; aun así todas
  sobrepredijeron). El rebote a $46,150 liquidó $114.97M de shorts BTC
  en 24 h, que no entran en esta calificación de longs.
- La participación OKX en liquidaciones se aproximó con el 11.6% de OI
  del protocolo; la observada fue 4.8% en longs BTC (3.6% ayer). Esto
  mueve el nivel absoluto, no el orden. Queda abierta la pregunta de si
  OKX subreporta o su participación real cayó.
- Desde esta máquina Binance (451) y Bybit (403) no responden; el
  snapshot es OKX+Hyperliquid y por eso se normalizó a escala OKX.
- CoinGlass se leyó en vivo a las 20:06 CST; entre widgets hubo
  diferencias menores por actualización (shorts BTC 24 h $114.97M vs
  $114.96M).
- Extremo medido en velas 15m OKX; el mínimo quedó $152 arriba de
  $43,500, sin cambiar las bandas.

## Fuentes

- Snapshots y protocolo en `~/workspace/mapa-liquidez-btc/`
  (`datos/snapshots/mapa_snapshot_2026-12-14_2000_v*.json`,
  `docs/protocolo-proxima-prueba-v12.md`).
- Extremo: API pública de velas 15m de OKX (BTC-USDT-SWAP), consultada
  15 dic ~20:05 CST (96 velas, mínimo $43,651.9 vela 00:45 CST, máximo
  $46,150 vela 06:30 CST).
- Real: CoinGlass, https://www.coinglass.com/liquidations, lectura en
  vivo 15 dic 20:06 CST (BTC longs 24 h $181.07M, 4 h $22.58M; desglose
  por exchange incluido arriba).
