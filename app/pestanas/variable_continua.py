"""
Pestaña Variable continua — horas diarias H ~ mezcla exponencial y KS.
Eje 12.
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
from markov_streaming.analisis import (
    estadistico_ks_mezcla,
    mezclar_horas_exponenciales,
)
from markov_streaming.ejes import describir_eje
from markov_streaming.graficos import fig_horas_exponencial
from markov_streaming.markov import distribucion_estacionaria


class PestanaVariableContinua(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._ultimo_csv: list[list[object]] = []
        self._busy = False
        self._construir()
        estado.suscribir(lambda _e: self.simular())
        self.after(140, self.simular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Medias Exp por plan (h):").pack(side=tk.LEFT)
        self.vars_m = []
        for i, nombre in enumerate(self.estado.estados):
            ttk.Label(top, text=nombre[:3]).pack(side=tk.LEFT, padx=(8, 0))
            v = tk.StringVar(value=f"{self.estado.medias_horas[i]:.1f}")
            ttk.Entry(top, textvariable=v, width=5).pack(side=tk.LEFT)
            self.vars_m.append(v)
        ttk.Label(top, text="n=").pack(side=tk.LEFT, padx=(10, 0))
        self.var_n = tk.StringVar(value=str(self.estado.n_horas))
        ttk.Entry(top, textvariable=self.var_n, width=7).pack(side=tk.LEFT)
        ttk.Button(top, text="Simular", command=self.simular).pack(side=tk.LEFT, padx=8)
        ttk.Button(
            top, text="Exportar gráfica (PNG)", command=lambda: self.panel.exportar_png("horas.png")
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._export_csv).pack(
            side=tk.LEFT, padx=4
        )

        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor=tk.W, padx=8)

        self.panel = PanelGrafica(self)
        self.panel.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.marco_paso, self.txt_paso = panel_paso_a_paso(self)
        self.marco_paso.pack(fill=tk.BOTH, padx=8, pady=6)

    def _export_csv(self) -> None:
        if not self._ultimo_csv:
            messagebox.showwarning("CSV", "Simule primero.")
            return
        exportar_csv(
            self._ultimo_csv,
            encabezados=["concepto", "valor"],
            nombre_sugerido="variable_continua.csv",
        )

    def simular(self) -> None:
        if self._busy:
            return
        try:
            medias = np.array(
                [float(v.get().replace(",", ".")) for v in self.vars_m], dtype=float
            )
            n = int(self.var_n.get())
            if n < 10 or np.any(medias <= 0):
                raise ValueError("n≥10 y medias > 0")
        except ValueError as exc:
            messagebox.showerror("Continua", f"Parámetros inválidos: {exc}")
            return

        self._busy = True
        self.lbl.configure(text="Simulando…")
        semilla = self.estado.semilla
        P = self.estado.P.copy()

        def trabajo():
            try:
                pi = distribucion_estacionaria(P)
                muestra = mezclar_horas_exponenciales(medias, pi, n, semilla)
                ks = estadistico_ks_mezcla(muestra, medias, pi)
                fig = fig_horas_exponencial(muestra, medias, pi)
                self.after(0, lambda: self._mostrar(muestra, medias, pi, ks, fig, n))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Continua", str(exc)))
            finally:
                self.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _mostrar(self, muestra, medias, pi, ks, fig, n) -> None:
        self.estado.medias_horas = medias
        self.estado.n_horas = n
        self.panel.mostrar(fig)
        self.lbl.configure(
            text=f"n={n}  |  media muestral={muestra.mean():.3f} h  |  KS={ks:.4f}"
        )
        medias_txt = ", ".join(f"{m:.1f}" for m in medias)
        pi_txt = ", ".join(f"{p:.3f}" for p in pi)
        escribir_paso(
            self.txt_paso,
            "\n".join(
                [
                    describir_eje(12),
                    "",
                    f"H | plan=i  ~  Exponencial(media=m_i),  m=[{medias_txt}]",
                    f"Plan ~ π = [{pi_txt}]",
                    "FDA mezcla: F(x)= ∑ π_i (1 − e^{−x/m_i})",
                    f"Estadístico KS = sup |F_n − F| = {ks:.4f}",
                    f"(semilla={self.estado.semilla}, n={n})",
                ]
            ),
        )
        self._ultimo_csv = [
            ["KS", ks],
            ["media_muestral", float(muestra.mean())],
            ["n", n],
            *[[f"media_{self.estado.estados[i]}", float(medias[i])] for i in range(4)],
        ]
