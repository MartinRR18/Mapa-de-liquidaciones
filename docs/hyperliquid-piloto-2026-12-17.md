# Piloto Hyperliquid: apalancamiento real de posiciones BTC

Fecha: 2026-12-17, ~01:35–01:50 (hora de Ciudad de México). Solo investigación y prueba pequeña; no se tocaron las versiones congeladas v1–v1.3.1 ni se subió nada a GitHub. Solo se guardan agregados, sin direcciones de carteras.

## Qué endpoints públicos existen (verificado en vivo)

Todo por `POST https://api.hyperliquid.xyz/info`, sin clave ni firma:

- `metaAndAssetCtxs`: precio mark, funding y open interest por activo. En la prueba: BTC mark $45,206, OI 47,493.63 BTC ≈ **$2,147M** (una cara del mercado).
- `recentTrades` con `coin: BTC`: trades recientes e incluye las dos carteras de cada trade (`users`). Sirve para descubrir carteras activas, con sesgo fuerte a traders activos y market makers.
- Leaderboard público en `stats-data.hyperliquid.xyz/Mainnet/leaderboard` (~40 MB): **48,192 carteras** con valor de cuenta y rendimiento por ventana. La mediana de valor de cuenta es $117; las 100 carteras más grandes concentran 67.2% del valor total ($36,586M). Sirve como universo para escanear.
- `clearinghouseState` con `user: <cartera>`: posiciones perpetuas de esa cartera. Por posición BTC devuelve tamaño con signo (`szi`), precio de entrada (`entryPx`), valor de la posición, margen usado, apalancamiento declarado (`leverage: {type: cross|isolated, value}`), precio de liquidación (`liquidationPx`, a veces nulo) y PnL no realizado.
- `l2Book`: libro de órdenes, no necesario para esto.

Límites documentados: 1,200 de peso por minuto por IP. `clearinghouseState` pesa 2, así que el techo teórico es 600 llamadas/minuto (10/s). El resto de consultas `info` pesa 20. En el piloto se trabajó a ~5/s o menos, sin errores ni 429 en 500 llamadas.

## Muestra piloto

Dos muestras, BTC mark $45,206:

1. **Estratificada del leaderboard:** 300 carteras al azar, 30 por decil de valor de cuenta. Solo 20 tenían posición BTC, por $1.75M en total. Conclusión práctica: la gran mayoría de carteras del leaderboard no tiene BTC abierto en un momento dado, y una muestra pareja por deciles casi no captura notional, porque el dinero está concentradísimo arriba.
2. **Top 200 por valor de cuenta:** 33 con posición BTC, **$400.9M** de notional entre longs ($117.9M, 13 posiciones) y shorts ($282.9M, 20 posiciones). Eso es ~9.3% del OI de una cara contando ambas caras de la muestra. Sesgo evidente: ballenas, fondos y market makers; no representa al usuario típico ni a otros exchanges.

## Qué mostró la muestra (top 200, ponderado por notional)

- **Apalancamiento declarado:** solo **3.7%** del notional está en 1x–3x; 30.5% en 11x–20x y **64.1% en 21x–40x**. En longs, 12.5% en 1x–3x y 57.9% en 11x–20x. En shorts, 80.6% en 21x–40x.
- **Pero la distancia a liquidación es enorme:** promedio ponderado 75.5% del precio (longs 31.2%, shorts 92.2%), y **0% del notional con precio de liquidación estaba a menos de 10% del precio**. Nueve posiciones long ($10.9M) ni siquiera traen precio de liquidación.
- La explicación es el **margen cruzado**: 95.2% del notional es `cross`. El apalancamiento declarado es un ajuste de la posición, pero la liquidación depende de todo el saldo de la cuenta, que en estas carteras es gigante frente a la posición. Apalancamiento declarado alto no significa liquidación cercana.
- Apalancamiento efectivo posición/margen usado: 29.0x ponderado (longs 22.2x, shorts 31.8x), tampoco predice la distancia a liquidación en cuentas cruzadas grandes.

