"""Parámetros vigentes por estructura (ciclo etapa 1 -> etapa 2).

Lee ../datos/parametros_vigentes.json y devuelve los parámetros
APLICADOS de la versión pedida (campo "parametros"; el objetivo
completo del post-ajuste va en "objetivo_post_ajuste" y no se aplica
directo: ver docs/integracion-parametros-2026-12-22.md). Si el
archivo falta o falla, devuelve {} y cada script conserva sus
constantes históricas como respaldo.
"""
import json
import os

_RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "datos", "parametros_vigentes.json")


def cargar(version):
    """(parámetros aplicados de la versión, fecha del estado)."""
    try:
        with open(_RUTA) as f:
            d = json.load(f)
        return dict(d.get("parametros", {}).get(version, {})), d.get("fecha")
    except Exception:
        return {}, None
