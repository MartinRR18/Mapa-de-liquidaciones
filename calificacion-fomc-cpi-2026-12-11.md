# Calificación fuera de muestra FOMC/CPI — mapa de liquidez BTC v1 vs v1.1

Calificado el 11 dic 2026 ~10:00 CST según `protocolo-proxima-prueba-fomc-cpi.md`
(incluida la nota de escala del 9 dic), sin cambiar parámetros ni reglas tras ver
los datos. Modelo estimado, no órdenes reales.

## Snapshots y venues

Los cuatro snapshots existen; ningún congelamiento falló.

- Pre-FOMC, 8 dic 19:57 CST, BTC $47,681 (CoinGecko): OKX $1,475.8M +
  Hyperliquid $2,217.0M (v1) / $2,217.1M (v1.1). Binance 451, Bybit 403.
  Fracción OKX del OI del snapshot: **0.3996**.
- Pre-CPI, 9 dic 19:59 CST, BTC $49,015 (CoinGecko): OKX $1,557.2M (v1) /
  $1,557.8M (v1.1) + Hyperliquid $2,157.9M. Binance 451, Bybit 403.
  Fracción OKX: **0.4192**.
- Línea base 6 dic 17:30 CST (BTC $46,364, solo OKX $1,428M) leída; no se usó
  para calificar estas dos patas, como manda el protocolo.

Normalización aplicada (nota del 9 dic): lo predicho crudo está en escala
OKX+Hyperliquid; se multiplicó por la fracción OKX de cada snapshot para
compararlo contra el equivalente OKX de lo real (participación OKX supuesta
11.6%, corrida local de Martin del 5 dic, sensibilidad 10–13%).

## Pata FOMC — evento limpio al alza

- Ventana: congelamiento 8 dic 19:57 CST → 24 h tras la decisión del FOMC
  (9 dic 13:00 CST → 10 dic 13:00 CST).
- Extremo (velas 15m OKX BTC-USDT-SWAP): máximo **$51,126.6 el 9 dic 11:00 CST**
  (antes de la decisión; CoinGecko/CoinGlass marcan ~$50,990–$51,100).
  Barrido: **+$3,445.6** desde $47,681 ≥ $1,500 → **evento limpio**.
- Bandas barridas (principal): shorts en $48,000–$51,000.
  - v1: crudo $968.9M → **$387.2M escala OKX** (×0.3996)
  - v1.1: crudo $279.4M → **$111.7M escala OKX** (×0.3996)
  - Sin la banda parcial del extremo ($51,000, el máximo cayó dentro):
    v1 $368.1M, v1.1 $103.7M escala OKX.
  - Incluyendo la banda ambigua del congelamiento ($47,500, contiene $47,681):
    v1 $488.1M, v1.1 $113.7M escala OKX.
- Real (CoinGlass, vía prensa, solo BTC, shorts):
  - **24 h: $213.97M** (lectura publicada 9 dic 20:52 UTC; otra lectura 19:55 UTC
    da ~$214M y una pre-decisión ~15:40 UTC $223.67M — rango $214–224M).
    Equivalente OKX al 11.6%: **$24.8M** (sensibilidad 10–13%: $21.4–27.8M).
  - **4 h: no se encontró cifra CoinGlass solo-BTC de shorts en 4 h** en la
    prensa revisada. Contexto etiquetado, no CoinGlass BTC: registro propio de
    chartevidence.com (Binance/Bybit/OKX/Gate, todo cripto) suma $84.6M en shorts
    14:00–17:00 UTC del 9 dic; CoinGlass todo-cripto 24 h fue $471M ($318M shorts).
    Con cualquier proxy de 4 h el real es menor que el de 24 h, así que ambos
    factores de error suben y el orden entre versiones no cambia; no se declara
    ganadora en nivel solo con la ventana de 4 h.
- **Nivel (24 h, métrica principal): factor de error = predicho / real eq. OKX**
  - v1: 387.2 / 24.8 = **15.6x** (sensibilidad 13.9–18.1x)
  - v1.1: 111.7 / 24.8 = **4.5x** (sensibilidad 4.0–5.2x)
  - Ambas sobrepredicen; **v1.1 queda mucho más cerca de 1 en escala
    logarítmica** (|ln| 1.50 vs 2.75). Con las lecturas alternativas de bandas
    (sin $51,000 o con $47,500) el orden no cambia.
- **Dirección (separada):** neto ±10% del snapshot — v1.1 $338.2M arriba vs
  $304.2M abajo (escala snapshot): leve inclinación al alza, la dirección del
  barrido ✓. v1 $1,120.5M arriba vs $1,480.0M abajo: inclinación a la baja ✗.

## Pata CPI — evento limpio a la baja

- Ventana: congelamiento 9 dic 19:59 CST → 24 h tras el CPI
  (10 dic 07:30 CST → 11 dic 07:30 CST).
- Extremo (velas 15m OKX): mínimo **$46,156.4 el 11 dic 01:45 CST**, dentro de
  la ventana (la caída siguió después: $45,610.7 a las 09:00 CST del 11 dic,
  ya fuera de la ventana del protocolo, no cuenta).
  Barrido: **−$2,858.6** desde $49,015 ≥ $1,500 → **evento limpio**.
- Bandas barridas (principal): longs en $46,000–$48,500.
  - v1: crudo $873.4M → **$366.1M escala OKX** (×0.4192)
  - v1.1: crudo $172.3M → **$72.2M escala OKX** (×0.4192)
  - Sin la banda parcial del extremo ($46,000): v1 $327.4M, v1.1 $63.3M.
  - Incluyendo la banda ambigua del congelamiento ($49,000, contiene $49,015):
    v1 $423.0M, v1.1 $78.9M escala OKX.
