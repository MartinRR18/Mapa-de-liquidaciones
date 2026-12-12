# Propuesta general — Mapa de liquidez BTC (borrador vivo)

Martin + Charry, 11 dic 2026. Documento para ir puliendo; registra el
estado, la regla formal de aceptación, las variantes probadas y la ruta
hacia la v2.

## 1. Estado actual

Versiones congeladas como controles (no se tocan; cada mejora entra en
una versión nueva que corre en paralelo):

| Versión | Qué es | Error geo. 6 eventos |
|---|---|---|
| v1 | 24h entradas, tiers 5x–100x, pesos calibrados 5 dic | ~orden de magnitud alto |
| v1.1 | ventana 7d, perfil volumen, ΔOI, decaimiento 72h, 45% en 1x–3x | 2.44x |
| v1.2 | v1.1 con 65% en 1x–3x (recalibración 11 dic) | 1.38x |
| v1.3 | parámetros Optuna regularizados: 68.1% / vida media 133h / ventana 7.7d | 1.05x (in-sample) |

Eventos de referencia (liquidación real conocida, equivalente OKX):
3 dic, 4 dic, squeeze 6 dic, bolsillo $48k 7 dic, FOMC 9 dic, CPI 10 dic.
Motor de reconstrucción y optimización: `optimizador.py` (Optuna, TPE,
validación cruzada leave-one-event-out). Archivo histórico de variables:
`recolector_datos.py` corriendo cada hora (precio, OI de 6 venues,
ratios LS OKX/Bitget) + backfill OKX 30 días en `datos_historicos/`.

## 2. Regla formal de aceptación (propuesta de Martin, 11 dic)

Una versión nueva se adopta solo si, contra **todos** los eventos
disponibles (no solo el reciente):

1. La media geométrica de error de nivel mejora contra su padre.
2. Ningún evento individual empeora más de 25% relativo contra su padre
   (si acierta lo nuevo rompiendo lo viejo, es sobreajuste).
3. Los parámetros son estables en validación cruzada leave-one-out.

Pasar el backtest es necesario, no suficiente: la validación real es el
próximo evento limpio fuera de muestra, con protocolo escrito antes.

## 3. Variantes estructurales probadas (ablaciones, 11 dic)

Cada variante cambia una cosa respecto a la v1.2. Detalle y código en
`variantes.py` / `variantes_resultados.json`.

| Variante | Geo | Veredicto |
|---|---|---|
| A parámetros Optuna | 1.05x | **PASA** (peor evento 0.88x vs base) |
| B apalancamiento según edad | 1.52x | No pasa |
| C asimetría LS (tilt 0.15) | 1.35x | No pasa: mejora los 3 eventos de shorts, rompe 3–4 dic (longs) |
| D velas 15m | 1.43x | No pasa: sin ganancia |
| A+B | 1.10x | Pasa, pero peor que A sola |
| A+C, A+B+C, A+B+C+D | 1.01–1.17x | No pasan la regla (rompen eventos viejos) |
| E más venues (Bitget/BingX/Gate) | — | No reconstruible: sin OI histórico público; efecto de escala en vivo |

Lecturas: la v1.3 = variante A. La asimetría LS tiene señal real del
lado short pero el tilt elegido a mano es demasiado fuerte o la
dirección del lado long es otra; candidata a refit con Optuna (tilt
como parámetro) antes de descartarla. Edad-apalancamiento y velas finas
no aportan con los coeficientes probados (también elegidos a mano, no
ajustados). Bitunix no expone OI en su API pública: fuera por ahora.

## 4. Identificabilidad (objeción de Martin, 11 dic)

Ajustar contra totales liquidados no identifica la distribución
verdadera de apalancamiento: distribuciones distintas producen totales
parecidos en un evento dado. Que la v1.3 dé 1.05x no prueba que 68% del
OI esté en 1x–3x. Los 6 eventos con distancias/direcciones distintas
restringen la forma, pero la evidencia sigue indirecta. La verdad de
terreno es Hyperliquid (posiciones por wallet con precio de liquidación
exacto): ver v2.

## 5. Ruta v2 (pendiente, acordado dejar para después)

- **Mapa exacto Hyperliquid**: enumerar wallets activas y leer
  `clearinghouseState` (posición, entrada, precio de liquidación).
  Necesita: lista de wallets (desde el leaderboard/explorador o
  escaneando fills), cliente con rate-limit respetuoso, escaneo
  periódico (referencia externa: ~1.5h por escaneo completo), y
  almacenamiento de snapshots. Con eso: distribución real de distancias
  de liquidación para calibrar los supuestos de los demás venues.
- **Ramificación y poda**: cada propuesta estructural como bandera;
  variante = combinación de banderas + parámetros; registro de variantes
  (v1.2.1, v1.3.2…) con su combinación exacta; poda de variantes
  dominadas en todos los eventos por otra más simple; población viva
  pequeña (≤12).
- **Algoritmo genético**: cruzar banderas de las mejores variantes y
  mutar parámetros vía Optuna; fitness = error geométrico con
  penalización por evento degradado (regla formal) y por complejidad;
  fitness con leave-one-out para no memorizar los 6 eventos. Gana
  sentido cuando haya más eventos y más histórico del recolector.
- **Más eventos**: cada evento limpio nuevo (barrido ≥$1,500 tras dato
  macro) se agrega al registro con protocolo previo; el recolector
  horario acumula las variables que no tienen historial público.

## 6. Infraestructura

- Máquina de Charry (11 dic): 4 vCPU, 7.8 GiB RAM, 150 GB disco
  (148 GB libres). Sobra para el modelo, Optuna y el recolector; el
  escaneo Hyperliquid v2 es trabajo de red/tiempo, no de cómputo.
- GitHub: pendiente de conectar. Recomendación: repo en la cuenta
  personal de Martin con acceso limitado a ese repo (la conexión de
  Muse pide seleccionar repositorios), en vez de cuenta aislada: menos
  fricción, el historial queda bajo su control y se revoca en un clic.
  Cuenta aislada solo si quiere separar identidad del proyecto.
