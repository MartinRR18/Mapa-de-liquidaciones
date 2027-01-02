# Protocolo de calificación del mapa de liquidez BTC — desde el 17 dic 2026

> **Enmienda del 1 ene 2027** (aprobada por Martin ese día, sin
> retroactividad): la escala principal pasa al feed directo público
> de OKX, CoinGlass queda como referencia y el 11.6% histórico como
> segundo conteo, desde el próximo evento calificado después de la
> aprobación. El evento 30→31 dic 2026 quedó calificado con este
> protocolo anterior. Detalle:
> `protocolo-calificacion-2027-01-01-escala-okx-directa.md`.

Aprobado por Martin el 17 dic 2026 (~01:34, hora de Ciudad de México).
Reemplaza, **solo hacia adelante**, la escala principal del protocolo
anterior (`protocolo-proxima-prueba-v12.md`, 11 dic 2026). Nada de lo
ya calificado se reescribe: los eventos del 14, 15 y 16 dic quedan
como se calificaron, con el 11.6% como escala principal de su época.

En palabras simples: un **long** gana si el precio sube y un **short**
si baja; **liquidar** es que la casa de cambio cierra la posición a
la fuerza cuando se acaba el margen. Calificar es comparar lo que el
mapa estimó que se liquidaría en las zonas barridas contra lo que de
verdad se liquidó. Modelo estimado, no órdenes reales.

## El cambio: la vara principal ya no supone el 11.6%

- **Escala principal nueva:** el real es lo que **OKX realmente
  reportó** en el desglose por exchange de CoinGlass (liquidaciones
  BTC del lado barrido, ventana 24 h; la de 4 h se reporta aparte).
  Lo predicho se sigue bajando a escala OKX con la fracción OKX del
  OI del propio snapshot congelado. Ya no se supone que OKX concentra
  una fracción fija de las liquidaciones del mercado.
- **Por qué:** el 11.6% era la participación de OKX en el interés
  abierto (OI, el total de contratos abiertos) medida una sola vez
  en la PC de Martin el 5 dic 2026, y se usaba como si fuera su
  participación en liquidaciones. En los tres eventos limpios OKX
  reportó solo 3.6%, 4.8% y 3.4% de los longs BTC liquidados: el
  supuesto estaba unas tres veces arriba de forma consistente y hacía
  ver los factores de error más chicos de lo que son contra el real
  de OKX. Medir contra el OKX real deja de esconder ese error.
- **El 11.6% queda como referencia histórica:** se sigue reportando
  como segunda cuenta para comparar con los eventos del 14, 15 y 16
  dic, que se calificaron con él como principal. Nunca se aplica
  retroactivamente ni se reescriben calificaciones pasadas.
- Si CoinGlass no trae desglose por exchange en la lectura de cierre,
  se dice plainly, se califica solo en la escala histórica 11.6% y la
  principal queda pendiente de esa lectura; no se inventa el real.
- El share de OI de OKX se puede refrescar corriendo el mapa o el
  recolector en la PC de Martin (donde Binance y Bybit responden),
  para los totales completos y eventos futuros, nunca retroactivo.
  Eso no sustituye el desglose de liquidaciones de CoinGlass.

## Lo que no cambia

- **Evento limpio:** barrido de **≥ $1,500 en una dirección** dentro
  de la ventana **20:00 → 20:00** (hora de Ciudad de México) desde
  un congelamiento diario. El extremo se verifica en velas de 15
  minutos de OKX (BTC-USDT-SWAP).
- **Bandas barridas:** bandas de $500 entre el precio del
  congelamiento y el extremo; se **excluye** la banda que contiene
  el precio del congelamiento y se **incluye** la banda parcial del
  extremo. Predicho = suma del lado liquidado en esas bandas, por
  versión, normalizado a escala OKX con la fracción OKX del OI del
  propio snapshot.
- **Nivel y dirección por separado.** Nivel: factor predicho/real
  (1.00x sería perfecto; gana el más cercano a 1 en escala
  logarítmica, es decir, contando "cuántas veces se pasó" en vez de
  la diferencia en dólares). Dirección: signo del neto ±10% del
  snapshot contra la dirección del barrido; dentro de ±10% se dice
  "sin llamada clara". El mapa marca combustible, no dirección.
- **Eventos continuación no independientes:** si un barrido es
  continuación del mismo desapalancamiento de un evento ya
  calificado (ventanas seguidas del mismo episodio), se califica y
  se registra, pero queda marcado **no independiente** y **no suma
  a la media geométrica** como muestra nueva. La media geométrica es
  el promedio multiplicativo de los factores de error entre eventos.
  Un cluster de días seguidos del mismo episodio cuenta como una
  sola unidad de evidencia, con el detalle por día reportado aparte.
- **Regla de aceptación de Martin** para que una versión nueva
  desplace a su madre: (1) la media geométrica del error de nivel
  mejora contando **todos** los eventos disponibles; (2) **ningún**
  evento empeora más de **25%** contra la versión madre (distancia
  logarítmica a 1); (3) parámetros estables en validación
  leave-one-event-out (reajustar dejando un evento fuera y predecir
  ese evento). Un solo evento no declara ganadora ni cambia el
  default. Las versiones congeladas no se tocan: los cambios entran
  en una versión nueva en paralelo.
- **Ajuste in-sample etiquetado:** todo parámetro ajustado con
  eventos ya conocidos se declara in-sample. La adopción de una
  candidata la decide un evento **independiente**, fuera de muestra,
  calificado con este protocolo.

## Salvedades que se arrastran

- Posiciones abiertas durante el propio movimiento también se
  liquidan y no estaban en el snapshot (infla lo real).
- Desde esta máquina Binance y Bybit no responden; los snapshots son
  OKX + Hyperliquid cuando responde, y por eso se normaliza a escala
  OKX. Las entradas se siguen estimando desde OKX como proxy.
- Queda abierta la pregunta de si OKX subreporta liquidaciones o su
  participación real cayó; el protocolo nuevo no la resuelve, solo
  deja de suponerla.
- CoinGlass se lee en vivo cerca del cierre y sus ventanas son
  móviles a la hora de lectura; se anota la hora exacta.
