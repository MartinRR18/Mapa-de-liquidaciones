# Protocolo pre-registrado — próxima prueba fuera de muestra (FOMC/CPI, dic 2026)

Escrito el 6 dic 2026 ~19:45 CST, **antes** de la decisión del FOMC
(miércoles 9 dic) y del CPI (jueves 10 dic), para que la calificación
v1 vs v1.1 no se ajuste después de ver el resultado. Es la continuación
de `prueba-fuera-de-muestra-6dic.md`: ambas versiones siguen congeladas
en paralelo hasta el próximo evento limpio, sin tocar parámetros.

## Línea base ya preservada (6 dic, 17:30 CST)

Corrida de las 17:30 CST (BTC $46,364, CoinGecko; solo OI de OKX desde
esta VM: $1,428M), copiada a snapshots con fecha para que ninguna corrida
posterior la sobrescriba:

- `mapa_snapshot_2026-12-06_1730_v1.json` — neto ±10%: $541M abajo vs $400M arriba
- `mapa_snapshot_2026-12-06_1730_v11.json` — neto ±10%: $80.6M abajo vs $61.6M arriba

Lectura v1.1 de esa corrida: el rango $45,000–$47,500 quedó casi vacío
tras el squeeze del 6 dic (longs $6.1M en $45,000; shorts $4.7M–$5.9M por
banda hasta $47,500, escala OKX). Bolsillos reales: longs en $42,000
($19.7M) y $44,000 ($14.2M); shorts en $48,000 ($17.7M). Ambas versiones
inclinan el neto hacia abajo. Modelo estimado, no órdenes reales.

## Congelamientos programados

- **Martes 8 dic, 20:00 CST** — víspera de la decisión del FOMC.
- **Miércoles 9 dic, 20:00 CST** — víspera del CPI (y ya con la reacción
  al FOMC adentro).

Misma hora aproximada que el congelamiento del 5 dic (~20:12 CST) que se
calificó el 6 dic, para que las pruebas sean comparables. Cada
congelamiento corre `python3 mapa_liquidez.py` y
`python3 mapa_liquidez_v11.py` sin cambiar ningún parámetro (pesos de
apalancamiento calibrados, fracción 1x–3x de 45% en la v1.1, MM 0.4%,
reparto 50/50) y copia los JSON a
`mapa_snapshot_<fecha>_2000_v1.json` / `..._v11.json`. Sin mensaje a
Martin: las alertas de mercado las sigue llevando la revisión cada
15 minutos.

## Qué cuenta como evento limpio (definido antes)

- Desde el congelamiento hasta 24 h después del dato (FOMC el mié 9 o
  CPI el jue 10), el precio barre **≥ $1,500 en una dirección** desde el
  precio del congelamiento.
- Bandas barridas: las bandas de $500 entre el precio del congelamiento
  y el extremo alcanzado en la dirección del barrido.
- Predicho: suma, en el snapshot congelado, del lado liquidado en esas
  bandas (shorts si barrió hacia arriba, longs si hacia abajo), por
  versión, en escala OKX.
- Real: liquidaciones BTC del mismo lado según CoinGlass, reportando
  **por separado** la ventana de 4 h y la de 24 h alrededor del extremo;
  no se elige después la ventana que favorezca a una versión. Si solo
  hay cifra de todo cripto (no solo BTC), se marca como tal y no se
  declara ganadora en nivel solo con eso.
- Equivalente OKX de lo real: participación de OKX en el OI medida al
  congelar si responden las 4 venues; desde esta VM solo responde OKX,
  así que se usa la última medida en la corrida local de Martin
  (11.6%, 5 dic) como supuesto explícito, con sensibilidad 10–13%.

## Cómo se califica

- **Nivel** (métrica principal): factor de error = predicho / real
  equivalente OKX. Gana la versión cuyo factor quede más cerca de 1 en
  escala logarítmica, en ambas ventanas (4 h y 24 h) reportadas.
- **Dirección** (separada, nunca mezclada con nivel): signo del neto
  ±10% del snapshot vs dirección del barrido. El mapa marca combustible,
  no dirección; un acierto/fallo de dirección no compensa el nivel.
- **Predicción secundaria registrada**: si el precio se queda oscilando
  dentro de $45,000–$47,500 durante el FOMC sin barrido ≥ $1,500, la
  v1.1 predice liquidaciones chicas en el rango (casi vacío) y la v1
  predice bolsillos grandes dentro del rango. Eso también se reporta,
  sin forzarlo como "evento limpio".
- Un solo evento no decide. El resultado se suma al backtest del 3–4 dic
  (error de nivel ~1.75x v1.1 vs ~3.85x v1) y a la prueba del 6 dic
  (v1.1 $53M vs real estimado $20–48M equivalente OKX; v1 $370M).

## Caveats que se arrastran

- Posiciones abiertas durante el propio movimiento también se liquidan y
  no estaban en el snapshot congelado.
- La participación de OKX en liquidaciones se aproxima con su
  participación en OI.
- Desde esta VM los montos absolutos van subestimados (solo OKX); lo
  comparable es el factor de error por versión en la misma escala.

## Log de congelamientos

- 6 dic 17:30 CST: línea base preservada (snapshots arriba, hash
  verificado contra `mapa_hoy.json` / `mapa_hoy_v11.json`).
