"""Pestaña Monte Carlo — Eje 13 (aleatoriedad) + validación frente a π(T)."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.figuras import fig_error_loglog, fig_mc_barras
from app.graficas import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso
from markov_streaming.asintotica import error_monte_carlo
from markov_streaming.markov import distribucion, simular_cohorte


class PestanaMonteCarlo(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._csv: list[list[object]] = []
        self._busy = False
        self._construir()
        estado.suscribir(lambda _e: self.simular())
        self.after(160, self.simular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="T:").pack(side=tk.LEFT)
        self.var_T = tk.StringVar(value="24")
        ttk.Entry(top, textvariable=self.var_T, width=6).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="N:").pack(side=tk.LEFT)
        self.var_N = tk.StringVar(value=str(self.estado.N))
        ttk.Entry(top, textvariable=self.var_N, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Simular", command=self.simular).pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._png).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)
        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor=tk.W, padx=8)
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.pbar, self.perr = PanelGrafica(self.nb), PanelGrafica(self.nb)
        self.nb.add(self.pbar, text="Frecuencias vs π(T)")
        self.nb.add(self.perr, text="Error vs N")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def _png(self) -> None:
        (self.pbar if self.nb.index(self.nb.select()) == 0 else self.perr).exportar_png("mc.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Simule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="montecarlo.csv")

    def simular(self) -> None:
        if self._busy:
            return
        try:
            T = int(self.var_T.get())
            N = int(self.var_N.get())
            if T < 1 or N < 50:
                raise ValueError
        except ValueError:
            messagebox.showerror("Monte Carlo", "T≥1 y N≥50.")
            return
        self._busy = True
        self.lbl.configure(text="Simulando…")
        P, pi0, semilla = self.estado.P.copy(), self.estado.pi0.copy(), self.estado.semilla
        estados = list(self.estado.estados)

        def trabajo():
            try:
                rng = np.random.default_rng(semilla)
                X = simular_cohorte(P, pi0, N, T, rng)
                freq = np.bincount(X[:, -1], minlength=P.shape[0]) / N
                pi_t = distribucion(pi0, P, T)
                err = float(np.abs(freq - pi_t).sum())
                # curva rápida de error (pocas corridas para no congelar)
                tam = [100, 400, 1600, 6400]
                if N not in tam:
                    tam.append(N)
                mc = error_monte_carlo(P, sorted(set(tam)), rng, pi0, T=T, corridas=8)
                fig1 = fig_mc_barras(freq, pi_t, estados)
                fig2 = fig_error_loglog(mc)
                self.after(0, lambda: self._ok(freq, pi_t, err, N, T, fig1, fig2, mc))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Monte Carlo", str(exc)))
            finally:
                self.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _ok(self, freq, pi_t, err, N, T, fig1, fig2, mc) -> None:
        self.pbar.mostrar(fig1)
        self.perr.mostrar(fig2)
        self.lbl.configure(text=f"N={N}, T={T} · error L1={err:.4f}")
        escribir_paso(
            self.paso,
            "\n".join(
                [
                    "Eje 13: semilla fija (PCG64) ⇒ reproducibilidad.",
                    f"f̂_i = (# en i al mes T)/N ;  π(T)=π(0)P^T",
                    f"‖f̂−π(T)‖₁ = {err:.4f}",
                    "El error medio cae como ∝ 1/√N (recta de referencia).",
                ]
            ),
        )
        rows = [["N", N], ["T", T], ["error_L1", err]]
        for i, nom in enumerate(self.estado.estados):
            rows += [[f"freq_{nom}", float(freq[i])], [f"piT_{nom}", float(pi_t[i])]]
        for row in mc:
            rows.append([f"err_N_{int(row[0])}", float(row[1])])
        self._csv = rows
