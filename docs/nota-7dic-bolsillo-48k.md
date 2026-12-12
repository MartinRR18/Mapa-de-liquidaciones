# Nota 7 dic 2026 — prueba del bolsillo de $48,000 y mapa de la mañana

## Qué pasó desde la línea base (6 dic, 17:30 CST, BTC $46,364)

- BTC subió hasta un máximo de sesión de $48,468 (alerta de las 01:56 CST
  del 7 dic), es decir un barrido de +$2,104 desde el precio de la línea
  base, entrando al bolsillo de shorts que la v1.1 marcaba en $48,000
  ($17.7M, escala OKX).
- No se sostuvo: perdió y recuperó los $48,000 varias veces en la madrugada
  y a las 06:57 CST perdió los $47,000 ($46,800). Sin noticia macro nueva;
  la Fed sigue en blackout antes del FOMC del 8–9 dic.

## Predicho en las bandas barridas ($47,000–$48,500, snapshot 6 dic 17:30)

Bandas de $500 con piso en la etiqueta (banda $48,000 = [$48,000, $48,500)).

- v1.1: $28.3M en shorts ($4.7M + $5.9M + $17.7M), escala OKX.
- v1: $177.2M en shorts ($65.7M + $32.8M + $78.7M), escala OKX.

## Real (preliminar, no es la calificación formal del protocolo)

Las fuentes no coinciden en cobertura, así que esto es orden de magnitud,
no veredicto:

- Blockmetric (BTC, por hora UTC): shorts liquidados el 7 dic de 00:00 a
  08:00 UTC ≈ $73.8M, más ~$11M en la hora de las 08:00 (inferido de su
  ventana de 4 h a las 09:01 UTC: $49.5M en shorts BTC). Total desde la
  línea base ≈ $85M en shorts BTC en todos los venues que sigue, con
  Binance muestreado (cota inferior). Equivalente OKX al 11.6% ≈ $9.9M.
- CoinGlass (vía su página BTC, 07:51 UTC): shorts BTC en 24 h $259.8M,
  pero esa ventana incluye el squeeze del 6 dic, así que no aísla anoche.
- Godric: OKX shorts BTC $42.0M en 24 h hasta las 10:00 UTC, también
  incluyendo el 6 dic; es cota superior de lo de anoche en OKX.

Lectura honesta: incluso tomando la cota más generosa, la v1 sobrepredijo
por un orden de magnitud; la v1.1 quedó en el orden correcto, probablemente
sobreprediciendo ~3x contra la estimación de Blockmetric. La calificación
formal sigue siendo la del protocolo pre-registrado para FOMC/CPI
(`protocolo-proxima-prueba-fomc-cpi.md`), con congelamientos el 8 y 9 dic
a las 20:00 CST. Ambas versiones siguen congeladas, sin tocar parámetros.

## Mapa fresco (7 dic, 07:30 CST, BTC $46,531 v1.1 / $46,591 v1)

Solo respondió OKX (OI $1,617M, +13% vs los $1,428M de anoche): montos
absolutos subestimados, modelo estimado, no órdenes reales.

v1.1: el tramo $47,000–$48,500 quedó casi vacío tras la prueba
($1.7M + $1.9M + $1.7M en shorts, contra $28.3M anoche en las mismas
bandas). Los bolsillos de shorts se corrieron arriba: $49,000 ($18.2M),
$50,500 ($13.8M), $50,000 ($13.2M), $48,500 ($11.7M). Abajo se formaron
bolsillos de longs más cerca: $44,500 ($19.1M), $42,000 ($17.7M),
$45,500 ($15.9M), $46,000 ($14.8M), $44,000 ($14.9M). Neto ±10%:
$129.9M abajo vs $74.8M arriba — inclinación hacia abajo más marcada que
anoche ($80.6M vs $61.6M), en parte porque el OI subió.

v1, para contraste: neto $579.8M abajo vs $551.6M arriba; sigue viendo
bolsillos enormes dentro del rango ($103.2M en shorts en $48,000) que la
v1.1 ya da por vacíos.

## Caveats

- Posiciones abiertas durante el propio movimiento también se liquidaron y
  no estaban en el snapshot.
- La participación de OKX en liquidaciones se aproxima con su participación
  en OI (11.6%, medida el 5 dic).
- El mapa marca combustible, no dirección: anoche el precio fue al bolsillo
  de arriba pese a que el neto inclinaba hacia abajo, igual que el 6 dic.
