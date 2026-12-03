"""Controlador Monte Carlo (con hilo)."""

from __future__ import annotations

import threading
from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import montecarlo as svc
from app.vista.pestanas.montecarlo import VistaMonteCarlo


class ControladorMonteCarlo:
    def __init__(self, estado: EstadoApp, vista: VistaMonteCarlo):
        self.estado = estado
        self.vista = vista
        self._busy = False
        vista.set_callbacks(simular=self.simular)
        estado.suscribir(lambda _e: self.simular())
        vista.after(160, self.simular)

    def simular(self) -> None:
        if self._busy:
            return
        try:
            T, N = self.vista.leer_params()
        except ValueError:
            messagebox.showerror("Monte Carlo", "T≥1 y N≥50.")
            return
        self._busy = True
        self.vista.set_busy(True)
        P, pi0, semilla = self.estado.P.copy(), self.estado.pi0.copy(), self.estado.semilla
        estados = list(self.estado.estados)

        def trabajo():
            try:
                res = svc.simular(P, pi0, N, T, semilla, estados)
                self.vista.after(0, lambda: self.vista.mostrar(res))
            except Exception as exc:
                self.vista.after(0, lambda: messagebox.showerror("Monte Carlo", str(exc)))
            finally:
                self.vista.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()
