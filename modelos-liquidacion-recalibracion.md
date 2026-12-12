# Modelos de liquidación BTC (v1, v1.1, v1.2) y proceso de recalibración

_11 dic 2026. Modelo estimado, no órdenes reales: ningún mapa de este tipo
(Coinglass incluido) ve las posiciones reales de los exchanges; estima dónde
se liquidarían a partir del open interest medido y supuestos explícitos._

## La idea común

Todos los modelos hacen lo mismo en 4 etapas:

1. **Precio** actual (CoinGecko, respaldo OKX).
2. **Open interest medido** por exchange (OKX, Binance, Bybit, Hyperliquid,
   endpoints públicos). Desde la máquina de Charry solo OKX responde siempre
   (Binance HTTP 451 por geo-bloqueo, Bybit 403, Hyperliquid intermitente),
   así que los montos absolutos quedan subestimados; en la PC de Martin
   responden los cuatro.
3. **Distribución supuesta**: dónde entraron las posiciones (precio de
   entrada) y con qué apalancamiento. Aquí está casi toda la incertidumbre.
4. **Fórmula de liquidación** (exacta, margen de mantenimiento 0.4%):
   long = entrada × (1 − 1/apalancamiento + 0.004);
   short = entrada × (1 + 1/apalancamiento − 0.004).
   El OI se reparte 50/50 long/short y se agrupa en bandas de $500 dentro
   de ±10% del precio.

Ejemplo: un long 20x que entró en $58,900 se liquida en ~$56,191; uno 100x
en ~$58,547. Por eso el apalancamiento supuesto manda: a más apalancamiento,
más liquidaciones pegadas al precio.

## v1 (`mapa_liquidez.py`, 27 nov 2026)

- Entradas: velas 1H de OKX de las **últimas 24h**, ponderadas por volumen.
- Apalancamiento: solo **5x–100x**, pesos `LEV_WEIGHTS` calibrados el 5 dic
  contra el ratio de liquidaciones 4 dic / 3 dic (quedó 1.22 vs 1.27 real).
- Resultado histórico: sobrepredice el nivel por un orden de magnitud
  (15.6x en el FOMC, 18.1x en el CPI). La causa es estructural, no de pesos:
  sin tiers 1x–3x, todo el OI queda a distancia de liquidación corta, y la
  ventana de 24h concentra las entradas junto al precio.
- **¿Se recalibra la v1? No.** Ya se demostró el 5 dic que mover los pesos
  no cierra la brecha de nivel (solo arregló el ratio entre días). Su valor
  ahora es de **control**: queda congelada como línea base para que cualquier
  versión nueva tenga contra qué compararse. Recalibrarla sería maquillar un
  modelo cuya estructura ya se sabe insuficiente.

## v1.1 (`mapa_liquidez_v11.py`, 5 dic 2026)

Ataca la estructura, no los pesos:

- Entradas: **perfil de volumen de 7 días** (precio típico de cada vela),
  ponderado por ΔOI horario (las horas en que el OI creció pesan más) y
  decaimiento exponencial con vida media 72h; filtro de posiciones vivas
  (descarta las que ya se habrían liquidado).
- Apalancamiento: **1x–100x**, con fracción combinada 1x–3x de **45%**
  (elegida el 5 dic; 60% ajustaba mejor el nivel en el backtest, pero
  elegirla con los mismos datos usados para medir era sobreajuste).
- Resultado histórico: gana en nivel en todos los eventos, pero con sesgo
  consistente a sobrepredecir: errores 2.07x y 1.48x (backtest 3–4 dic),
  ~1.7x (squeeze 6 dic), 2.86x (bolsillo $48k, 7 dic), 4.5x (FOMC),
  3.6x (CPI). Media geométrica: **2.50x**.

## Recalibración → v1.2 (`mapa_liquidez_v12.py`, 11 dic 2026)

### Qué se movió y qué no

Un solo parámetro: la fracción de apalancamiento bajo 1x–3x,
`LOW_LEV_FRACTION`, de **0.45 a 0.65**. Todo lo demás intacto (ventana,
ΔOI, decaimiento, reparto 1x/2x/3x, pesos 5x–100x reescalados, fórmula).
Mover un parámetro con 6 eventos es defendible; mover seis sería sobreajuste.

