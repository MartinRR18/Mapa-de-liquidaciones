# Protocolo pre-registrado — próxima prueba fuera de muestra (v1.2/v1.3, dic 2026)

Preparado el 11 dic 2026 ~12:30 CST, **antes** del próximo evento limpio;
actualizado ~13:30 CST al crearse la v1.3 (variante A, parámetros Optuna
regularizados 0.681 / 133h / 7.7d; corrida inaugural 13:22 CST, BTC
$46,698, OI OKX+Hyperliquid $3,423M, arriba $106M vs abajo $168M,
archivada como `mapa_snapshot_2026-12-11_1322_v13.json`).
Pendiente de aprobación de Martin para activar el congelamiento diario;
nada de esto está programado todavía.

## Por qué

La v1.2 (fracción 1x–3x de 45% → 65%, resto igual a la v1.1) arrancó su
reloj fuera de muestra hoy 11 dic 11:17 CST (BTC $46,842, solo OKX:
arriba $68.7M vs abajo $85.5M). Esa corrida quedó archivada como
`mapa_snapshot_2026-12-11_1117_v12.json` para que ninguna corrida
posterior la sobrescriba. Pero sin congelamientos periódicos, el próximo
barrido limpio (fin de semana incluido: hoy BTC ya rompió corto y mediano
y reingresó) no tendría snapshot previo que calificar, y la evidencia se
perdería como casi pasa antes del FOMC.

## Propuesta de congelamiento (a aprobar)

- **Diario 20:00 CST**, en silencio; aviso solo si falla tras reintentos,
  igual que los congelamientos pre-FOMC/CPI del 8–9 dic.
- Corre sin tocar parámetros las cuatro versiones: v1
  (`mapa_liquidez.py`, control), v1.1 (`mapa_liquidez_v11.py`),
  v1.2 (`mapa_liquidez_v12.py`) y v1.3 (`mapa_liquidez_v13.py`,
  creada el 11 dic tras pasar la regla formal en las ablaciones).
  Los cambios estructurales (venues nuevos, asimetría LS,
  apalancamiento por edad) quedan para la siguiente, para no
  confundir atribución.
- Copia cada JSON a `mapa_snapshot_<fecha>_2000_v1.json` / `_v11` /
  `_v12` / `_v13`, validando antes de guardar: campo `version`
  correcto, `low_lev_fraction` esperado (0.45 v1.1, 0.65 v1.2,
  0.681 v1.3), `entries_n` completo (168 en ventana 7d; 184 en la
  ventana 7.7d de la v1.3) y `generated` de esa noche.
  La validación de versión importa: las corridas inaugurales de la
  v1.2 y la v1.3 salieron etiquetadas con la versión anterior en el
  JSON (corregido el 11 dic en ambos scripts y archivos; los
  parámetros confirman qué versión era cada una).
- **Parada**: se apaga tras calificar el primer evento limpio o cuando
  Martin lo pida; revisión a los 14 días si no hubo evento.

## Qué cuenta como evento limpio (mismos criterios del protocolo FOMC/CPI)

- Desde un congelamiento, barrido **≥ $1,500 en una dirección** dentro de
  las siguientes 24 h.
- Bandas barridas: bandas de $500 entre el precio del congelamiento y el
  extremo en la dirección del barrido; predicho = suma del lado liquidado
  en esas bandas, por versión, normalizado a escala OKX con la fracción
  OKX del OI del propio snapshot.
- Real: liquidaciones BTC del mismo lado según CoinGlass, ventanas 4 h y
  24 h reportadas por separado; equivalente OKX con participación 11.6%
  (medida local 5 dic) como supuesto explícito, sensibilidad 10–13%.
- **Nivel** (principal): factor de error predicho/real, gana el más
  cercano a 1 en escala logarítmica. **Dirección** (separada): signo del
  neto ±10% vs dirección del barrido. Un solo evento no decide; se suma a
  los 6 eventos ya calificados.

## Caveats que se arrastran

- Modelo estimado, no órdenes reales; desde esta VM los montos absolutos
  van subestimados (OKX y a veces Hyperliquid; Binance 451, Bybit 403).
- Posiciones abiertas durante el propio movimiento también se liquidan y
  no estaban en el snapshot.
- La participación de OKX en liquidaciones se aproxima con su
  participación en OI.
