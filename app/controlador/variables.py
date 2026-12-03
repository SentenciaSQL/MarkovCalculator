"""Controlador variables discretas."""

from __future__ import annotations

from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import variables as svc
from app.vista.pestanas.variables import VistaVariablesDiscretas


class ControladorVariables:
    def __init__(self, estado: EstadoApp, vista: VistaVariablesDiscretas):
        self.estado = estado
        self.vista = vista
        vista.set_callbacks(calcular=self.calcular)
        estado.suscribir(lambda _e: self.calcular())
        vista.after(120, self.calcular)

    def calcular(self) -> None:
        try:
            a, b = self.vista.leer_ab()
        except ValueError:
            messagebox.showerror("Variables", "a y b numéricos.")
            return
        try:
            res = svc.analizar(self.estado.P, self.estado.ingresos, a, b, self.estado.estados)
            self.vista.mostrar(res)
        except Exception as exc:
            messagebox.showerror("Variables", str(exc))
