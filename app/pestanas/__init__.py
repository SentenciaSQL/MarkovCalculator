"""Pestañas del laboratorio Markov Streaming."""

from .configuracion import PestanaConfiguracion
from .markov_calc import PestanaMarkov
from .variables_discretas import PestanaVariablesDiscretas
from .variable_continua import PestanaVariableContinua
from .montecarlo import PestanaMonteCarlo
from .lgn_tlc import PestanaLGNTLC
from .campana import PestanaCampana

__all__ = [
    "PestanaConfiguracion",
    "PestanaMarkov",
    "PestanaVariablesDiscretas",
    "PestanaVariableContinua",
    "PestanaMonteCarlo",
    "PestanaLGNTLC",
    "PestanaCampana",
]