- 8 dic 19:57 CST (corrida programada 20:00, ejecutada ~3 min antes; sin reintentos, primer intento válido): congelamiento pre-FOMC, BTC $47,681 (CoinGecko); venues con OI: OKX $1,475.8M y Hyperliquid $2,217.0M (v1) / $2,217.1M (v1.1) — Binance 451 y Bybit 403, como siempre desde esta VM; v1.1 `entries_n`=168; snapshots `mapa_snapshot_2026-12-08_2000_v1.json` (generated 2026-12-09T01:57:04+0000) y `mapa_snapshot_2026-12-08_2000_v11.json` (generated 2026-12-09T01:57:16+0000), hashes verificados contra `mapa_hoy.json` / `mapa_hoy_v11.json`.
- 9 dic 19:59 CST (corrida programada 20:00, ejecutada ~1 min antes; sin reintentos, primer intento válido): congelamiento pre-CPI, BTC $49,015 (CoinGecko); venues con OI: OKX $1,557.2M (v1) / $1,557.8M (v1.1) y Hyperliquid $2,157.9M — Binance 451 y Bybit 403, como siempre desde esta VM; v1.1 `entries_n`=168; snapshots `mapa_snapshot_2026-12-09_2000_v1.json` (generated 2026-12-10T01:59:23+0000) y `mapa_snapshot_2026-12-09_2000_v11.json` (generated 2026-12-10T01:59:28+0000), hashes verificados contra `mapa_hoy.json` / `mapa_hoy_v11.json`.

## Nota de escala agregada el 9 dic 2026 ~12:29 CST (antes de calificar)

El protocolo se escribió el 6 dic suponiendo que desde esta VM solo
responde OKX, y por eso habla de predicción "en escala OKX". En el
congelamiento pre-FOMC del 8 dic también respondió Hyperliquid
(OKX $1,475.8M + Hyperliquid $2,217.1M = $3,692.9M; OKX = 40.0% del OI
del snapshot), así que las sumas crudas de bandas de ese snapshot están
en escala OKX+Hyperliquid, no OKX. Compararlas contra el equivalente
OKX de lo real (11.6%) inflaría el factor de error de ambas versiones
por ~2.5x. Corrección aritmética, sin tocar parámetros, umbrales ni
bandas: al calificar, normalizar lo predicho a escala OKX multiplicando
por la fracción OKX del OI del propio snapshot (0.400 en el del 8 dic),
o equivalentemente comparar contra el equivalente OKX+Hyperliquid de lo
real (30.8% según la corrida local de Martin del 5 dic: OKX 11.6% +
Hyperliquid 19.2%). Reportar cuál se usó. La misma normalización aplica
al snapshot pre-CPI del 9 dic según los venues que respondan esa noche.

Avance al 9 dic ~12:29 CST (no es la calificación; el extremo puede
extenderse con el FOMC): BTC llegó al menos a $50,574 (08:56 CST), un
barrido de +$2,893 desde el precio del congelamiento ($47,681), así que
el umbral de evento limpio (≥$1,500) ya se cumplió antes de la decisión.
Shorts predichos en bandas $48,000–$50,500: v1.1 $259.5M y v1 $921.0M en
escala del snapshot (OKX+Hyperliquid), equivalentes a $103.7M y $368.1M
en escala OKX. Si se incluye la banda $47,500 (parcialmente bajo el
precio del congelamiento): v1.1 $105.7M y v1 $468.9M en escala OKX;
reportar ambas lecturas al calificar. Dirección (separada del nivel):
neto ±10% del snapshot v1.1 $338M arriba vs $304M abajo (leve inclinación
hacia arriba, la dirección del barrido); v1 $1,121M arriba vs $1,480M
abajo (inclinación hacia abajo).

## Avance al 10 dic 2026 ~12:29 CST (no es la calificación)

El CPI salió en consenso (07:30 CST) y BTC cayó de forma gradual:
de $48,444.6 (07:26 CST, pre-dato) a un mínimo de $47,159.1 en la vela
15m de las 10:00 CST (OKX), sin ruptura de rango corto porque el piso
de la ventana 8h se fue corriendo hacia abajo ($47,478.8 → $47,159.1).
Desde el precio del congelamiento pre-CPI ($49,015) el barrido bajista
es de −$1,855.9, por encima del umbral de evento limpio (≥$1,500):
la pata del CPI también quedó activada, en dirección bajista, antes de
que cierre la ventana (24 h tras el CPI, 11 dic 07:30 CST). El extremo
puede extenderse todavía.

Longs predichos en bandas barridas $48,500–$47,500 (snapshot pre-CPI,
normalizado a escala OKX con fracción OKX 0.4192): v1.1 $48.5M,
v1 $238.4M. Incluyendo la banda parcial $47,000 (el mínimo cayó
dentro): v1.1 $56.6M, v1 $289.5M. Incluyendo en vez la banda ambigua
$49,000 (contiene el precio del congelamiento): v1.1 $55.2M,
v1 $295.2M. Dirección (separada del nivel): neto ±10% del snapshot
inclinado hacia abajo en ambas (v1.1 $388.8M abajo vs $270.0M arriba;
v1 $1,240.7M vs $1,196.0M, escala del snapshot), la dirección del
barrido. Falta lo real de CoinGlass (ventanas 4 h/24 h) en la
calificación formal del 11 dic 10:00 CST; no se declara ganadora aquí.
