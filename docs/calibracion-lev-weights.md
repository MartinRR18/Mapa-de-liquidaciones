# Calibración de LEV_WEIGHTS — 5 dic 2026

Calibración de los pesos de apalancamiento del mapa de liquidez BTC v1
contra las dos caídas limpias de esta semana (3 y 4 dic 2026).
Script reproducible: `calibracion.py` (usa scipy SLSQP, multi-arranque).
Datos intermedios: `calibracion_datos.json`.

## Respuesta corta a la pregunta de Martin

**El historial de liquidaciones es lo que calibra el mapa de liquidez,
no al revés.** El historial observado (cuánto se liquidó de verdad,
por exchange y por día) es la verdad de terreno: se compara con lo que
el modelo habría predicho y se mueven los pesos hasta que el modelo se
acerque. El mapa nunca se usa para "ajustar" el historial — el historial
es un hecho publicado (CoinGlass y otros agregadores) y no se toca.

## Pesos

| Lev | Antes | Después (λ=20) | Δ |
|-----|-------|----------------|---|
| 5x  | 0.08  | 0.140 | +0.060 |
| 10x | 0.18  | 0.125 | −0.055 |
| 20x | 0.27  | 0.230 | −0.040 |
| 25x | 0.17  | 0.130 | −0.040 |
| 50x | 0.18  | 0.187 | +0.007 |
| 100x| 0.12  | 0.188 | +0.068 |

Suman 1.0. No se tocaron las tiers (5x–100x), ni el margen de
mantenimiento (0.4%), ni `LONG_SHORT` (0.50).

## Método

1. **Reconstruir el estado del modelo antes de cada caída** con datos
   públicos de OKX (sin clave), porque el modelo solo ve OI de OKX:
   - Velas 1H `BTC-USDT-SWAP` (`/api/v5/market/history-candles`):
     24 velas por día. Ojo: en este endpoint `after=X` devuelve velas
     **más viejas** que X y `before=Y` velas **más nuevas** que Y; para
     el rango [inicio, fin) hay que pedir `after=fin&before=inicio−1ms`.
   - OI: `/api/v5/public/open-interest-history` devuelve **404** en
     todas sus variantes, así que el OI del inicio de cada día se
     estimó con la serie horaria de Rubik
     (`/api/v5/rubik/stat/contracts/open-interest-volume`, 720 puntos,
     funciona) dividida por el ratio rubik/swap medido en 6 anclas
     donde sí tenemos el OI swap directo: mediana **1.62**
     (rango 1.45–1.70).
2. **Objetivo (lo observado).** El blanco ideal —las liquidaciones
   ejecutadas reales solo de OKX— **no existe**: OKX solo retiene ~24h
   de `/api/v5/public/liquidation-orders` (verificado 5 dic ~21:30 UTC:
   con `after` = 4 dic 19:20, 18:20, 17:20, 15:20, 12:00, 06:00 y 00:00
   devuelve vacío; solo llega hasta el 4 dic 23:59). Fallback:
   totales de mercado × participación estimada de OKX.
   `OKX_SHARE = 0.10`, estimado del desglose por exchange del 4 dic
   (Binance $1,440M ≈ 39%, Hyperliquid ~$948M ≈ 26%, Bybit ~$500M
   ≈ 14%; resto 21% donde OKX es el mayor) y de la cuota de OI de OKX.
   Sensibilidad probada: 0.08 y 0.15.
3. **Simulación** con la lógica exacta de `build_map`: entradas =
   velas 1H del día previo ponderadas por volumen; long barrido si su
   precio de liquidación cae en [mínimo del día, apertura); short
   barrido si cae en (apertura, máximo del día]. MM 0.4%.
4. **Búsqueda regularizada:** minimizar
   Σ_día ln(pred/obs)² + λ·Σ(w−w0)², con w en [0.01, 0.60] y suma 1.0.
   Optimizador SLSQP con 13 arranques (el óptimo actual y 12 Dirichlet).
   λ recorre 0.5–50. **λ=20 elegido**: el menor movimiento que casa el
   ratio 4dic/3dic con lo observado sin perseguir el gap de nivel (que
   es estructural, ver abajo).

## Datos usados

