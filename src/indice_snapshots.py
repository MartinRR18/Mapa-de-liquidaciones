#!/usr/bin/env python3
"""Regenera datos/indice_snapshots.csv desde los snapshots congelados.

Los snapshots son la evidencia inmutable; este índice es solo una vista
para consultarlos sin abrir cada JSON. Se regenera completo en cada
corrida, así que nunca puede contradecir a los snapshots.

Ojo con los esquemas: v1-v1.3 guardan el OI como total_oi_usd / oi_usd
y la liquidez como up_usd / down_usd; v1.3.1 usa oi_total_usd /
oi_por_venue y arriba_usd / abajo_usd. v1 no trae campo version, se
infiere del sufijo del archivo (_v1, _v11, _v12, _v13, _v131).

Uso: py src/indice_snapshots.py   (desde la raíz del proyecto)
"""
import csv
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_SNAPSHOTS = RAIZ / "datos" / "snapshots"
SALIDA = RAIZ / "datos" / "indice_snapshots.csv"

VERSION_POR_SUFIJO = {
    "v1": "1",
    "v11": "1.1",
    "v12": "1.2",
    "v13": "1.3",
    "v131": "1.3.1",
}

COLUMNAS = [
    "archivo", "version", "generado", "precio_btc", "oi_total_usd",
    "venues", "arriba_shorts_usd", "abajo_longs_usd",
    "low_lev_fraction", "ls_ratio_okx",
]


def entero(valor):
    return "" if valor is None else int(round(valor))


def fila(ruta):
    d = json.loads(ruta.read_text(encoding="utf-8"))
    m = re.search(r"_(v\d+)\.json$", ruta.name)
    version = d.get("version")
    if version is None and m:
        version = VERSION_POR_SUFIJO.get(m.group(1), "")
    oi_total = d.get("oi_total_usd", d.get("total_oi_usd"))
    venues = d.get("oi_por_venue", d.get("oi_usd")) or {}
    return {
        "archivo": ruta.name,
        "version": version,
        "generado": d.get("generated", ""),
        "precio_btc": d.get("price", ""),
        "oi_total_usd": entero(oi_total),
        "venues": "+".join(sorted(venues)),
        "arriba_shorts_usd": entero(d.get("arriba_usd", d.get("up_usd"))),
        "abajo_longs_usd": entero(d.get("abajo_usd", d.get("down_usd"))),
        "low_lev_fraction": d.get("low_lev_fraction", ""),
        "ls_ratio_okx": d.get("ls_ratio_okx", ""),
    }


def main():
    archivos = sorted(DIR_SNAPSHOTS.glob("mapa_snapshot_*.json"))
    with SALIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        for ruta in archivos:
            w.writerow(fila(ruta))
    print(f"{SALIDA}: {len(archivos)} snapshots")


if __name__ == "__main__":
    main()
