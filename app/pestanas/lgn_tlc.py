"""Pestaña LGN y TLC — Ejes 11–12."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from app.estado import EstadoApp
from app.figuras import fig_lgn, fig_tlc
from app.graficas import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso
from markov_streaming.asintotica import lgn_cadena, tlc_promedios
from markov_streaming.markov import estacionaria_sistema
from markov_streaming.variables import esperanza, varianza


class PestanaLGNTLC(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._csv: list[list[object]] = []
        self._busy = False
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(180, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="T trayectoria:").pack(side=tk.LEFT)
        self.var_T = tk.StringVar(value="5000")
        ttk.Entry(top, textvariable=self.var_T, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="n (TLC):").pack(side=tk.LEFT, padx=(8, 0))
        self.var_n = tk.IntVar(value=30)
        self.lbl_n = ttk.Label(top, text="n=30")
        self.scale = ttk.Scale(top, from_=5, to=100, orient=tk.HORIZONTAL, command=self._on_scale, length=160)
        self.scale.set(30)
        self.scale.pack(side=tk.LEFT, padx=4)
        self.lbl_n.pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._png).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.plgn, self.ptlc = PanelGrafica(self.nb), PanelGrafica(self.nb)
        self.nb.add(self.plgn, text="LGN / ergódico")
        self.nb.add(self.ptlc, text="TLC")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def _on_scale(self, _=None) -> None:
        n = int(float(self.scale.get()))
        self.var_n.set(n)
        if hasattr(self, "lbl_n"):
            self.lbl_n.configure(text=f"n={n}")

    def _png(self) -> None:
        (self.plgn if self.nb.index(self.nb.select()) == 0 else self.ptlc).exportar_png("lgn_tlc.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="lgn_tlc.csv")

    def calcular(self) -> None:
        if self._busy:
            return
        try:
            T = int(self.var_T.get())
            n = int(self.var_n.get())
            if T < 50 or n < 2:
                raise ValueError
        except ValueError:
            messagebox.showerror("LGN/TLC", "T≥50 y n≥2.")
            return
        self._busy = True
        P, R, semilla = self.estado.P.copy(), self.estado.ingresos.copy(), self.estado.semilla

        def trabajo():
            try:
                import numpy as np

                rng = np.random.default_rng(semilla)
                pi = estacionaria_sistema(P)
                mu = esperanza(R, pi)
                sd = varianza(R, pi) ** 0.5
                _, prom = lgn_cadena(P, R, T, rng, x0=1)
                medias = tlc_promedios(R, pi, n, 10000, rng)
                fig1 = fig_lgn(prom, mu)
                fig2 = fig_tlc(medias, mu, sd, n)
                self.after(0, lambda: self._ok(prom, mu, sd, n, medias, fig1, fig2))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("LGN/TLC", str(exc)))
            finally:
                self.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _ok(self, prom, mu, sd, n, medias, fig1, fig2) -> None:
        self.plgn.mostrar(fig1)
        self.ptlc.mostrar(fig2)
        escribir_paso(
            self.paso,
            "\n".join(
                [
                    "Eje 12 (LGN / ergódico): (1/t)∑ R_k → E_π[R]",
                    f"  E[R]={mu:.2f} · promedio final={prom[-1]:.3f}",
                    "Eje 11 (TLC): R̄_n ≈ N(μ, σ²/n)",
                    f"  σ={sd:.2f}, n={n}, σ/√n={sd / (n ** 0.5):.4f}",
                    f"  media de medias={medias.mean():.3f}",
                ]
            ),
        )
        self._csv = [
            ["E_R", mu],
            ["sigma", sd],
            ["promedio_final", float(prom[-1])],
            ["n", n],
            ["media_de_medias", float(medias.mean())],
        ]
