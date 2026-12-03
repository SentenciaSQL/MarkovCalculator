"""
estado.py — Parámetros compartidos de la aplicación.

Al cambiar la configuración se actualiza también ``markov_streaming.config``
para que el núcleo del cuaderno vea los mismos valores, y se notifica a
todas las pestañas (Ejes 13 y 18–20).
"""

from __future__ import annotations

from typing import Callable, List

import numpy as np

from markov_streaming import config as cfg


class EstadoApp:
    """Contenedor observable alineado con ``markov_streaming.config``."""

    def __init__(self) -> None:
        self.estados: List[str] = list(cfg.ESTADOS)
        self.P: np.ndarray = np.array(cfg.P, dtype=float, copy=True)
        self.ingresos: np.ndarray = np.array(cfg.INGRESO, dtype=float, copy=True)
        self.pi0: np.ndarray = np.array(cfg.PI0, dtype=float, copy=True)
        self.semilla: int = int(cfg.SEMILLA)
        self.N: int = 5000
        self.medias_horas: np.ndarray = np.array(cfg.MEDIA_HORAS, dtype=float, copy=True)
        self.n_horas: int = 20000
        self.costo_campana: float = float(cfg.COSTO_CAMPANA)
        self.fila_campana: np.ndarray = np.array(cfg.P_FILA_B_CAMPANA, dtype=float, copy=True)
        self._listeners: List[Callable[["EstadoApp"], None]] = []

    def suscribir(self, callback: Callable[["EstadoApp"], None]) -> None:
        self._listeners.append(callback)

    def notificar(self) -> None:
        self._sincronizar_config()
        for cb in list(self._listeners):
            try:
                cb(self)
            except Exception:
                pass

    def _sincronizar_config(self) -> None:
        """Propaga el estado editable al módulo config del paquete Colab."""
        cfg.ESTADOS = list(self.estados)
        cfg.P = np.array(self.P, dtype=float, copy=True)
        cfg.INGRESO = np.array(self.ingresos, dtype=float, copy=True)
        cfg.PI0 = np.array(self.pi0, dtype=float, copy=True)
        cfg.SEMILLA = int(self.semilla)
        cfg.MEDIA_HORAS = np.array(self.medias_horas, dtype=float, copy=True)
        cfg.COSTO_CAMPANA = float(self.costo_campana)
        cfg.P_FILA_B_CAMPANA = np.array(self.fila_campana, dtype=float, copy=True)

    def restaurar_caso_base(self) -> None:
        # Reimport fresco de los literales del módulo (valores originales del cuaderno)
        from importlib import reload

        reload(cfg)
        self.estados = list(cfg.ESTADOS)
        self.P = np.array(cfg.P, dtype=float, copy=True)
        self.ingresos = np.array(cfg.INGRESO, dtype=float, copy=True)
        self.pi0 = np.array(cfg.PI0, dtype=float, copy=True)
        self.semilla = int(cfg.SEMILLA)
        self.N = 5000
        self.medias_horas = np.array(cfg.MEDIA_HORAS, dtype=float, copy=True)
        self.n_horas = 20000
        self.costo_campana = float(cfg.COSTO_CAMPANA)
        self.fila_campana = np.array(cfg.P_FILA_B_CAMPANA, dtype=float, copy=True)
        self.notificar()

    def snapshot(self) -> dict:
        return {
            "estados": list(self.estados),
            "P": self.P.copy(),
            "ingresos": self.ingresos.copy(),
            "pi0": self.pi0.copy(),
            "semilla": self.semilla,
            "N": self.N,
        }


ESTADO = EstadoApp()
