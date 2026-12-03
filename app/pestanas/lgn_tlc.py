"""
Pestaña LGN y TLC — promedio ergodico e histograma de medias.
Eje 19.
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
from markov_streaming.asintotica import medias_muestrales_tlc, promedio_acumulado
from markov_streaming.ejes import describir_eje
from markov_streaming.graficos import fig_promedio_ergodico, fig_tlc_histograma
from markov_streaming.markov import distribucion_estacionaria
from markov_streaming.variables import desviacion_R, esperanza_R


class PestanaLGNTLC(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._ultimo_csv: list[list[object]] = []
        self._busy = False
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(180, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Longitud trayectoria T:").pack(side=tk.LEFT)
        self.var_T = tk.StringVar(value="500")
        ttk.Entry(top, textvariable=self.var_T, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="n (TLC):").pack(side=tk.LEFT, padx=(8, 0))
        self.var_n = tk.IntVar(value=30)
        self.lbl_n = ttk.Label(top, text="n=30")
        self.scale = ttk.Scale(
            top,
            from_=5,
            to=200,
            orient=tk.HORIZONTAL,
            command=self._on_scale,
            length=180,
        )
        self.scale.set(30)
        self.scale.pack(side=tk.LEFT, padx=4)
        self.lbl_n.pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._export_png).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._export_csv).pack(
            side=tk.LEFT, padx=4
        )

        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.nb = nb
        self.panel_lgn = PanelGrafica(nb)
        self.panel_tlc = PanelGrafica(nb)
        nb.add(self.panel_lgn, text="LGN / ergódico")
        nb.add(self.panel_tlc, text="TLC")

        self.marco_paso, self.txt_paso = panel_paso_a_paso(self)
        self.marco_paso.pack(fill=tk.BOTH, padx=8, pady=6)

    def _on_scale(self, _val=None) -> None:
        n = int(float(self.scale.get()))
        self.var_n.set(n)
        if hasattr(self, "lbl_n"):
            self.lbl_n.configure(text=f"n={n}")

    def _export_png(self) -> None:
        tab = self.nb.index(self.nb.select())
        (self.panel_lgn if tab == 0 else self.panel_tlc).exportar_png("lgn_tlc.png")

    def _export_csv(self) -> None:
        if not self._ultimo_csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(
            self._ultimo_csv,
            encabezados=["concepto", "valor"],
            nombre_sugerido="lgn_tlc.csv",
        )

    def calcular(self) -> None:
        if self._busy:
            return
        try:
            T = int(self.var_T.get())
            n = int(self.var_n.get())
            if T < 20 or n < 2:
                raise ValueError
        except ValueError:
            messagebox.showerror("LGN/TLC", "T≥20 y n≥2.")
            return

        self._busy = True
        P = self.estado.P.copy()
        ingresos = self.estado.ingresos.copy()
        semilla = self.estado.semilla

        def trabajo():
            try:
                pi = distribucion_estacionaria(P)
                mu = esperanza_R(pi, ingresos)
                sigma = desviacion_R(pi, ingresos)
                _, acum = promedio_acumulado(P, ingresos, T, estado_inicial=1, semilla=semilla)
                medias, mu2, se = medias_muestrales_tlc(
                    P, ingresos, n=n, n_reps=2500, semilla=semilla, pi=pi
                )
                fig1 = fig_promedio_ergodico(acum, mu)
                fig2 = fig_tlc_histograma(medias, mu2, se)
                self.after(
                    0,
                    lambda: self._mostrar(acum, mu, sigma, n, se, fig1, fig2, medias),
                )
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("LGN/TLC", str(exc)))
            finally:
                self.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _mostrar(self, acum, mu, sigma, n, se, fig1, fig2, medias) -> None:
        self.panel_lgn.mostrar(fig1)
        self.panel_tlc.mostrar(fig2)
        escribir_paso(
            self.txt_paso,
            "\n".join(
                [
                    describir_eje(19),
                    "",
                    "LGN / teorema ergódico:",
                    f"  (1/t) ∑_{{k=1}}^t R_k  →  E_π[R] = {mu:.2f}",
                    f"  Promedio final de la trayectoria = {acum[-1]:.3f}",
                    "",
                    "TLC:",
                    f"  R̄_n ≈ Normal(μ={mu:.2f}, σ²/n) con σ={sigma:.2f}, n={n}",
                    f"  σ/√n = {se:.4f}",
                    f"  Media de las medias muestrales = {medias.mean():.3f}",
                ]
            ),
        )
        self._ultimo_csv = [
            ["E_R", mu],
            ["sigma", sigma],
            ["promedio_final", float(acum[-1])],
            ["n_tlc", n],
            ["se", se],
            ["media_de_medias", float(medias.mean())],
        ]