Comparación con el modelo: v1.2/v1.3 suponen que 65–68% del OI está en 1x–3x y que el apalancamiento determina la distancia de liquidación desde la entrada. En esta muestra de ballenas de Hyperliquid casi nada está declarado en 1x–3x, y sin embargo casi nada liquida cerca, por el margen cruzado. Las dos cosas pueden ser ciertas a la vez en poblaciones distintas: el modelo calibra contra liquidaciones reales de todo el mercado, donde quien truena cerca suele ser cuenta chica apalancada, no la ballena cruzada. La lección no es "la fracción baja está mal", es que **apalancamiento declarado y distancia a liquidación son variables distintas** y el mapa exacto debe construirse con el precio de liquidación real de cada posición, no con el apalancamiento declarado.

En la muestra estratificada (cuentas más chicas, $1.75M) el patrón fue intermedio: 0.1% en 1x–3x declarado, 60.5% en 6x–10x, 28.5% en 21x–40x, 86.8% cruzado, y 29.7% del notional con liquidación a menos de 2% del precio (concentrado en 4 shorts). Muestra demasiado chica para concluir, pero sugiere que las cuentas chicas sí liquidan cerca.

## Costo de un escaneo completo útil

- Universo leaderboard: 48,192 carteras. A 8 llamadas/s (bajo el techo de 10/s), son ~100 minutos; a 5/s, ~160 minutos. La referencia previa de ~1.5h por escaneo sigue siendo plausible.
- Pero no hace falta escanear todo cada vez: el notional está concentrado. El top 200 ya dio ~9% del OI en 42 segundos. Un escaneo del top ~5,000 por valor de cuenta tomaría ~10–17 minutos y probablemente cubriría la gran mayoría del notional con posición BTC, aunque eso hay que medirlo en la primera corrida completa, no suponerlo.
- Frecuencia útil para calibrar: una foto diaria alineada con el congelamiento de las 20:00 bastaría para comparar distribución real contra supuesta y para construir el mapa exacto de Hyperliquid de ese momento. Para que sirva como mapa en vivo habría que repetir cada pocas horas, porque las posiciones cambian; para calibración del modelo estimado, diario o incluso semanal alcanza.
- El cuello de botella no es cómputo, es el límite de ritmo por IP y los fallos intermitentes ya conocidos de Hyperliquid desde esta máquina (lecturas incompletas); hacen falta reintentos y registro de huecos, sin evadir límites.

## Limitaciones honestas

- **Un solo exchange.** Los usuarios de Hyperliquid no representan a OKX, Binance o Bybit: es población on-chain, con más ballenas y market makers. Calibrar el modelo global solo con esto cambiaría un supuesto por otro.
- **Margen cruzado vs aislado.** En cruzado, el precio de liquidación se mueve con el saldo total y con las demás posiciones de la cuenta; la foto de hoy no garantiza la distancia de mañana si la cuenta mueve fondos o abre otra posición.
- **Apalancamiento declarado ≠ efectivo ≠ distancia.** Ya se vio en la muestra: declarado 21x–40x con liquidación a 92% de distancia en shorts de ballenas.
- **Coberturas fuera de la foto:** una cartera puede estar cubierta en otro exchange o en spot; su liquidación aquí no implica venta forzada neta en el mercado.
- **Posiciones que no aparecen:** subcuentas y carteras fuera del leaderboard o sin actividad reciente pueden no estar en el universo; el leaderboard es una lista de cuentas con historial, no un registro garantizado de todas las posiciones.
- **Solo foto actual.** No hay forma de reconstruir las posiciones de los eventos ya calificados (14–16 dic); esto sirve para calibrar hacia adelante y para contrastar supuestos, no para recalificar el pasado.
- **Sesgo de la muestra piloto:** top 200 por valor de cuenta sobrerrepresenta ballenas. La distribución del notional total solo se conoce escaneando una fracción amplia y ponderando bien.

## Conclusión

Sí se puede conocer de verdad, posición por posición, el precio de liquidación, la entrada, el tamaño y el tipo de margen de las carteras de Hyperliquid, con API pública y a un ritmo que permite una foto diaria completa en ~1.5–2.5h o una foto de las carteras grandes en minutos. Eso da un mapa exacto de Hyperliquid y una referencia real para contrastar los supuestos del modelo estimado. No resuelve por sí solo la calibración global: es un exchange, con población sesgada, margen cruzado que desacopla apalancamiento de liquidación, y solo foto presente.
