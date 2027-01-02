# Mapa de liquidez BTC v1 — gratis, sin claves

Pregunta de Martin (27 nov 2026, 07:21 CST): ¿puedo crear mi propio mapa de
liquidez como el de Coinglass, tal vez más preciso, gratis?

Respuesta corta: sí, el mapa estimado sí; el mapa exacto solo en Hyperliquid
y con trabajo extra. Esta v1 es el mapa estimado, corriendo.


## Estructura del repo

- `src/` — código: versiones del modelo (`mapa_liquidez*.py`), gráfico
  de calor, optimizador Optuna, variantes/ablaciones, calibración,
  comparación y recolector histórico.
- `docs/` — documentos: propuesta general, hitos, protocolos de prueba
  pre-registrados, calificaciones y notas por evento.
- `datos/snapshots/` — congelamientos fechados de cada versión (la
  evidencia para calificar barridos fuera de muestra).
- `datos/historicos/` — series del recolector horario (OI por venue,
  ratios long/short, funding OKX 8h e Hyperliquid 1h desde el
  22 dic 2026) y backfills.
- `datos/` — datos de calibración y resultados de comparaciones.

Versiones v1 a v1.3.1 corren en paralelo; las congeladas no se tocan.
La v1.4 (17 dic 2026) es candidata en paralelo, sin adoptar: el
default del gráfico sigue siendo v1.2.
Regla de aceptación y estado: `docs/propuesta-general-y-variantes.md`.

## Cómo correrlo

Descomprime el zip y entra a la carpeta `mapa-liquidez-btc`. Solo
necesitas Python 3.8+; el mapa usa únicamente la librería estándar,
sin `pip install` y sin claves.

```bash
# macOS / Linux
cd mapa-liquidez-btc
python3 src/mapa_liquidez.py            # bandas de $500
python3 src/mapa_liquidez.py --band 250 # bandas más finas
```

```powershell
# Windows (PowerShell o cmd, dentro de la carpeta descomprimida)
py src\mapa_liquidez.py
py src\mapa_liquidez.py --band 250
```

En Windows, si `py` no existe, usa `python src\mapa_liquidez.py` (y si
eso abre la Microsoft Store, instala Python desde python.org marcando
"Add python.exe to PATH").

El script de calibración (`calibracion.py`) sí necesita dos paquetes
extra, solo si quieres reproducir el ajuste de pesos:

```bash
pip install -r requirements.txt   # scipy + numpy
python3 calibracion.py
```

Cada ejecución imprime precio, OI por exchange, tabla de bandas y resumen
arriba/abajo, y guarda `mapa_hoy.json`. Para actualizarlo solo, un cron
cada 5 min que lo ejecute (eso se agrega cuando Martin lo pida).

La **v1.1** (`mapa_liquidez_v11.py`) se corre igual y guarda
`mapa_hoy_v11.json`; el **gráfico mapa de calor** es `grafico.py`.
Ver secciones "v1.1 y comparación" y "Gráfico mapa de calor" abajo.

## Fuentes públicas y gratuitas (sin clave)

| Dato | Endpoint | Estado verificado 27 nov 2026 ~07:30 CST |
|---|---|---|
| Precio BTC | CoinGecko `/simple/price` | OK — $61,407 |
| OI OKX | `okx.com/api/v5/public/open-interest?instId=BTC-USDT-SWAP` | OK — 32,165 BTC ≈ $1,977M |
| OI Binance | `fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT` (+ `premiumIndex` para mark price/funding) | Bloqueado desde esta VM: "Service unavailable from a restricted location" |
| OI Bybit | `api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT` | Bloqueado desde esta VM (CloudFront por país) |
| OI Hyperliquid | POST `api.hyperliquid.xyz/info` `{"type":"metaAndAssetCtxs"}` | Bloqueado desde esta VM (403 / política de preparación); el endpoint es público y documentado |

Binance/Bybit pueden responder desde la computadora de Martin en México;
el script los intenta y sigue sin ellos si fallan, avisando.

## Qué es y qué no es

- **No son órdenes reales.** Ningún exchange centralizado publica el precio
  de liquidación de cada posición. Coinglass y los demás estiman con un
  modelo a partir de OI, precio y una distribución de apalancamiento
  asumida. Esta v1 hace lo mismo, con el modelo escrito en el código
  para que se pueda auditar y calibrar.
