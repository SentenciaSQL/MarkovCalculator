"""Controlador campaña de upgrade."""

from __future__ import annotations

from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import campana as svc
from app.vista.pestanas.campana import VistaCampana


class ControladorCampana:
    def __init__(self, estado: EstadoApp, vista: VistaCampana):
        self.estado = estado
        self.vista = vista
        vista.set_callbacks(calcular=self.calcular)
        estado.suscribir(lambda _e: self.calcular())
        vista.after(200, self.calcular)

    def calcular(self) -> None:
        try:
            costo, fila, hmax = self.vista.leer_params()
        except ValueError:
            return  # tipando (debounce)
        try:
            res = svc.analizar(self.estado.P, self.estado.ingresos, fila, costo, hmax)
            self.estado.costo_campana = res["costo"]
            self.estado.fila_campana = res["fila"]
            self.vista.mostrar(res)
        except ValueError:
            return
        except Exception as exc:
            messagebox.showerror("Campaña", str(exc))