| | 3 dic 2026 | 4 dic 2026 |
|---|---|---|
| Recorrido BTC (velas OKX 1H) | open $58,904, high $59,619, low $50,810, close $52,827 | open $52,827, high $53,610, low $41,541, close $45,463 |
| Caída desde apertura | −13.7% | −21.4% |
| OI swap OKX estimado a las 00:00 UTC | $1,785M (rubik $2,885M / 1.62) | $1,812M (rubik $2,928M / 1.62) |
| Liquidaciones mercado (CoinGlass) | $2,810M móvil 24h / ~$2,760M calendario; longs $2,190M (78%); BTC $1,790M, longs BTC $1,450M | $3,670M calendario / $3,930M móvil; longs $3,310M (84%); BTC $2,080–2,290M, longs BTC ~$1,835M (punto medio de 84% × rango) |
| **Objetivo OKX (× 0.10)** | **longs BTC $145M** | **longs BTC $184M** |

Fracción de OI long barrida por apalancamiento (entradas del día previo):

| Lev | 3 dic longs | 3 dic shorts | 4 dic longs | 4 dic shorts |
|-----|-------------|--------------|-------------|--------------|
| 5x  | 0.00 | 0.00 | 0.88 | 0.00 |
| 10x | 1.00 | 0.00 | 0.97 | 0.00 |
| 20x | 1.00 | 0.00 | 0.79 | 0.00 |
| 25x | 1.00 | 0.00 | 0.79 | 0.12 |
| 50x | 0.69 | 0.00 | 0.64 | 0.15 |
| 100x| 0.12 | 0.12 | 0.64 | 0.37 |

Lectura: el 3 dic las entradas estaban muy concentradas ($58,904–$60,157),
así que casi todo el apalancamiento ≥10x se barrió; el 4 dic las entradas
venían dispersas ($51,337–$59,504) y una parte sobrevivió. Por eso el ratio
4dic/3dic distingue los pesos: solo 5x y 100x barren relativamente más el
4 dic que el 3 dic, y el ajuste sube justo esos dos.

## Resultado del ajuste (backtest)

Nocional long BTC barrido, solo OKX:

| | Predicho (pesos viejos) | Predicho (pesos nuevos) | Observado OKX | Ratio nuevo |
|---|---|---|---|---|
| 3 dic | $678M (4.68x) | **$569M** | $145M | **3.93x** |
| 4 dic | $709M (3.86x) | **$694M** | $184M | **3.78x** |
| **Ratio 4dic/3dic** | 1.05 | **1.22** | **1.27** | — |

- Error log Σ ln(pred/obs)²: 4.206 (viejos) → **3.642** (nuevos).
- Proporción de longs predicha (longs / (longs+shorts) barridos):
  3 dic **97%** (observada mercado 78%); 4 dic **87%** (observada 84%).
  La del 4 dic queda bien; la del 3 dic queda alta porque el modelo no
  puede generar shorts en una caída (ver límites). No se forzó como
  parámetro: es una predicción del modelo, no un input.

Frontera de regularización (para que se vea por qué λ=20):

| λ | Error log | Movimiento total \|Δw\| | Pesos 5x / 100x | Ratio 4/3 |
|---|-----------|------------------------|-----------------|-----------|
| 0.5 | 1.565 | 1.295 | 0.248 / 0.600 (tope) | — |
| 2 | 1.669 | 1.182 | 0.308 / 0.483 | — |
| 5 | 2.054 | 0.988 | 0.301 / 0.375 | — |
| 10 | 3.000 | 0.560 | 0.206 / 0.261 | 1.51 (se pasa) |
| 15 | 3.435 | 0.364 | 0.162 / 0.212 | — |
| **20** | **3.642** | **0.269** | **0.140 / 0.188** | **1.22** |
| 50 | 3.990 | 0.105 | 0.103 / 0.146 | 1.11 |

Con λ ≤ 2 el ajuste empuja 100x cerca del tope (0.48–0.60) y
10x/20x/25x al piso (0.01); con λ=5, 10x y 25x siguen en el piso:
una distribución en U que no es creíble como apalancamiento
real — es sobreajuste a 2 puntos. Con λ=10 el ratio se pasa (1.51 vs
1.27). λ=20 es el punto donde el ratio casa (1.22 vs 1.27) con el menor
movimiento. Con 2 puntos y 6 pesos el ajuste es subdeterminado: estos
pesos son **una** solución razonable, no la única.

