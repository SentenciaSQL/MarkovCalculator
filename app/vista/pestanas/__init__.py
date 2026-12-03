"""Vistas de pestaña (solo presentación)."""

from .campana import VistaCampana
from .configuracion import VistaConfiguracion
from .continua import VistaContinua
from .lgn_tlc import VistaLGNTLC
from .markov import VistaMarkov
from .montecarlo import VistaMonteCarlo
from .variables import VistaVariablesDiscretas

__all__ = [
    "VistaConfiguracion",
    "VistaMarkov",
    "VistaVariablesDiscretas",
    "VistaContinua",
    "VistaMonteCarlo",
    "VistaLGNTLC",
    "VistaCampana",
]
