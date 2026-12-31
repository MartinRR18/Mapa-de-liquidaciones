# Liquidaciones en tiempo real + centro de masa de liquidez

Fecha: 30 dic 2026. Investigación con web pública y prueba en vivo desde
esta VM (solo lectura, sin credenciales). No se recalibró el modelo.

## Resumen en una frase

OKX sí publica liquidaciones reales de BTC sin clave (REST con ~24 h de
historia y websocket en vivo) y ya quedó un recolector ligero guardándolas;
Hyperliquid no tiene feed global de liquidaciones; Binance y Bybit sí
tienen feed público pero desde esta VM están bloqueados (451/403) y no se
evade por proxy — eso solo correría en la PC de Martin. Con la foto v1.2
del 29 dic 20:00 el centro de masa quedó arriba en $50,753 y abajo en
$46,141, con tirón neto de +$211 (centro neto ligeramente arriba), y en
~12 h OKX ya absorbió de verdad 58.5% de la banda estimada 48,000 y
39.3% de la 48,500 (shorts), coherente con la subida a ~$48.8k.

## 1. Qué publica cada exchange (evidencia)

| Exchange | Feed público sin clave | Campos | Límites / trampas |
|---|---|---|---|
| **OKX** | REST `GET /api/v5/public/liquidation-orders?instType=SWAP&instFamily=BTC-USDT&state=filled` y WS canal `liquidation-orders` (`instType=SWAP`) en `wss://ws.okx.com:8443/ws/v5/public` | `bkPx` precio de bancarrota, `sz` tamaño **en contratos** (1 contrato = 0.01 BTC, `ctVal` verificado en `/public/instruments`), `posSide` long/short liquidado, `side` lado de la orden forzada (sell si era long), `ts` ms. Nocional = `sz × 0.01 × bkPx` | REST retiene ~24 h (verificado 5 dic y 30 dic paginando). **OKX declara que el feed no representa el total de liquidaciones**: es un piso. WS y REST no coinciden del todo (cada uno trae eventos que el otro no, según terceros que los cruzan). |
| **Hyperliquid** | **No hay feed global.** Solo por cartera: WS `userEvents`/`userNonFundingLedgerUpdates` (máx. 10 usuarios distintos por IP) y REST `userFills` con bandera de liquidación en el fill | `px`, `sz`, `side`, `time`, `dir` (ej. liquidado long/short) por cartera | Reconstruir el total exigiría vigilar todas las carteras o muestrear trades→fills (método de rekt.in, ~1 cartera/2 s, incompleto y pesado contra el rate limit ~1,200 peso/min; el escaneo diario ya chocó con 429 el 29 dic). No viable como tape completo. Lo útil de HL ya lo tenemos: el escaneo top-5,000 da `liquidationPx` reales (foto de dónde liquidaría, mejor que el flujo). |
| **Binance** | WS `wss://fstream.binance.com/market/ws/!forceOrder@arr` (o `btcusdt@forceOrder`) | `o.S` lado de la orden forzada (SELL = long liquidado), `o.q` cantidad BTC, `o.ap` precio promedio de ejecución, `E`/`o.T` tiempo | **Muestreado: máximo 1 liquidación por símbolo por segundo** — en cascada subcuenta fuerte. Desde esta VM REST da 451; no se probó ni se evade. En la PC de Martin sí podría correr. |
| **Bybit** | WS `wss://stream.bybit.com/v5/public/linear`, topic `allLiquidation.BTCUSDT` (por símbolo, no hay topic global) | `T` ms, `s` símbolo, `S` lado, `v` tamaño BTC, `p` precio de bancarrota | Empuja cada 500 ms. **Ojo con `S`**: la doc/SDK dice Buy = long liquidado, pero quien opera el feed reporta empíricamente lo contrario (Sell = long, lado de la orden). Verificar con datos reales antes de usar el lado. Desde esta VM da 403; no se probó ni se evade. |

