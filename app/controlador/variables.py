"""Controlador variables discretas (incluye Eje 8 en hilo)."""

from __future__ import annotations

import threading
from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import variables as svc
from app.vista.pestanas.variables import VistaVariablesDiscretas


class ControladorVariables:
    def __init__(self, estado: EstadoApp, vista: VistaVariablesDiscretas):
        self.estado = estado
        self.vista = vista
        self._busy = False
        self._pending = False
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
            return

        if self._busy:
            self._pending = True
            return
        self._busy = True
        self._pending = False
        self.vista.set_busy_eje8(True)
        P = self.estado.P.copy()
        estados = list(self.estado.estados)
        estado_idx = self.vista.leer_plan_eje8()

        def trabajo():
            try:
                res8 = svc.eje8_geometrica(P, estados, estado=estado_idx, T=80000)
                self.vista.after(0, lambda: self.vista.mostrar_eje8(res8))
            except Exception as exc:
                self.vista.after(0, lambda: messagebox.showerror("Eje 8", str(exc)))
            finally:
                def fin():
                    self._busy = False
                    self.vista.set_busy_eje8(False)
                    if self._pending:
                        self.calcular()

                self.vista.after(0, fin)

        threading.Thread(target=trabajo, daemon=True).start()