- **Modelo v1:** entradas repartidas por las velas 1H de OKX de las
  últimas 24h (ponderadas por volumen), apalancamientos 5x–100x con
  pesos en `LEV_WEIGHTS`, margen de mantenimiento 0.4%, OI repartido
  50/50 long/short. Los $M exactos por banda difieren de Coinglass; la
  dirección (más liquidez arriba o abajo) es la señal que aproxima mejor.
- **Snapshot 27 nov 07:37 CST (solo OKX, por el bloqueo de Binance/Bybit
  en esta VM):** BTC $61,367, OI OKX $1,981M. Mapa estimado: abajo
  (longs) $844M vs arriba (shorts) $785M — más liquidez abajo, misma
  dirección que el mapa agregado multi-exchange que Charry le pasó a
  Martin a las 07:14 CST (~$782M longs vs ~$309M shorts). Banda long
  más densa: $58,500 (~$143M); banda short más densa: $62,500 (~$130M),
  cerca del cluster $62,264–62,550 de ese mapa agregado. No compares
  los $ absolutos: este v1 solo ve OKX. El mapa de esa corrida está en
  `mapa_hoy.json`.
- **Precisión real en Hyperliquid (corrección a lo dicho en chat):**
  `clearinghouseState` es por wallet y sí devuelve `liquidationPx`
  exacto por posición, pero no hay un llamado global con todas las
  wallets. El mapa exacto exige enumerar las wallets con posición
  (snapshots del estado completo / stream de trades) y consultar cada
  una — Blocklens documenta ~1.5 h por escaneo completo. Esa es la v2;
  la v1 no pretende ser exacta ahí.

## Calibración (5 dic 2026) — ver `calibracion-lev-weights.md`

`LEV_WEIGHTS` se calibró contra las caídas reales del 3 y 4 dic 2026
(script reproducible: `calibracion.py`, datos en
`calibracion_datos.json`):

- **Pesos nuevos:** `{5: 0.140, 10: 0.125, 20: 0.230, 25: 0.130,
  50: 0.187, 100: 0.188}` (antes `{5: 0.08, 10: 0.18, 20: 0.27,
  25: 0.17, 50: 0.18, 100: 0.12}`).
- **Backtest (nocional long barrido, solo OKX, participación OKX
  estimada 10% del mercado):** 3 dic predicho $569M vs observado
  $145M (3.9x); 4 dic predicho $694M vs observado $184M (3.8x).
  Con los pesos viejos era 4.7x y 3.9x.
- **Lo que sí se corrigió:** el ratio 4dic/3dic predicho pasó de 1.05
  a 1.22 (observado 1.27) — el modelo ahora reproduce la *forma* de
  las dos caídas.
- **Lo que NO se corrigió (límite honesto):** el nivel. El modelo
  sigue sobreprediciendo el nocional barrido ~3.8x. Eso es
  estructural: con solo 24h de entradas y apalancamientos desde 5x,
  casi todo el OI queda "en riesgo" en caídas de −14%/−21%; el OI
  real tiene mucho apalancamiento bajo (1x–3x) y entradas más
  antiguas. No se maquilló con un factor de escala: la v1.1 deberá
  añadir tiers 1x–3x y/o un `OI_AT_RISK` explícito.
- **Dirección de la calibración:** el historial de liquidaciones
  observado es la verdad de terreno que calibra el mapa; el mapa no
  ajusta el historial. Nunca al revés.
- **Dato no disponible:** OKX solo retiene ~24h de liquidaciones
  ejecutadas (`/api/v5/public/liquidation-orders`): las del 3–4 dic
  ya no se podían recuperar el 5 dic a las 21:30 UTC, así que el
  objetivo fue el total de mercado × 10% de participación OKX
  (estimada del desglose por exchange del 4 dic).

## v1.1 y comparación (5 dic 2026) — ver `comparacion-v1-v11.md`

La v1.1 ataca el error estructural de nivel (~3.8x) sin tocar la v1,
que sigue intacta para comparar:

- **Cambios**: ventana de entradas de 7 días (`--dias`), precio típico
  (H+L+C)/3 por vela (perfil de volumen), peso por hora =
  volumen × f(ΔOI/OI) × decaimiento exponencial (vida media 72h),
  tiers 1x–100x con 45% del OI en 1x/2x/3x (probado 30/45/60%),
  filtro de posiciones vivas. Mismo MM 0.4%, LONG_SHORT 0.50,
  bandas $500 en ±10%, solo librería estándar.
