"""Controlador LGN/TLC (con hilo)."""

from __future__ import annotations

import threading
from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import asintotica as svc
from app.vista.pestanas.lgn_tlc import VistaLGNTLC


class ControladorLGNTLC:
    def __init__(self, estado: EstadoApp, vista: VistaLGNTLC):
        self.estado = estado
        self.vista = vista
        self._busy = False
        self._pending = False
        vista.set_callbacks(calcular=self.calcular)
        estado.suscribir(lambda _e: self.calcular())
        vista.after(180, self.calcular)

    def calcular(self) -> None:
        if self._busy:
            self._pending = True
            return
        try:
            T, n = self.vista.leer_params()
        except ValueError:
            messagebox.showerror("LGN/TLC", "T≥50 y n≥2.")
            return
        if T < 50 or n < 2:
            messagebox.showerror("LGN/TLC", "T≥50 y n≥2.")
            return
        self._busy = True
        self._pending = False
        P, R, semilla = self.estado.P.copy(), self.estado.ingresos.copy(), self.estado.semilla

        def trabajo():
            try:
                res = svc.analizar(P, R, T, n, semilla)
                self.vista.after(0, lambda: self.vista.mostrar(res))
            except Exception as exc:
                self.vista.after(0, lambda: messagebox.showerror("LGN/TLC", str(exc)))
            finally:
                def fin():
                    self._busy = False
                    if self._pending:
                        self.calcular()

                self.vista.after(0, fin)

        threading.Thread(target=trabajo, daemon=True).start()