Fuentes: doc oficial Binance (All Market Liquidation Order Streams),
rekt.in/sources (método por exchange, incl. "no hay stream global" en HL),
dev.to "What the public liquidation streams of Binance, OKX, Bybit and
Bitget do not tell you", markettrace.ai/methodology/liquidations y
marketlight.ai/methodology/liquidations (OKX parcial, `sz×ctVal×bkPx`),
docs de Hyperliquid vía Chainstack (límites WS). Prueba propia OKX
30 dic 2026 ~14:14 UTC: REST 200 sin clave, paginación `after=<ts>`
funciona, 1,016 eventos desde la foto del 29 dic 20:00 CDMX por $7.03M
(longs $2.1M, shorts $5.0M).

## 2. ¿Comparable con lo estimado por banda?

Sí, con tres cuidados:

1. **Escala**: la foto v1.2 de esta VM usa solo OI de OKX ($1,617M en la
   del 29 dic), así que estimado-por-banda vs real-OKX es manzana con
   manzana. Contra el mercado completo la masa estimada está
   subestimada (faltan Binance/Bybit/HL), igual que ya se sabe.
2. **Precio**: el mapa pone la masa en el precio de liquidación estimado;
   OKX reporta `bkPx` (bancarrota), cercano pero no idéntico al precio
   de ejecución ni al nivel que disparó. Asignar por banda de $500 con
   `floor(bkPx/500)` absorbe casi toda esa diferencia.
3. **Piso, no total**: como OKX no publica todo, "% absorbido" es un
   mínimo. Si marca 58%, se absorbió *al menos* eso de lo estimado
   (suponiendo que lo estimado fuera correcto, que es modelo).

Y la foto envejece: entran posiciones nuevas (en la prueba aparecieron
longs reales liquidados en bandas 48,000/48,500 donde la foto no tenía
masa long: posiciones abiertas después de la foto) y otras cierran sin
liquidarse. Por eso "restante = estimado − real" es cota de lectura,
no masa viva.

## 3. Centro de masa: fórmula e interpretación

Por lado (arriba = shorts, abajo = longs; nivel = centro de banda =
clave + $250, porque la clave es el piso de la banda):

```
centro_masa_lado = Σ(masa_banda × nivel_banda) / Σ(masa_banda)
momento_lado     = Σ(masa_banda × |nivel_banda − precio_foto|)   [USD·$]
tirón_neto_$     = (momento_arriba − momento_abajo) / (masa_arriba + masa_abajo)
índice_neto      = (momento_arriba − momento_abajo) / (momento_arriba + momento_abajo) ∈ [−1,1]
```

Lectura: el centro dice *dónde pesa* la masa de cada lado y el tirón
neto resume hacia qué lado pesa más el conjunto, ponderando masa **y**
distancia. No predice dirección: una masa lejana enorme infla el tirón
aunque un movimiento chico nunca la alcance. Por eso siempre se reporta
junto a (a) la banda imán de cada lado y (b) la masa dentro de
±1%/2%/3% del precio, que es la que un movimiento normal puede barrer.

### Valores con la última foto v1.2 (29 dic 20:00 CDMX, precio $48,174)

| | Arriba (shorts) | Abajo (longs) |
|---|---|---|
| Masa estimada | $126.0M | $132.9M |
| Centro de masa | **$50,753** (+$2,579 / +5.35%) | **$46,141** (−$2,033 / −4.22%) |
| Banda imán (centro) | $50,750 con $24.9M | $47,250 con $26.2M |
| Masa dentro de 1% / 2% / 3% | $3.4M / $10.9M / $21.1M | $14.3M / $40.5M / $61.3M |

Neto: masa arriba/abajo = 0.95x; **tirón neto +$211** (centro neto
ligeramente arriba); índice de momento +0.092. Interpretación honesta:
hay un poco más de masa abajo y mucho más cerca (el imán de longs está
a ~1.9% y hay $40.5M de longs dentro de 2%), pero el centro de arriba
está más lejos, y eso gana en el momento. En corto: abajo hay más
combustible cercano; arriba el centro de gravedad está más lejos. Son
dos lecturas distintas y conviene no colapsarlas en una flecha.

