"""Servicios de dominio: orquestan ``markov_streaming`` sin UI.

``informe`` (reportlab) se importa bajo demanda para no bloquear el arranque
de la GUI si esa dependencia opcional de exportación no está instalada.
"""

from . import asintotica, campana, continua, exportacion, markov, megastat, montecarlo, simulaciones, variables

__all__ = [
    "markov",
    "variables",
    "continua",
    "montecarlo",
    "asintotica",
    "campana",
    "megastat",
    "simulaciones",
    "exportacion",
    "informe",
]


def __getattr__(name: str):
    if name == "informe":
        from . import informe as _informe

        return _informe
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