- **Backtest 3–4 dic 2026** (mismo protocolo que la calibración,
  script `comparar.py`, datos `comparacion_datos.json`): error de
  nivel v1 3.93x/3.78x → v1.1 (45%) **2.07x/1.48x**; ratio 4dic/3dic
  v1 **1.22** vs v1.1 0.90 (observado 1.27); proporción de longs
  v1 97%/87% vs v1.1 99%/100% (observada 78%/84%). La v1.1 gana en
  montos $M, la v1 en forma entre días. La fracción baja (45%) se
  eligió in-sample con esos 2 puntos: la comparación out-of-sample
  será el próximo evento de liquidaciones.
- **Cómo correr cada versión y comparar:**

```bash
# macOS / Linux
python3 src/mapa_liquidez.py        # v1  -> mapa_hoy.json
python3 mapa_liquidez_v11.py    # v1.1 -> mapa_hoy_v11.json
python3 comparar.py             # backtest v1 vs v1.1 (3-4 dic 2026)
```

```powershell
# Windows
py src\mapa_liquidez.py
py mapa_liquidez_v11.py
py comparar.py
```

## Gráfico mapa de calor (`grafico.py`)

Mapa de calor estilo Coinglass: precio en el eje Y, tiempo en el X,
brillo morado→amarillo = intensidad estimada de liquidaciones, línea
de precio encima y barras del mapa actual a la derecha (longs abajo,
shorts arriba). Genera un HTML autocontenido (`mapa_calor.html`, solo
librería estándar, sin `pip install`) y lo abre en el navegador.

```bash
# macOS / Linux
python3 grafico.py                  # 24h, lógica v1.1 (default)
python3 grafico.py --version 1      # lógica v1
python3 grafico.py --horas 72       # más columnas horarias
python3 grafico.py --no-abrir       # solo genera el HTML
```

```powershell
# Windows
py grafico.py
py grafico.py --version 1
```

Cada columna reconstruye el mapa de esa hora (velas 1H OKX + serie
Rubik de OI); la columna actual usa el precio y el OI total en vivo
de las fuentes que respondan (en la PC de Martin, las 4), así que
cuadra con la corrida en vivo de la versión elegida. El brillo es
relativo dentro del gráfico, no comparable con otros gráficos ni con
Coinglass; la leyenda honesta va en el propio HTML. También es
importable: `from grafico import mostrar_mapa_liquidez`.

## Próximos pasos (cuando Martin diga que sí)

1. ✅ Calibrar `LEV_WEIGHTS` contra liquidaciones reales — hecho
   5 dic 2026 (ver sección Calibración arriba).
2. ✅ v1.1 con tiers 1x–3x, ventana 7 días, perfil de volumen, ΔOI
   y decaimiento — hecho 5 dic 2026 (ver sección v1.1 arriba).
   Pendiente: comparación out-of-sample en el próximo evento limpio,
   con ambas versiones congeladas.
3. Panel HTML auto-actualizable + alerta cuando el balance arriba/abajo
   se voltee o BTC pierda $60,000 (nivel que Martin ya sigue).
   (El gráfico `grafico.py` ya cubre la vista mapa de calor manual.)
4. V2 Hyperliquid exacto por escaneo de wallets, separado del estimado.

## Guía de archivos (actualizada 22 dic 2026)

### Código (`src/`) — todo corre con Python 3.8+, sin claves
En Windows usa `py src\<archivo>.py`; en Linux/macOS `python3 src/<archivo>.py`.