Sensibilidad a `OKX_SHARE` (pesos nuevos): con 0.08 el ratio pred/obs
es 4.91x (3 dic) y 4.73x (4 dic); con 0.15 es 2.62x y 2.52x. El gap de
nivel persiste en todo el rango: no es un artefacto del 10%.

## Qué no se pudo verificar

- **Liquidaciones ejecutadas reales de OKX del 3–4 dic**: el endpoint
  las borra a las ~24h; el 5 dic a las 21:30 UTC ya no devolvían nada
  anterior al 4 dic 23:59. El objetivo es por tanto mercado × 10%,
  una estimación, no un dato OKX.
- **La participación real de OKX (10%)**: estimada del desglose por
  exchange del 4 dic; OKX no publica su cuota de liquidaciones. El
  rango 8–15% no cambia la conclusión.
- **El OI exacto a las 00:00 UTC de cada día**: estimado vía rubik /
  1.62 (rango de anclas 1.45–1.70, ±~5%).
- **El print de $40,832.87** de Finnhub del 5 dic (mínimo intradía):
  no verificado, inconsistente con su propio cierre previo; no se usó.
- **Contrato OKX verificado** (para el cálculo de nocional, por si se
  usa el endpoint de liquidaciones en el futuro): BTC-USDT-SWAP,
  ctVal = 0.01 BTC; nocional por orden ≈ sz × 0.01 × bkPx.

## Límites honestos

1. **El nivel sigue sobrepredicho ~3.8x.** Con entradas de solo 24h y
   apalancamiento desde 5x, en caídas de −14%/−21% casi todo el OI
   queda "en riesgo". El OI real tiene mucho apalancamiento bajo
   (1x–3x) y entradas de días/semanas atrás, que sobreviven. Los pesos
   no pueden cerrar este gap dentro de sus cotas: el mínimo alcanzable
   con cualquier reparto es ~0.64 de fracción barrida el 4 dic (el
   100x). **No se maquilló con un factor de escala.**
2. **El modelo no genera shorts en una caída.** Predice $20M (3 dic)
   y $104M (4 dic) de shorts barridos; el mercado liquidó $620M y
   ~$360M de shorts esos días. Esos shorts se abrieron *durante* la
   caída (cortos nuevos cazados en los rebotes); v1 solo reparte el OI
   previo a la caída. Por eso la proporción de longs predicha el 3 dic
   (97%) supera a la observada (78%).
3. **LONG_SHORT = 0.50 fijo.** La proporción de longs liquidados
   (78%/84%) **no** es la proporción de OI long: en una caída se
   liquidan sobre todo longs aunque el OI esté 50/50. No se tocó.
4. **MM = 0.4% fijo**, sin justificar cambio.
5. **Solo OKX.** Binance/Bybit/Hyperliquid siguen bloqueados desde
   esta VM (451/403); los $M absolutos del mapa están subestimados.
   Desde la computadora de Martin en México, Binance/Bybit pueden
   responder y el total subiría.
6. **Dos puntos de calibración.** Cualquier evento limpio futuro
   (otra caída con liquidaciones publicadas) debería re-calibrar; con
   más puntos, el ajuste dejará de ser subdeterminado.

## Para la v1.1 (recomendación)

- Añadir tiers 1x–3x (es lo que más cerraría el gap de nivel).
- Ventana de entradas mayor a 24h (p. ej. 7 días, ponderada por OI).
- `OI_AT_RISK` explícito: fracción del OI que realmente está cerca de
  su liquidación, en vez de suponer que todo el OI está en juego.
- Ratio long/short del rubik de OKX si se consigue (el endpoint
  `/rubik/stat/contracts/long-short-account-ratio` devolvió error
  51012 para `ccy=BTC`; probar otras variantes).
- Re-calibrar con el próximo evento limpio; guardar cada calibración
  con fecha y datos, como esta.

## Verificación (5 dic 2026, 21:29 UTC)

`python3 mapa_liquidez.py` corre bien con los pesos nuevos:
BTC $43,594 (CoinGecko), OI OKX $1,379M, liquidez estimada ±10%:
**arriba $418M vs abajo $472M — imán abajo**, consistente con la
corrida de las 12:33 CST ($388M vs $449M). Los pesos redondeados a
3 decimales reproducen el backtest exactamente ($569M / $694M).
