"""
Pestaña Monte Carlo — simulación de clientes y error vs N.
Eje 18.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.graficas import (
    PanelGrafica,
    escribir_paso,
    exportar_csv,
    panel_paso_a_paso,
)
from markov_streaming.asintotica import (
    error_montecarlo_vs_N,
    frecuencias_finales,
    simular_trayectorias,
)
from markov_streaming.ejes import describir_eje
from markov_streaming.graficos import fig_error_loglog, fig_montecarlo_barras
from markov_streaming.markov import evolucionar


class PestanaMonteCarlo(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._ultimo_csv: list[list[object]] = []
        self._busy = False
        self._construir()
        estado.suscribir(lambda _e: self.simular())
        self.after(160, self.simular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="T meses:").pack(side=tk.LEFT)
        self.var_T = tk.StringVar(value="12")
        ttk.Entry(top, textvariable=self.var_T, width=6).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="N:").pack(side=tk.LEFT)
        self.var_N = tk.StringVar(value=str(self.estado.N))
        ttk.Entry(top, textvariable=self.var_N, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Simular", command=self.simular).pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._export_png).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._export_csv).pack(
            side=tk.LEFT, padx=4
        )
        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor=tk.W, padx=8)

        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.nb = nb
        self.panel_bar = PanelGrafica(nb)
        self.panel_err = PanelGrafica(nb)
        nb.add(self.panel_bar, text="Frecuencias vs π(T)")
        nb.add(self.panel_err, text="Error vs N (log-log)")

        self.marco_paso, self.txt_paso = panel_paso_a_paso(self)
        self.marco_paso.pack(fill=tk.BOTH, padx=8, pady=6)

    def _export_png(self) -> None:
        tab = self.nb.index(self.nb.select())
        (self.panel_bar if tab == 0 else self.panel_err).exportar_png("montecarlo.png")

    def _export_csv(self) -> None:
        if not self._ultimo_csv:
            messagebox.showwarning("CSV", "Simule primero.")
            return
        exportar_csv(
            self._ultimo_csv,
            encabezados=["concepto", "valor"],
            nombre_sugerido="montecarlo.csv",
        )

    def simular(self) -> None:
        if self._busy:
            return
        try:
            T = int(self.var_T.get())
            N = int(self.var_N.get())
            if T < 1 or N < 10:
                raise ValueError
        except ValueError:
            messagebox.showerror("Monte Carlo", "T≥1 y N≥10 enteros.")
            return

        self._busy = True
        self.lbl.configure(text="Simulando (hilo en segundo plano)…")
        P = self.estado.P.copy()
        pi0 = self.estado.pi0.copy()
        semilla = self.estado.semilla
        estados = list(self.estado.estados)

        def trabajo():
            try:
                traj = simular_trayectorias(P, pi0, N, T, semilla)
                freq = frecuencias_finales(traj, P.shape[0])
                _, pi_t = evolucionar(pi0, P, T)
                ns = np.array([100, 250, 500, 1000, 2000, 5000, max(N, 5000)], dtype=int)
                ns = np.unique(ns)
                ns_out, errs = error_montecarlo_vs_N(P, pi0, ns, T, semilla, pi_ref=pi_t)
                fig1 = fig_montecarlo_barras(freq, pi_t, estados)
                fig2 = fig_error_loglog(ns_out, errs)
                err = float(np.sum(np.abs(freq - pi_t)))
                self.after(
                    0,
                    lambda: self._mostrar(freq, pi_t, err, N, T, fig1, fig2, ns_out, errs),
                )
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Monte Carlo", str(exc)))
            finally:
                self.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _mostrar(self, freq, pi_t, err, N, T, fig1, fig2, ns, errs) -> None:
        self.panel_bar.mostrar(fig1)
        self.panel_err.mostrar(fig2)
        self.lbl.configure(text=f"N={N}, T={T}  |  error L1 = {err:.4f}")
        escribir_paso(
            self.txt_paso,
            "\n".join(
                [
                    describir_eje(18),
                    "",
                    f"Simulación de {N} clientes durante {T} meses (semilla={self.estado.semilla}).",
                    "Frecuencia empírica f̂_i = (# en estado i)/N  en el mes T.",
                    "π(T) = π(0) P^T  (exacta).",
                    f"Error ‖f̂ − π(T)‖₁ = {err:.4f}",
                    "En log-log, el error desciende como ∝ 1/√N (referencia dibujada).",
                ]
            ),
        )
        rows = [["N", N], ["T", T], ["error_L1", err]]
        for i, nombre in enumerate(self.estado.estados):
            rows.append([f"freq_{nombre}", float(freq[i])])
            rows.append([f"piT_{nombre}", float(pi_t[i])])
        for n, e in zip(ns, errs):
            rows.append([f"error_N_{int(n)}", float(e)])
        self._ultimo_csv = rows
