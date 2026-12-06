"""Controlador variable continua (con hilo)."""

from __future__ import annotations

import threading
from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import continua as svc
from app.vista.pestanas.continua import VistaContinua


class ControladorContinua:
    def __init__(self, estado: EstadoApp, vista: VistaContinua):
        self.estado = estado
        self.vista = vista
        self._busy = False
        self._pending = False
        vista.set_callbacks(simular=self.simular)
        estado.suscribir(lambda _e: self.simular())
        vista.after(140, self.simular)

    def simular(self) -> None:
        if self._busy:
            self._pending = True
            return
        try:
            medias, n = self.vista.leer_params()
        except ValueError as exc:
            messagebox.showerror("Continua", f"Parámetros inválidos: {exc}")
            return
        if n < 100:
            messagebox.showerror("Continua", "n ≥ 100.")
            return
        self._busy = True
        self._pending = False
        self.vista.set_busy(True)
        P, semilla = self.estado.P.copy(), self.estado.semilla

        def trabajo():
            try:
                res = svc.simular(P, medias, n, semilla)
                self.vista.after(0, lambda: self._ok(res, medias, n))
            except Exception as exc:
                self.vista.after(0, lambda: messagebox.showerror("Continua", str(exc)))
            finally:
                def fin():
                    self._busy = False
                    if self._pending:
                        self.simular()

                self.vista.after(0, fin)

        threading.Thread(target=trabajo, daemon=True).start()

    def _ok(self, res, medias, n) -> None:
        self.estado.medias_horas = medias
        self.estado.n_horas = n
        self.vista.mostrar(res)