Tras restar lo absorbido real OKX (~12 h), el centro restante estimado
se mueve apenas: arriba $50,843, abajo $46,126, tirón +$211. La
absorción fue en bandas cercanas, que pesan poco en el momento.

## 4. Absorción: cómo mostrarla

Por banda y lado, tres números: estimado (foto), real acumulado OKX
desde la foto, % absorbido = real/estimado. En el tablero (pestaña
Mapa), diseño propuesto sin tocar parámetros:

- Barra de banda = estimado (como hoy); relleno sólido desde la base =
  real absorbido; etiqueta `58%` solo si real > 0. Si real > estimado,
  relleno completo + marca `>100%` (pasó masa nueva o el modelo
  subestimó esa banda; no es error de datos per se).
- Marcadores de centro de masa arriba/abajo (línea punteada) y del
  imán de cada lado; tirón neto e índice en el encabezado junto a
  masa arriba/abajo, con la leyenda "dónde pesa la masa estimada, no
  es predicción".
- Edad de la foto y del último evento real; aviso si el recolector
  lleva >15 min sin eventos nuevos (puede ser mercado quieto o
  recolector caído: decir "sin eventos desde HH:MM", no "en vivo").
- Etiqueta de escala: "real = solo OKX, piso; estimado = modelo v1.2
  escala OKX".
- Vista de lectores (Pam/Pablo): centro de masa y absorción son
  *salidas*, no parámetros; aun así, mostrarlos a lectores es decisión
  de Martin, no se asume.

Actualización: recolector REST cada 60 s (1 petición en régimen, porque
solo pagina hasta lo ya guardado) basta para absorción por banda; el
websocket OKX daría segundos de latencia pero exige conexión permanente
y su tape tampoco es el total. Si algún día se quiere tape en vivo de
verdad, el cliente WS stdlib del laboratorio (`websocket_okx.py`) se
puede adaptar al canal `liquidation-orders` y cruzar con REST
deduplicando por (ts, lado, bkPx, sz).

## 5. Lo implementado (30 dic 2026)

- `src/recolector_liquidaciones_okx.py` — REST público sin clave,
  pagina hacia atrás 1 req/s hasta cubrir `--desde` (default: última
  foto v1.2 20:00), deduplica, agrega a
  `datos/liquidaciones_okx_btc.jsonl`. `--bucle N` repite cada N s
  (mín. 30). Ante 429 se detiene y reporta, no reintenta en caliente.
  **No** quedó instalado como cron/servicio: eso lo decide Martin
  (si se apaga >24 h, el hueco no se reconstruye por la retención).
- `src/centro_masa.py` — centro de masa, tirón neto, imanes, masa
  cercana y absorción por banda desde el JSONL; `--json` guarda el
  resultado (`datos/centro_masa_2026-12-29_v12.json` de la prueba).
- Prueba en vivo: 1,016 eventos / $7.03M desde la foto; segunda pasada
  idempotente (0 nuevos, 1 página). Absorción destacada: banda 48,000
  shorts 58.5% ($2.0M de $3.4M), 48,500 shorts 39.3% ($3.0M de $7.6M),
  47,500 longs 8.5% ($1.2M de $14.3M); resto de bandas 0% (el precio
  no llegó).

## 6. Pendientes / decisiones de Martin

1. ¿Correr el recolector en continuo (cron cada minuto o bucle) para
   que la absorción del tablero esté fresca? Sin eso, la absorción se
   actualiza solo cuando alguien corre el script (la retención de 24 h
   permite rellenar el día en curso).
2. ¿Mostrar centro de masa/absorción en la pestaña Mapa y a los
   lectores (Pam/Pablo)?
3. Binance/Bybit en la PC: sus feeds existen y la PC no está
   bloqueada; un recolector PC análogo daría el mercado casi completo
   (con el muestreo de Binance y la duda del lado en Bybit por
   verificar). Solo mientras la PC esté encendida, como el recolector
   de OI.
4. Hyperliquid: no perseguir tape global; seguir con el escaneo
   top-5,000 como fuente de niveles reales.
