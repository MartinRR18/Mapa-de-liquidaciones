# v1.4 candidata y su prueba — 17 dic 2026

Plan aprobado por Martin el 17 dic 2026: corregir la medición
(`protocolo-calificacion-2026-12-17.md`), construir una v1.4
candidata en paralelo y probarla contra todos los eventos, sin
adoptarla ni cambiar el default v1.2 hasta que un evento
independiente la juzgue fuera de muestra. Código:
`src/mapa_liquidez_v14.py`; prueba reproducible: `src/prueba_v14.py`;
resultados: `datos/v14_prueba_resultados.json`.

En simple: un **long** gana si el precio sube, un **short** si baja;
**liquidar** es el cierre forzado cuando se acaba el margen. El
**factor** es predicho entre real: 1.00x perfecto, 2x predijo el
doble. **Nivel** es cuánto; **dirección** es hacia dónde. Se
reportan separados. Modelo estimado, no órdenes reales.

## Qué es la v1.4

Base v1.3 intacta en estructura y parámetros: fracción en
apalancamiento bajo 1x–3x de 68.1%, vida media de decaimiento 133h
y ventana de entradas 7.7 días (ajustados con Optuna el 11 dic),
pesos 5x–100x calibrados a mano el 5 dic, reparto 1x/2x/3x 25/35/40
supuesto a mano, margen de mantenimiento 0.4%, entradas desde OKX.

Dos cambios estructurales:

1. **Factor de realización = 0.96.** El mapa muestra la parte del
   nocional en cada banda que se espera que de verdad se liquide, no
   el total. No toda posición barrida truena: cierres voluntarios,
   depósitos de margen, liquidaciones parciales y coberturas no se
   ven en el modelo. Baja el nivel; no cambia la dirección.
2. **Masa muerta que regresa = 0.85.** El filtro de posiciones vivas
   (v1.1 en adelante) elimina posiciones cuyo precio de liquidación
   ya fue cruzado, pero repartía **toda** su masa entre las
   sobrevivientes. Tras un barrido eso infla a las sobrevivientes
   justo cuando el mercado ya se desapalancó. En v1.4 solo regresa
   el 85% de esa masa muerta; el resto se pierde, como un
   envejecimiento acelerado de lo ya barrido. Con 1.00 se recupera
   exactamente la v1.3. Este mecanismo sí puede mover la dirección,
   porque la masa muerta de longs y shorts es distinta.

Ambos parámetros se ajustaron **in-sample** (con los eventos ya
conocidos) por búsqueda en rejilla, regularizados hacia la madre
v1.3 igual que el Optuna regularizado que creó la v1.3. El ajuste
crudo sin regularizar dio realización 0.88 y masa muerta 0.90, pero
rompía la regla de aceptación (empeoraba >25% tres eventos donde la
v1.3 ya subpredecía) y sus parámetros eran inestables al dejar un
evento fuera. Solo realización: 0.86. Solo masa muerta: 0.15. Los
dos parámetros bajan el nivel y **se confunden entre sí**: con esta
evidencia no se puede separar cuánto hace cada uno
(identifiabilidad). Los valores del candidato (0.96 / 0.85) son
conservadores a propósito.

## Prueba: 7 unidades de evidencia

Los 6 eventos de calibración (reconstrucción de `optimizador.py`,
reales equivalentes OKX de la época) más el cluster 14–16 dic
contado como **un** episodio (media geométrica de los tres días),
con detalle por día. La reconstrucción de los congelamientos del
cluster reproduce el predicho de los snapshots congelados v1.3 con
error de −0.6%, +2.4% y +0.1%: el método de prueba es el mismo que
calificó esos días.

### Nivel (factor predicho/real)

| Evento | v1.3 | v1.4 |
|---|---|---|
| 3 dic | 1.06x | 1.00x |
| 4 dic | 0.65x | 0.61x |
| 6 dic squeeze | 0.78x | 0.73x |
| 7 dic bolsillo 48k | 1.14x | 1.08x |
| FOMC 9 dic | 1.76x | 1.65x |
| CPI 10 dic | 1.24x | 1.16x |
| Cluster 14–16 dic (1 episodio) | 2.06x | 1.93x |
| **Media geométrica (7 unidades)** | **1.16x** | **1.08x** |

Detalle del cluster, en las dos escalas. La histórica 11.6% es la
que se usó al calificar esos días; la de OKX real es la principal
desde el protocolo nuevo:

| Día | v1.3 (11.6%) | v1.4 (11.6%) | v1.3 vs OKX real | v1.4 vs OKX real |
|---|---|---|---|---|
| 14 dic | 1.95x | 1.83x | 6.28x | 5.90x |
| 15 dic | 1.67x | 1.55x | 4.01x | 3.74x |
| 16 dic | 2.70x | 2.52x | 9.25x | 8.62x |

Lectura honesta: la mejora es **chica**. Contra el real de OKX la
v1.4 seguiría sobreprediciendo entre ~3.7x y ~8.6x en ese episodio.
El factor de realización que haría falta para cerrar esa brecha
(~0.15–0.25) destrozaría los eventos de calibración, donde la v1.3
ya está cerca o subpredice. Eso sugiere que gran parte de la brecha
no es "posiciones que no truenan" en general, sino algo específico
de ese episodio o de la participación/reporting de OKX, y no se
arregla con un factor global sin sobreajustar.

### Dirección (separada del nivel)

Neto abajo/arriba al congelamiento del cluster (barrido a la baja
los tres días; >1 apunta abajo): 14 dic v1.3 1.46 → v1.4 1.47;
15 dic 0.93 → 0.92 (sin llamada clara en ambas); 16 dic 1.20 →
1.19. La v1.4 no cambia ninguna llamada de dirección.

### Leave-one-event-out

Reajustar dejando una unidad fuera y predecirla: realización
0.93–0.98, masa muerta 0.70–1.00. El factor del evento dejado fuera
mejora contra v1.3 en las 7 unidades, pero sigue lejos en el cluster
(2.02x contra 2.06x) y en el 4 dic (0.57x contra 0.65x). Estabilidad
razonable del parámetro de realización; la masa muerta es el
parámetro débil.

## Veredicto contra la regla de aceptación (in-sample)

- Media geométrica: mejora, 1.16x → 1.08x. ✓
- Ninguna unidad empeora >25% contra v1.3: ninguna. ✓
- Estabilidad leave-one-out: realización estable; masa muerta
  variable (0.70–1.00). Parcial. ~

Pasa la regla **en la muestra con la que se ajustó**, lo cual es
condición necesaria pero no suficiente: el ajuste crudo la rompía y
el regularizado la pasa por poco, con una mejora de nivel pequeña.
**No se declara ganadora, no se adopta y el default sigue siendo
v1.2.** La v1.4 queda candidata en paralelo.

## Qué falta para decidir

Un **evento independiente**, fuera de muestra —idealmente un
barrido en la otra dirección, hacia los shorts de arriba—,
calificado con el protocolo del 17 dic (principal contra OKX real).
Ahí la v1.4 debe congelarse a diario junto a las demás versiones
para tener snapshot previo; eso requiere extender el congelamiento
diario a la v1.4, decisión de Martin. El mapa exacto de Hyperliquid
(posiciones reales cartera por cartera) sigue siendo la vía de
fondo para ver el apalancamiento verdadero en vez de suponerlo; no
bloquea esta candidata.
