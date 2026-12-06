"""Controlador Calculadora Markov."""

from __future__ import annotations

from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import markov as svc
from app.vista.pestanas.markov import VistaMarkov


class ControladorMarkov:
    def __init__(self, estado: EstadoApp, vista: VistaMarkov):
        self.estado = estado
        self.vista = vista
        vista.set_callbacks(calcular=self.calcular)
        estado.suscribir(lambda _e: self.calcular())
        vista.after(100, self.calcular)

    def calcular(self) -> None:
        try:
            t = self.vista.leer_t()
        except ValueError:
            messagebox.showerror("Markov", "t entero ≥ 0.")
            return
        if t < 0:
            messagebox.showerror("Markov", "t entero ≥ 0.")
            return
        try:
            res = svc.analizar(self.estado.P, self.estado.pi0, t, self.estado.estados)
            self.vista.mostrar(res)
        except Exception as exc:
            messagebox.showerror("Markov", str(exc))