| Archivo | Qué hace | Cómo correrlo |
|---|---|---|
| `mapa_liquidez.py` | v1: entradas 24h, tiers 5x–100x. Control fijo sin recalibrar (alpha 0). | `py src\mapa_liquidez.py` |
| `mapa_liquidez_v11.py` | v1.1: ventana 7d, decaimiento 72h, masa lejana según parámetros vigentes (59.7% desde 22 dic 2026, actualización amortiguada; histórico 45%). | `py src\mapa_liquidez_v11.py` |
| `mapa_liquidez_v12.py` | v1.2: igual a v1.1 con más masa lejana (70.7% desde 22 dic 2026, amortiguado; histórico 65%). **Default del gráfico.** | `py src\mapa_liquidez_v12.py` |
| `mapa_liquidez_v13.py` | v1.3: parámetros vigentes (71.4% masa lejana, vida media 208h, ventana 7.98d desde 22 dic 2026; Optuna original 68.1%/133h/7.7d). | `py src\mapa_liquidez_v13.py` |
| `mapa_liquidez_v131.py` | v1.3.1: v1.3 + asimetría long/short (tilt 0.0096 desde 22 dic 2026; original 0.036). | `py src\mapa_liquidez_v131.py` |
| `mapa_liquidez_v14.py` | v1.4 CANDIDATA: base v1.3 + factor de realización 0.952 + masa muerta que regresa 0.861 (desde 22 dic 2026). No es default. Ver `docs/v14-candidata-y-prueba-2026-12-17.md`. | `py src\mapa_liquidez_v14.py` |
| `post_ajuste.py` | Etapa 2 del ciclo adoptado 22 dic 2026 (versión = estructura): recalibra v1–v1.4 con toda la historia (9 unidades desde la noche del 22 dic: cluster como una, evento tardío 20→21 peso 0.5, squeeze 21→22 peso 1.0 en escala histórica 11.6%), ajuste global + leave-one-out. Guarda `datos/post_ajuste_2026-12-22-noche.json` y `docs/post-ajuste-2026-12-22-noche.md`; no sobrescribe `datos/parametros_vigentes.json` (aplicar el objetivo lo decide Martin). Requiere numpy. |
| `parametros.py` | Lee `datos/parametros_vigentes.json` y entrega a cada versión su estado aplicado; si falta, cada script usa sus constantes históricas. No se corre solo. | — |
| `prueba_v14.py` | Prueba de la v1.4 contra los 6 eventos de calibración + cluster 14–16 dic (1 episodio), ajuste y leave-one-out. Guarda `datos/v14_prueba_resultados.json`. | `py src\prueba_v14.py` |
| `grafico.py` | Mapa de calor HTML de las últimas 24h. `--version 1\|11\|12\|13\|131`, `--no-abrir` para no abrir navegador. | `py src\grafico.py --version 12` |
| `hyperliquid_escaneo.py` | Escaneo exacto diario Hyperliquid: top 5,000 carteras por valor de cuenta, posiciones BTC reales agregadas (sin direcciones) en `datos/historicos/hyperliquid_escaneo_<fecha>.json`. `--top`, `--ritmo`, `--salida`, `--forzar`. Ver `docs/hyperliquid-escaneo-diario.md`. | `py src\hyperliquid_escaneo.py` |
| `recolector_datos.py` | Recolector horario (6 venues + ratios LS + funding vigente OKX intervalo 8h e Hyperliquid intervalo 1h con prima, crudos con su intervalo; normalizar al analizar, no comparar crudos). `--backfill` baja historial OKX. | `py src\recolector_datos.py` |
| `recolector_pc.py` | Recolector para PC: suma Binance y Bybit, escribe `snapshots_pc.jsonl`. Ver `docs/LEEME-recolector-pc.md`. | `py src\recolector_pc.py` |
| `fusionar_snapshots.py` | Fusiona serie principal y serie PC por hora (gana la fila con más venues). | `py src\fusionar_snapshots.py` |
| `indice_snapshots.py` | Regenera `datos/indice_snapshots.csv` desde los snapshots congelados. | `py src\indice_snapshots.py` |
| `optimizador.py` | Optimización Optuna de parámetros (requiere optuna; ver requirements). | `py src\optimizador.py` |
| `variantes.py` | Ablaciones A–E contra la regla de aceptación. | `py src\variantes.py` |
| `calibracion.py` | Calibración de pesos por tier (requiere scipy+numpy). | `py src\calibracion.py` |
| `comparar.py` | Compara versiones contra eventos conocidos. | `py src\comparar.py` |
| `recolector_liquidaciones_okx.py` | Liquidaciones REALES BTC de OKX (REST público sin clave, retención ~24h, es un piso: OKX no publica el total) a `datos/liquidaciones_okx_btc.jsonl`. Una pasada desde la última foto v1.2 o `--bucle 60`; ante 429 se detiene. Ver `docs/liquidaciones-tiempo-real-y-centro-masa-2026-12-30.md`. | `py src\recolector_liquidaciones_okx.py` |
| `centro_masa.py` | Centro de masa arriba/abajo + tirón neto + imanes + absorción real OKX por banda desde la foto (default última v1.2). `--foto`, `--precio-actual`, `--json`. | `py src\centro_masa.py` |

