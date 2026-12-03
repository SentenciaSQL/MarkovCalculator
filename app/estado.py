"""
estado.py — Estado compartido de la aplicación (parámetros actuales).
Eje 13/20: al cambiar la configuración, todas las pestañas se recalculan.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Callable, List

import numpy as np

from markov_streaming.config import (
    COSTOS_CAMPANA,
    ESTADOS,
    FILA_CAMPANA,
    INGRESOS,
    MEDIAS_HORAS,
    N_BASE,
    N_HORAS,
    P_BASE,
    PI0_BASE,
    SEMILLA,
)


class EstadoApp:
    """Contenedor observable de parámetros del laboratorio."""

    def __init__(self) -> None:
        self.estados: List[str] = list(ESTADOS)
        self.P: np.ndarray = P_BASE.copy()
        self.ingresos: np.ndarray = INGRESOS.copy()
        self.pi0: np.ndarray = PI0_BASE.copy()
        self.semilla: int = int(SEMILLA)
        self.N: int = int(N_BASE)
        self.medias_horas: np.ndarray = MEDIAS_HORAS.copy()
        self.n_horas: int = int(N_HORAS)
        self.costo_campana: float = float(COSTOS_CAMPANA)
        self.fila_campana: np.ndarray = FILA_CAMPANA.copy()
        self._listeners: List[Callable[["EstadoApp"], None]] = []

    def suscribir(self, callback: Callable[["EstadoApp"], None]) -> None:
        """Registra un callback que se invoca al notificar cambios."""
        self._listeners.append(callback)

    def notificar(self) -> None:
        """Avisa a todas las pestañas para que recalculen."""
        for cb in list(self._listeners):
            try:
                cb(self)
            except Exception:
                # Las pestañas manejan sus propios errores; no tumbar la app.
                pass

    def restaurar_caso_base(self) -> None:
        """Restaura P, ingresos, π(0), semilla y N del enunciado."""
        self.estados = list(ESTADOS)
        self.P = P_BASE.copy()
        self.ingresos = INGRESOS.copy()
        self.pi0 = PI0_BASE.copy()
        self.semilla = int(SEMILLA)
        self.N = int(N_BASE)
        self.medias_horas = MEDIAS_HORAS.copy()
        self.n_horas = int(N_HORAS)
        self.costo_campana = float(COSTOS_CAMPANA)
        self.fila_campana = FILA_CAMPANA.copy()
        self.notificar()

    def snapshot(self) -> dict:
        """Copia superficial útil para exportar CSV."""
        return {
            "estados": list(self.estados),
            "P": self.P.copy(),
            "ingresos": self.ingresos.copy(),
            "pi0": self.pi0.copy(),
            "semilla": self.semilla,
            "N": self.N,
        }


# Instancia global compartida por las pestañas
ESTADO = EstadoApp()
