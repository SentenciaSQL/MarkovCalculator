"""Pestaña Variable continua — horas H ~ mezcla exponencial y KS (Ejes 9–10)."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.figuras import fig_horas
from app.graficas import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso
from markov_streaming.markov import estacionaria_sistema
from markov_streaming.variables import fda_exponencial, ks_estadistico


class PestanaVariableContinua(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._csv: list[list[object]] = []
        self._busy = False
        self._construir()
        estado.suscribir(lambda _e: self.simular())
        self.after(140, self.simular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Medias horas/día:").pack(side=tk.LEFT)
        self.vars_m = []
        for i, nombre in enumerate(self.estado.estados):
            ttk.Label(top, text=nombre[:3]).pack(side=tk.LEFT, padx=(6, 0))
            v = tk.StringVar(value=f"{self.estado.medias_horas[i]:.1f}")
            ttk.Entry(top, textvariable=v, width=5).pack(side=tk.LEFT)
            self.vars_m.append(v)
        ttk.Label(top, text="n=").pack(side=tk.LEFT, padx=(8, 0))
        self.var_n = tk.StringVar(value=str(self.estado.n_horas))
        ttk.Entry(top, textvariable=self.var_n, width=7).pack(side=tk.LEFT)
        ttk.Button(top, text="Simular", command=self.simular).pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=lambda: self.panel.exportar_png("horas.png")).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)
        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor=tk.W, padx=8)
        self.panel = PanelGrafica(self)
        self.panel.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Simule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="horas.csv")

    def simular(self) -> None:
        if self._busy:
            return
        try:
            medias = np.array([float(v.get().replace(",", ".")) for v in self.vars_m], float)
            n = int(self.var_n.get())
            if n < 100:
                raise ValueError("n≥100")
            if np.any(medias[1:] <= 0):
                raise ValueError("medias de planes activos > 0 (Inactivo puede ser 0)")
        except ValueError as exc:
            messagebox.showerror("Continua", f"Parámetros inválidos: {exc}")
            return

        self._busy = True
        self.lbl.configure(text="Simulando…")
        P = self.estado.P.copy()
        semilla = self.estado.semilla

        def trabajo():
            try:
                rng = np.random.default_rng(semilla)
                pi = estacionaria_sistema(P)
                planes = rng.choice(len(medias), size=n, p=pi)
                activos = planes > 0
                H = rng.exponential(medias[planes[activos]])
                pa = pi[1:] / pi[1:].sum()
                Fmix = lambda x: sum(
                    p * fda_exponencial(x, m) for p, m in zip(pa, medias[1:])
                )
                ks = ks_estadistico(H, Fmix)
                fig = fig_horas(H, Fmix, ks)
                self.after(0, lambda: self._ok(H, medias, ks, fig, n, pa))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Continua", str(exc)))
            finally:
                self.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _ok(self, H, medias, ks, fig, n, pa) -> None:
        self.estado.medias_horas = medias
        self.estado.n_horas = n
        self.panel.mostrar(fig)
        self.lbl.configure(text=f"n={n} activos={len(H)}  media={H.mean():.3f}h  KS={ks:.4f}")
        escribir_paso(
            self.paso,
            "\n".join(
                [
                    "Ejes 9–10: H | plan ~ Exp(media); solo clientes activos (plan>Inactivo).",
                    f"Medias = {medias.tolist()}",
                    f"Mezcla con pesos π condicionados = {np.round(pa,3).tolist()}",
                    f"KS = sup|F_n−F| = {ks:.4f}  (semilla {self.estado.semilla})",
                ]
            ),
        )
        self._csv = [["KS", ks], ["media_emp", float(H.mean())], ["n", n]]
