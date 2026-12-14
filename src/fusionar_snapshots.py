#!/usr/bin/env python3
"""Fusiona snapshots.jsonl (VM de Trinity) y snapshots_pc.jsonl (PC de
Martin) en una sola serie por hora. Si ambas tienen la misma hora, se
queda la fila con mas venues con OI (la de la PC suele ganar: suma
Binance y Bybit). Uso:
  py fusionar_snapshots.py snapshots.jsonl snapshots_pc.jsonl salida.jsonl
"""
import json
import sys


def cargar(ruta):
    filas = {}
    with open(ruta) as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            fila = json.loads(linea)
            hora = fila["ts_ms"] // 3_600_000
            venues = sum(1 for v in fila.get("oi_usd", {}).values()
                          if v is not None)
            if hora not in filas or venues > filas[hora][0]:
                filas[hora] = (venues, fila)
    return filas


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 1
    fusion = {}
    for ruta in sys.argv[1:3]:
        for hora, (venues, fila) in cargar(ruta).items():
            if hora not in fusion or venues > fusion[hora][0]:
                fusion[hora] = (venues, fila)
    with open(sys.argv[3], "w") as f:
        for hora in sorted(fusion):
            f.write(json.dumps(fusion[hora][1]) + "\n")
    print(f"{len(fusion)} horas unicas -> {sys.argv[3]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
