# Enmienda al protocolo de calificación — escala principal OKX directa

Decisión aprobada por Martin el **1 ene 2027**. Aplica **desde el
próximo evento limpio que se califique después de esta aprobación**
(incluido, si ocurre, el de la ventana en curso que cierra el
1 ene 2027 a las 20:00, hora de Ciudad de México).

**No es retroactiva.** La calificación del evento 30→31 dic 2026 ya
corrió la noche del 31 dic con el protocolo anterior
(`protocolo-calificacion-2026-12-17.md`) y queda exactamente como
se calificó. Ningún evento pasado se reescribe ni se recalifica con
la vara nueva.

En palabras simples: un **long** gana si el precio sube y un
**short** si baja; **liquidar** es que la casa de cambio cierra la
posición a la fuerza cuando se acaba el margen. Modelo estimado,
no órdenes reales.

## La vara nueva (reemplaza solo la escala principal)

- **Escala principal:** el real es la suma de liquidaciones BTC del
  lado barrido en el **feed directo público de OKX**
  (`rest_public_liquidation_orders`, instrumento BTC-USDT-SWAP),
  dentro de la ventana del evento **20:00 → 20:00** (hora de
  Ciudad de México), tomada del archivo deduplicado
  `datos/liquidaciones_okx_btc.jsonl` que mantienen el tablero y el
  respaldo horario silencioso aprobado el 30 dic 2026. Lo predicho
  se sigue bajando a escala OKX con la fracción OKX del interés
  abierto (OI, el total de contratos abiertos) del propio snapshot
  congelado, como hasta ahora.
- **Salvedad del feed:** OKX declara que su feed público no es el
  total de liquidaciones; es un **piso** (un mínimo verificado),
  no la cifra completa. Se rotula así en cada calificación.
- **CoinGlass queda como referencia:** se sigue capturando al
  cierre (24 h y 4 h, con desglose por exchange) como referencia
  del mercado completo y para comparar su atribución a OKX contra
  el feed directo. Ya **no** es la escala principal: en los
  eventos 29→30 y 30→31 dic, CoinGlass atribuyó a OKX 4.8 y 3.5
  veces menos, respectivamente, de lo que sumó el feed directo de
  la propia OKX en la misma ventana.
- **El 11.6% histórico queda como segundo conteo:** se sigue
  reportando para comparar con los eventos calificados con esa
  escala, nunca como principal y nunca retroactivo.

## Si el feed directo está incompleto

- Si el recolector/respaldo dejó un hueco de cobertura en la
  ventana (por ejemplo, rechazos 403 prolongados de OKX), la
  calificación lo declara: la escala principal se reporta como
  **piso parcial con cobertura incompleta**, indicando las horas
  sin cobertura, y no se sustituye en silencio por CoinGlass.
- Ante HTTP 429 o 403 no se evade el límite ni se reintenta en
  caliente; el respaldo horario es el reintento, y OKX retiene
  ~24 h, así que una pasada exitosa posterior rellena el hueco
  antes de calificar si aún está dentro de esa retención.

## Etapa 2 sin mezclar varas

- La etapa 1 (predicción congelada contra real) reporta el factor
  principal en la vara nueva, más CoinGlass como referencia y el
  11.6% como segundo conteo, cada uno rotulado.
- La etapa 2 (recalibrar cada estructura con toda la historia)
  **no mezcla escalas en una misma media geométrica** (el promedio
  multiplicativo del error). Mientras la historia previa esté en
  escala histórica 11.6%, el ajuste global comparable se sigue
  calculando en esa escala, y los factores en vara principal nueva
  se llevan como serie aparte hasta que haya eventos suficientes
  en la vara nueva para su propio ajuste global.
- Recalibrar no crea versión nueva ni aplica el objetivo sin
  decisión de Martin, como hasta ahora.

## Lo que no cambia

Todo lo demás del protocolo del 17 dic 2026 sigue vigente: evento
limpio ≥ $1,500 en la ventana 20:00 → 20:00, bandas de $500 con
la banda del congelamiento excluida y la parcial del extremo
incluida, nivel y dirección por separado, eventos continuación no
independientes fuera de la media geométrica, regla de aceptación
de Martin, y la sección «qué cambió durante la ventana» con el
colector horario.
