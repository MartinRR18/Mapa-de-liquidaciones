# Calificación preliminar — evento 20→21 dic 2026

Ventana 2026-12-20 20:00 → 2026-12-21 20:00 America/Mexico_City.
Congelamiento BTC $45,952–$46,118 según versión (generación retrasada
20:10–20:13 por reintentos de Hyperliquid). Mínimo OKX 15m $44,423
(2026-12-21 14:15 CST). Barrido −$1,529 a −$1,695 según versión:
supera el umbral de evento limpio (≥$1,500). Primer evento con v1.4
en el congelamiento y primero bajo el protocolo del 2026-12-17.

## Predicho en bandas barridas, escala OKX

Bandas $500, excluye la del precio de congelamiento, incluye la
parcial del extremo ($44,000). Normalizado con la fracción OKX del
OI del propio snapshot (~0.399–0.401).

| Versión | Precio foto | Barrido | Bandas | Predicho OKX |
|---|---|---|---|---|
| v1 | $46,118 | −$1,695 | 44,000–45,500 | $381.0M |
| v1.1 | $46,118 | −$1,695 | 44,000–45,500 | $82.6M |
| v1.2 | $45,952 | −$1,529 | 44,000–45,000 | $43.8M |
| v1.3 | $45,978 | −$1,555 | 44,000–45,000 | $32.1M |
| v1.3.1 | $45,978 | −$1,555 | 44,000–45,000 | $35.7M |
| v1.4 candidata | $46,118 | −$1,695 | 44,000–45,500 | $33.0M |

Nota de comparabilidad: v1, v1.1 y v1.4 se generaron con BTC ya en
$46,118, así que su banda excluida es la de $46,000 y suman también
la banda $45,500; v1.2/v1.3/v1.3.1 excluyen la de $45,500. Es un
artefacto del retraso de generación, no del modelo.

## Dirección (neto ±10% del snapshot, abajo/arriba)

v1 1.16, v1.1 1.12, v1.2 1.20, v1.3 1.12, v1.3.1 1.39, v1.4 1.10.
Todas cargaban más abajo y el barrido fue hacia abajo; v1.4 queda
justo en el borde de ±10% (llamada débil). El mapa marca
combustible, no dirección.

## Real: lectura tardía, no de cierre

La captura de CoinGlass al cierre (20:05 CST) no se hizo: el barrido
cruzó el umbral por deriva gradual en la tarde y ninguna revisión lo
detectó como evento calificable. Lectura tardía 2026-12-21 23:28 CST
(CoinGlass BTC): longs liquidados 24h $68.11M, shorts $35.67M, sin
desglose OKX en la página leída. Esa ventana móvil ya no es la del
protocolo (excluye 20:00–23:28 del 20 dic e incluye 20:00–23:28 del
21 dic, con el rebote nocturno).

Solo como referencia histórica 11.6%: equivalente OKX ≈ $7.90M.
Factores predicho/real aproximados con esa lectura tardía:
v1 48.2x, v1.1 10.5x, v1.2 5.5x, v1.3 4.1x, v1.3.1 4.5x, v1.4 4.2x.
Orden igual que en el cluster 14–16 dic; v1.3 y v1.4 prácticamente
empatadas en nivel. No declarar ganadora: lectura tardía, un solo
evento, y v1.4 con una banda extra por el artefacto de generación.

Pendiente para cerrar la calificación: desglose OKX de CoinGlass
(escala principal del protocolo 17 dic) o aceptar la lectura tardía
etiquetada como tal.

## Qué cambió durante la ventana (colector horario)

Acordado con Martin el 2026-12-21: la foto de 24h se mantiene como
regla de medición, pero se reporta cómo cambió el mercado dentro de
la ventana, porque las posiciones entran y salen y la foto envejece.
Filas del colector (`datos/historicos/snapshots.jsonl`) más cercanas
a cada momento; Hyperliquid faltó en la fila del congelamiento, así
que no entra en la comparación. BingX excluido por serie sospechosa.
El colector no guarda volumen.

| Momento (CST) | BTC | OI OKX | OI OKX en BTC | Ratio L/S OKX | Cuentas long Bitget |
|---|---|---|---|---|---|
| 20 dic 20:00 (foto) | $46,059 | $1,399M | 30,374 BTC | 2.24 | 72.0% |
| 21 dic 14:00 (cerca del mínimo $44,423 de las 14:15) | $44,815 | $1,431M | 31,934 BTC (+5.1%) | 2.81 | 75.3% |
| 21 dic 20:00 (cierre) | $44,939 | $1,418M | 31,554 BTC (+3.9%) | 2.79 | 76.6% |

Bitget confirma el patrón: su OI en BTC subió ~5.0% foto→mínimo y
~7.0% foto→cierre. Gate subió más (+13.8% en BTC foto→mínimo);
se reporta pero no se usa para concluir, por posible efecto de venue.

Lectura: no hubo desapalancamiento neto. Mientras el precio caía,
el interés abierto medido en BTC **subió** y las cuentas se
inclinaron **más** a long (ratio OKX 2.24→2.81). Es decir, parte de
las posiciones de la foto se cerraron voluntariamente, agregaron
margen o fueron reemplazadas por longs nuevos entrando en la caída,
cuyas liquidaciones quedan por debajo de las bandas barridas. Eso
es consistente con que lo liquidado real quedara muy por debajo de
lo predicho por la foto estática, y es evidencia a favor de la
crítica de Martin: parte del error es cambio de estado durante la
ventana, no solo parámetros. Por eso este evento, además de tardío,
no debería recalibrar parámetros con el mismo peso que un evento
bien capturado; si entra a una recalibración, con etiqueta y menor
peso.