Cada versión del mapa imprime precio, OI por venue, bandas y resumen
arriba/abajo, y guarda `mapa_hoy*.json` en la raíz del proyecto.
Esquema vigente (22 dic 2026): versión = estructura; una versión
nueva solo entra si agrega un elemento estructural distinto. Cada
estructura se recalibra con toda la historia (etapa 2) y el estado
aplicado vive fechado en `datos/parametros_vigentes.json`; cada foto
guarda los parámetros con los que predijo.

### Datos (`datos/`)
- `datos/snapshots/mapa_snapshot_<fecha>_2000_v*.json` — congelamiento
  diario 20:00 CST de cada versión; evidencia inmutable para calificar.
- `datos/indice_snapshots.csv` — índice regenerado de todos los snapshots.
- `datos/historicos/snapshots.jsonl` — serie horaria del recolector.
- `datos/historicos/hyperliquid_escaneo_<fecha>.json` — foto diaria
  medida de posiciones BTC en Hyperliquid (solo agregados).
- `datos/historicos/snapshots_pc.jsonl` — serie horaria de la PC (si corre).
- `datos/historicos/okx_ls_ratio_1h.csv`, `okx_rubik_oi_1h.csv` — backfills OKX.
- `datos/parametros_vigentes.json` — estado aplicado fechado por estructura que leen los scripts vía `src/parametros.py` (regla amortiguada 22 dic 2026: v1 control, v1.1/v1.2 a mitad de camino, v1.3+ completo; objetivo completo en `objetivo_post_ajuste`).
- `datos/post_ajuste_2026-12-22.json` — resultados del post-ajuste del 22 dic 2026 (mañana, 8 unidades).
- `datos/post_ajuste_2026-12-22-noche.json` — post-ajuste de la noche del 22 dic 2026 (9 unidades, con el squeeze 21→22 dic; objetivo sin aplicar).
- `datos/calibracion_datos.json`, `comparacion_datos.json`,
  `variantes_resultados.json` — resultados de calibración/ablaciones.

### Documentos (`docs/`)
- `propuesta-general-y-variantes.md` — diseño, regla de aceptación, ablations.
- `hitos-y-rendimiento.md` — historia y errores por versión.
- `protocolo-calificacion-2026-12-17.md` — protocolo desde el 17 dic 2026: escala principal contra liquidaciones OKX reales de CoinGlass; el 11.6% queda como referencia histórica. **Enmienda vigente desde el 1 ene 2027** (`protocolo-calificacion-2027-01-01-escala-okx-directa.md`, aprobada por Martin ese día, sin retroactividad; el evento 30→31 dic quedó con la vara anterior): escala principal = feed directo público de OKX (piso, no total), CoinGlass como referencia del mercado completo y el 11.6% histórico como segundo conteo.
- `post-ajuste-2026-12-22.md` — etapa 2 del ciclo (mañana): recalibración de las seis estructuras con toda la historia, ajuste global y LOO.
- `calificacion-evento-2026-12-22.md` — etapa 1 del squeeze alcista 21→22 dic (máximo $49,577.9): nivel y dirección por separado, escala principal OKX real.
- `post-ajuste-2026-12-22-noche.md` — etapa 2 de la noche del 22 dic: recalibración con 9 unidades; objetivo sin aplicar al congelamiento.
- `integracion-parametros-2026-12-22.md` — aplicación amortiguada aprobada: valores por versión, régimen, Hyperliquid y v1 control.
- `v14-candidata-y-prueba-2026-12-17.md` — v1.4 candidata, parámetros, prueba y veredicto in-sample.
- `hyperliquid-piloto-2026-12-17.md` — piloto de posiciones reales: apalancamiento declarado vs distancia a liquidación.
- `hyperliquid-escaneo-diario.md` — diseño, ritmo, límites y sesgos del escaneo exacto diario (aprobado 20 dic 2026).
- `protocolo-proxima-prueba-v12.md` — protocolo anterior (11 dic 2026), con el que se calificaron los eventos del 14–16 dic.
- `calificacion-fomc-cpi-2026-12-11.md` — calificación FOMC/CPI.
- `modelos-liquidacion-recalibracion.md` — recalibración a v1.2.
- `LEEME-recolector-pc.md` — instalación del recolector en PC.
- Notas por evento (`nota-*.md`, `prueba-fuera-de-muestra-6dic.md`) y
  `historial-liquidaciones-btc.md` — contexto de cada barrido.
