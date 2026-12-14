# Recolector de respaldo en tu PC (opcional)

GitHub solo respalda archivos; no ejecuta nada. Este paquete es para que
tu PC corra el recolector cada hora como redundancia si mi entorno cae,
como pasó la noche del 13 al 14 dic 2026.

## Qué trae

- `recolector_pc.py` — copia del recolector actual con dos cambios:
  suma OI de **Binance y Bybit** (tu PC sí los alcanza; desde mi máquina
  están bloqueados) y escribe en `datos\historicos\snapshots_pc.jsonl`,
  un archivo **separado**, para que tu copia y la mía nunca se pisen.
- `fusionar_snapshots.py` — junta ambas series por hora quedándose con
  la fila que tenga más venues. Así reconciliamos cuando quieras.

## Instalación (una vez, ~5 minutos)

1. Actualiza tu copia del repo: `git pull` en la carpeta del proyecto.
2. Copia `recolector_pc.py` a la carpeta `src\` del repo.
3. Prueba una corrida: `py src\recolector_pc.py`
   Debe imprimir el snapshot con 8 venues y crear
   `datos\historicos\snapshots_pc.jsonl`.
4. Programa la tarea horaria en Windows (PowerShell, ajusta la ruta):

   ```powershell
   schtasks /create /tn "RecolectorBTC" /sc hourly /mo 1 /st 00:05 `
     /tr "py C:\ruta\al\repo\src\recolector_pc.py"
   ```

   Minuto :05 para no chocar con mi corrida de :00.

## Condiciones honestas

- Solo cubre las horas en que tu PC esté encendida y sin dormir. Si la
  apagas de noche, no cubre justo el horario de la caída del 13-14 dic.
- No subas `snapshots_pc.jsonl` encima de `snapshots.jsonl`: son series
  hermanas. Para unirlas: `py fusionar_snapshots.py datos\historicos\snapshots.jsonl datos\historicos\snapshots_pc.jsonl datos\historicos\snapshots_fusionado.jsonl`
- Nada de esto toca los parámetros del modelo ni las versiones congeladas.