### Cómo se eligió el 0.65

La sensibilidad del nivel a la fracción se midió en el backtest 3–4 dic
(30% → predicho ~1.43x el de 45%; 60% → ~0.66x), lo que da una curva de
escala g(f) ≈ ((1−f)/0.55)^1.32. Aplicándola a los 6 eventos:

| Fracción 1x–3x | Errores por evento (3d, 4d, 6d, 7d, FOMC, CPI) | Media geom. |
|---|---|---|
| 0.45 (v1.1) | 2.07, 1.48, 1.72, 2.86, 4.50, 3.57 | 2.50x |
| 0.60 | 1.36, 0.97, 1.13, 1.88, 2.96, 2.35 | 1.64x |
| **0.65 (v1.2)** | **1.14, 0.81, 0.95, 1.57, 2.48, 1.97** | **1.37x** |
| 0.70 | 0.93, 0.66, 0.77, 1.28, 2.02, 1.61 | 1.12x |
| 0.72 (óptimo puntual) | 0.85, 0.61, 0.70, 1.17, 1.85, 1.47 | 1.02x |

El óptimo matemático es ~0.72, pero se eligió **0.65** como paso regularizado:
las cifras reales tienen ruido propio (ventanas CoinGlass, participación de
OKX supuesta 11.6%), parte de la sobrepredicción FOMC/CPI puede venir del
movimiento gradual y no del apalancamiento, y saltar de 45% a 72% de una vez
con 6 eventos ruidosos es exactamente el sobreajuste que se evitó el 5 dic.
Si la v1.2 sigue sobreprediciendo fuera de muestra, el siguiente paso sería
0.70 con evidencia nueva, no de golpe.

### Estado tras la recalibración

- **v1**: congelada, control histórico. No se recalibra.
- **v1.1**: intacta, sigue corriendo en paralelo como comparación.
- **v1.2**: nueva versión por defecto para lecturas; su reloj fuera de
  muestra arranca hoy. La próxima prueba limpia (barrido ≥$1,500 tras un
  dato macro) se califica igual que la del FOMC/CPI, con protocolo escrito
  antes del evento.
- Corrida inaugural v1.2 (11 dic 11:17 CST, BTC $46,842, solo OKX):
  arriba $69M vs abajo $85M, imán leve hacia abajo; bolsillos de longs en
  $45,000 ($21.1M) y $44,500 ($17.7M).

## Idea de Martin: probar otra escala temporal

Tiene sentido como **estudio de ablación**: aislar qué ingrediente de la v1.1
hace el trabajo. La v1 usa ventana de entradas de 24h; la v1.1, 7 días con
ΔOI y decaimiento. Una variante "v1 con ventana 7d" (mismos pesos 5x–100x,
sin tiers bajos ni ΔOI) respondería: ¿cuánto del error de la v1 es la
ventana corta y cuánto la falta de apalancamiento bajo?

Predicción registrada antes de probarla: la ventana larga sola baja el nivel
predicho (entradas más dispersas, menos masa junto al precio) pero no lo
suficiente, porque sin 1x–3x todo el OI sigue liquidándose a ≤20% de
distancia. Si resultara al revés, la fracción baja importaría menos de lo
que creemos y habría que repensar la v1.2.

Diseño propuesto cuando Martin quiera: copiar v1 con `--horas 168`, correrla
en paralelo en el próximo evento limpio y calificarla con el mismo protocolo.
No se implementó todavía: es experimento, no reemplazo.

## Caveats que no cambian

- Entradas y apalancamiento son supuestos; entradas y apalancamiento se
  multiplican como si fueran independientes y en la realidad correlacionan.
- Posiciones abiertas durante el propio movimiento se liquidan sin estar en
  el snapshot: infla lo real frente a lo predicho.
- Participación de OKX en liquidaciones ≈ su participación en OI (11.6%
  supuesto; una lectura del 11 dic sugiere 11.2%).
- El mapa marca combustible, no dirección. La dirección se califica aparte.
