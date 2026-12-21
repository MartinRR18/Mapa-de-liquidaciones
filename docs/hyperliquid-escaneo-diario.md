# Escaneo exacto diario de Hyperliquid (serie medida)

Aprobado por Martin el 2026-12-20, junto con meter la v1.4 al
congelamiento diario. Es una serie de calibración en paralelo: no
reemplaza al mapa estimado ni toca las versiones congeladas.
Antecedente: `hyperliquid-piloto-2026-12-17.md`.

## Qué hace `src/hyperliquid_escaneo.py`

1. Descarga el leaderboard público (~48 mil carteras, ~40 MB) y toma
   el top N por valor de cuenta (`--top`, default 5,000).
2. Lee `clearinghouseState` de cada cartera a ritmo respetuoso
   (`--ritmo`, default ~6/s; el techo documentado es 1,200 peso/min
   por IP y cada lectura pesa 2, o sea 600/min = 10/s). Reintentos
   acotados (3) ante fallos transitorios; si aparece 429/rate limit
   se detiene y guarda parcial marcado `completo: false`, sin evadir.
3. Agrega solo posiciones BTC y guarda **solo agregados, nunca
   direcciones**: conteo y notional long/short, cobertura contra el
   OI de `metaAndAssetCtxs` (ambas caras), apalancamiento declarado
   por notional (1x–3x, 4x–10x, 11x–20x, 21x–40x, >40x), cross vs
   isolated, distancia ponderada a liquidación, % de notional con
   liquidación a <2%/<5%/<10% del mark, % sin `liquidationPx`, y
   bandas de $500 por precio de liquidación real dentro de ±15% del
   mark (comparables con el mapa estimado).
4. Salida atómica en
   `datos/historicos/hyperliquid_escaneo_<YYYY-MM-DD>.json` con hora
   de inicio/fin America/Mexico_City, mark inicial y final, OI,
   carteras leídas/fallidas y errores por tipo. Si el archivo del
   día ya está completo no se sobrescribe sin `--forzar`; un parcial
   sí se puede reemplazar en una corrida posterior del mismo día.

Duración estimada del top 5,000: ~14–15 min (5,000 lecturas a 6/s
≈ 14 min, más la descarga del leaderboard). La idea es correrlo
antes del congelamiento de las 20:00 para que la foto medida quede
alineada con las fotos estimadas de esa noche.

## Prueba inicial (2026-12-20 ~10:10 CST, top 100)

100/100 carteras leídas, 0 fallidas, 56 s en total (la descarga del
leaderboard domina en muestras chicas). Solo 11 con posición BTC:
2 long ($5.9M) y 9 short ($175.4M), cobertura 4.26% del OI de ambas
caras, 100% margen cruzado, 75.6% del notional declarado 21x–40x y
0% con liquidación a menos de 10% del mark (distancia ponderada
79.5% en shorts; los longs ni traían `liquidationPx`). Mismo patrón
del piloto: declarado alto, liquidación lejana, por margen cruzado.
La cobertura real del top 5,000 se mide en la primera corrida
completa, no se supone.

## Límites y sesgos (heredados del piloto)

- **Un solo exchange**, población on-chain con sesgo a ballenas y
  market makers; no representa a OKX/Binance/Bybit. Sirve como
  contraste medido de los supuestos, no como verdad global.
- **Margen cruzado:** el precio de liquidación se mueve con el saldo
  total y las demás posiciones de la cuenta; la foto envejece.
- **Apalancamiento declarado ≠ distancia a liquidación.** Por eso las
  bandas se construyen con el `liquidationPx` real, no con el
  apalancamiento.
- **Coberturas fuera de la foto** (otro exchange, spot) y carteras
  fuera del leaderboard o subcuentas pueden no aparecer.
- **Solo foto presente:** calibra hacia adelante; no reconstruye los
  eventos ya calificados.
- La fracción de apalancamiento bajo del modelo estimado sigue
  siendo un parámetro efectivo que imita colateral grueso; esta
  serie permite contrastarla con la distribución real de distancias,
  no sustituirla de forma literal.