- Real (CoinGlass, solo BTC, longs):
  - **24 h: ~$171–174M** ($171M leído ~20:57 UTC del 10 dic; $174.0M a las
    08:05 UTC del 11 dic, junto al extremo, agregado CoinGlass vía SigBTC, que
    además reporta a OKX con 11.2% de las liquidaciones, cerca del supuesto
    11.6%). Se usa $174M: equivalente OKX al 11.6% = **$20.2M**
    (sensibilidad 10–13%: $17.4–22.6M). Todo-cripto 24 h del 10 dic: ~$584M,
    mayoría longs (CoinGlass vía CoinMarketCap) — marcado como todo cripto.
  - **4 h: ~$14.4M longs BTC** derivados de la misma lectura CoinGlass
    ($16.9M total 4 h, 85% longs, 08:05 UTC 11 dic). Equivalente OKX ~$1.7M.
    La caída fue gradual durante más de un día, así que la ventana de 4 h
    captura solo una rebanada: factores ~43x (v1.1) y ~219x (v1). Se reporta
    sin elegirla ni descartarla: el orden entre versiones es el mismo que en 24 h.
- **Nivel (24 h):**
  - v1: 366.1 / 20.2 = **18.1x** (sensibilidad 16.2–21.0x)
  - v1.1: 72.2 / 20.2 = **3.6x** (sensibilidad 3.2–4.2x)
  - Ambas sobrepredicen; **v1.1 más cerca de 1 en escala logarítmica**
    (|ln| 1.28 vs 2.90). Lecturas alternativas de bandas no cambian el orden.
- **Dirección (separada):** neto ±10% inclinado a la baja en ambas —
  v1.1 $388.8M abajo vs $270.0M arriba ✓; v1 $1,240.7M vs $1,196.0M ✓
  (apenas). La dirección del barrido fue a la baja.

## Predicción secundaria

No aplica: hubo barrido ≥ $1,500 en ambas patas y el precio salió del rango
$45,000–$47,500; no se fuerza como evento limpio lo que ya lo fue por la regla
principal.

## Suma con la evidencia previa (sin decisión final por un evento)

- Backtest 3–4 dic: error de nivel ~1.75x v1.1 vs ~3.85x v1.
- Prueba 6 dic (squeeze): v1.1 $53M vs real estimado $20–48M eq. OKX; v1 $370M.
- Pata FOMC 9 dic: v1.1 4.5x vs v1 15.6x (24 h).
- Pata CPI 10–11 dic: v1.1 3.6x vs v1 18.1x (24 h).

En las cuatro lecturas la v1.1 queda más cerca en nivel y la v1 sobrepredice
por un orden de magnitud; en esta prueba, además, la v1.1 también sobrepredijo
(3.6–4.5x), más que en el backtest y el 6 dic. En dirección: v1.1 acertó en
ambas patas, v1 en una de dos — reportado por separado, porque el mapa marca
combustible, no dirección. Un solo evento (aquí, dos patas del mismo episodio
FOMC→CPI) no decide: ambas versiones siguen congeladas en paralelo salvo que
Martin decida otra cosa; no se propone cambiar parámetros como si ya estuviera
decidido.

## Caveats

- Posiciones abiertas durante el propio movimiento también se liquidan y no
  estaban en los snapshots congelados (infla lo real frente a lo predicho; aun
  así ambas versiones sobrepredijeron).
- La participación de OKX en liquidaciones se aproxima con su participación en
  OI (11.6% supuesto; la lectura del 11 dic sugiere 11.2% en liquidaciones).
- Las cifras reales vienen de CoinGlass vía prensa/agregadores, con lecturas
  que varían por hora de corte ($214–224M FOMC; $171–174M CPI); registros
  propios de terceros (blockmetric, godric, corvan) dan totales diarios
  distintos por cobertura — no se mezclaron con la cifra CoinGlass del protocolo.
- Extremos medidos en velas 15m de OKX; otros venues marcan extremos
  ligeramente distintos (~$50,990–$51,100 arriba), sin cambiar bandas salvo la
  parcial ya reportada en ambas lecturas.
- Desde esta VM Binance (451) y Bybit (403) no responden; los montos absolutos
  del snapshot son OKX+Hyperliquid y por eso se normalizó a escala OKX.

## Fuentes

- Snapshots y protocolo en `~/workspace/mapa-liquidez-btc/`.
- Extremos: API pública de velas 15m de OKX (BTC-USDT-SWAP), consultada 11 dic.
- FOMC 24 h BTC shorts $213.97M: https://www.tradingview.com/news/bloomingbit:5fbd50eff094b:0-bitcoin-falls-back-below-50-000-after-fed-rate-hike-crypto-liquidations-reach-471-million-in-24-hours/
  y https://www.kryptonews.com/2026/12/09/bitcoin-trades-below-50k-after-fed-rate-hike-as-liquidations-hit-273m/
  ($223.67M pre-decisión: https://www.cryptotimes.io/2026/12/09/bitcoin-price-regains-50k-as-337m-in-crypto-shorts-get-liquidated/)
- CPI 24 h BTC longs $171M: http://huayu.exchange/en/daily/blockchain-daily-2026-12-11
  y $174.0M / 4 h: https://test.sigbtc.pro/en/whale-trades
  (todo-cripto $584M: https://marketradarpk.com/news/bitcoin-falls-below-50000-fed-hawkish-hike/)
- Contexto 4 h FOMC (no CoinGlass, todo cripto): https://chartevidence.com/moves/2026-12-09
