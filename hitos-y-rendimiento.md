# Hitos del mapa de liquidación BTC — cronograma y rendimiento

Martin + Charry, 11 dic 2026. Anexo a `propuesta-general-y-variantes.md`.
Gráfica: `rendimiento_versiones.png` (error de nivel por evento y
versión, escala logarítmica; 1.0x = predicción perfecta).

## Rendimiento acumulado (error geométrico medio, 6 eventos)

| Versión | Error geo. | Qué cambió |
|---|---|---|
| v1 | 9.81x | ventana 24h, tiers 5x–100x |
| v1.1 | 2.44x | ventana 7d, perfil de volumen, ΔOI, decaimiento, tiers 1x–3x, filtro de vivas |
| v1.2 | 1.38x | fracción 1x–3x 45% → 65% |
| v1.3 | 1.05x | parámetros Optuna: 68.1% / vida media 133h / ventana 7.7d |

Ojo: v1.3 está medida dentro de muestra (los 6 eventos alimentaron el
ajuste); su examen real es el próximo evento limpio fuera de muestra.

## Cronograma de hitos

- **27 nov** — Martin plantea leer BTC por mapas de liquidez y pide uno
  propio tipo Coinglass, más preciso y gratis. Nace la v1 (estimado, no
  órdenes reales; OI medido + distribución de apalancamiento supuesta).
- **3–4 dic** — Crash: BTC $57k → $42k. Liquidaciones históricas (4 dic
  5º día más grande registrado, ~$3,670M). Estos dos días se vuelven el
  primer banco de pruebas con liquidación real conocida.
- **5 dic** — Calibración de LEV_WEIGHTS: el ratio entre días queda bien
  (1.22 vs 1.27) pero el nivel sigue ~3.8x alto. Conclusión clave: el
  error es estructural (ventana 24h, sin tiers bajos), no de pesos.
  Martin corre la v1 en su PC: los 4 venues responden (OI total
  $11,570M; OKX = 11.6% del mercado, cifra que luego ancla toda la
  normalización). Martin propone VWAP/perfil de volumen.
- **5 dic (noche)** — Nace la v1.1 sin borrar la v1: ventana 7d, perfil
  de volumen, ponderación ΔOI, decaimiento 72h, tiers 1x–3x al 45%,
  filtro de posiciones vivas. Backtest: error de nivel ~1.75x vs ~3.85x.
  Gráfico de calor tipo Coinglass (`grafico.py`).
- **6 dic** — Primera prueba fuera de muestra: squeeze a $47,314 contra
  el imán bajista de ambas versiones. v1.1 predijo $53M de shorts en
  bandas barridas vs ~$20–48M reales equivalentes OKX; v1, $370M.
  Lección: el mapa marca combustible, no dirección.
- **6–7 dic** — Protocolo pre-registrado para FOMC/CPI (reglas escritas
  antes del evento) y segunda lectura OOS: bolsillo de shorts $48,000
  barrido; v1.1 $28.3M vs ~$9.9M reales, v1 $177M.
- **8–9 dic** — Congelamientos silenciosos pre-FOMC y pre-CPI a las
  20:00, con validación y reintentos tras la caída de red del 8 dic.
- **9–10 dic** — FOMC (+25bp, dots hawkish) y CPI en consenso: ambos
  eventos limpios (barridos +$3,446 y −$2,859).
- **11 dic mañana** — Calificación formal: v1.1 error 4.5x/3.6x vs v1
  15.6x/18.1x; dirección v1.1 correcta en ambas piernas. Recalibración
  a v1.2 (65% en 1x–3x) ajustada sobre los 6 eventos.
- **11 dic mediodía** — Propuestas estructurales de Martin (velas finas,
  decaimiento por toma de ganancias, apalancamiento por escala, ratio
  LS, más venues). Verificación de APIs: OKX/Bitget LS y OI de
  Bitget/BingX/Gate funcionan; Bitunix no expone OI. Motor de
  optimización con Optuna (fracción, vida media, ventana) con
  validación cruzada: las posiciones viven más de lo supuesto (vida
  media ~133h, no 72h). Recolector histórico horario activado.
- **11 dic tarde** — Regla formal de aceptación de Martin y ablaciones:
  solo los parámetros Optuna pasan; nace la v1.3. Asimetría LS con señal
  del lado short pero rompe eventos viejos; edad-apalancamiento y velas
  15m sin ganancia. Propuesta general documentada; genético/ramificación
  e Hyperliquid exacto quedan para la v2.

## Los tres saltos que más importaron

1. **Estructura sobre pesos (v1 → v1.1, 9.81x → 2.44x):** ventana larga
   con decaimiento, tiers bajos y filtro de vivas. El error era de
   diseño, no de calibración fina.
2. **Evidencia fuera de muestra con protocolo previo (6–10 dic):** sin
   los congelamientos pre-registrados, cualquier mejora sería
   indistinguible de sobreajuste.
3. **Optimización con validación cruzada (v1.2 → v1.3, 1.38x → 1.05x):**
   ajustar 3 parámetros a la vez contra 6 eventos, con regularización,
   en vez de mover un número a mano por intuición.
