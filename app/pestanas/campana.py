"""
Pestaña Campaña de upgrade — ganancia neta one-shot y break-even.
Eje 20.
"""

from __future__ import annotations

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
    curva_ganancia_campana,
    ganancia_campana,
    horizonte_equilibrio,
)
from markov_streaming.ejes import describir_eje
from markov_streaming.graficos import fig_campana


class PestanaCampana(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._ultimo_csv: list[list[object]] = []
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(200, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(top, text="Costo campaña:").pack(side=tk.LEFT)
        self.var_costo = tk.StringVar(value=f"{self.estado.costo_campana:.2f}")
        ttk.Entry(top, textvariable=self.var_costo, width=7).pack(side=tk.LEFT, padx=4)

        ttk.Label(top, text="Fila Básico →").pack(side=tk.LEFT, padx=(8, 0))
        self.vars_fila = []
        for x in self.estado.fila_campana:
            v = tk.StringVar(value=f"{x:.2f}")
            ttk.Entry(top, textvariable=v, width=6).pack(side=tk.LEFT, padx=2)
            self.vars_fila.append(v)

        ttk.Label(top, text="Horizonte máx:").pack(side=tk.LEFT, padx=(8, 0))
        self.var_h = tk.IntVar(value=24)
        self.lbl_h = ttk.Label(top, text="24")
        self.scale = ttk.Scale(
            top, from_=1, to=24, orient=tk.HORIZONTAL, command=self._on_scale, length=140
        )
        self.scale.set(24)
        self.scale.pack(side=tk.LEFT, padx=4)
        self.lbl_h.pack(side=tk.LEFT)

        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=8)
        ttk.Button(
            top, text="Exportar gráfica (PNG)", command=lambda: self.panel.exportar_png("campana.png")
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._export_csv).pack(
            side=tk.LEFT, padx=4
        )

        self.lbl = ttk.Label(self, text="", font=("Segoe UI", 10, "bold"))
        self.lbl.pack(anchor=tk.W, padx=8, pady=4)

        self.panel = PanelGrafica(self)
        self.panel.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.marco_paso, self.txt_paso = panel_paso_a_paso(self)
        self.marco_paso.pack(fill=tk.BOTH, padx=8, pady=6)

    def _on_scale(self, _val=None) -> None:
        h = int(float(self.scale.get()))
        self.var_h.set(h)
        if hasattr(self, "lbl_h"):
            self.lbl_h.configure(text=str(h))

    def _export_csv(self) -> None:
        if not self._ultimo_csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(
            self._ultimo_csv,
            encabezados=["horizonte", "ganancia"],
            nombre_sugerido="campana.csv",
        )

    def calcular(self) -> None:
        try:
            costo = float(self.var_costo.get().replace(",", "."))
            fila = np.array(
                [float(v.get().replace(",", ".")) for v in self.vars_fila], dtype=float
            )
            hmax = int(self.var_h.get())
            if hmax < 1 or hmax > 24:
                raise ValueError("horizonte 1–24")
            if np.any(fila < 0) or abs(fila.sum() - 1) > 1e-6:
                raise ValueError("la fila de campaña debe ser un vector de probabilidad")
        except ValueError as exc:
            messagebox.showerror("Campaña", f"Datos inválidos: {exc}")
            return
        try:
            P = self.estado.P
            ingresos = self.estado.ingresos
            hs, gs = curva_ganancia_campana(
                P, ingresos, fila, costo, range(1, hmax + 1), estado_inicial=1
            )
            g1 = ganancia_campana(P, ingresos, fila, costo, 1)
            g12 = ganancia_campana(P, ingresos, fila, costo, min(12, hmax))
            be = horizonte_equilibrio(P, ingresos, fila, costo, max_h=hmax)

            self.estado.costo_campana = costo
            self.estado.fila_campana = fila

            self.panel.mostrar(fig_campana(hs, gs))
            be_txt = f"mes {be}" if be is not None else "no alcanzado en el horizonte"
            self.lbl.configure(
                text=(
                    f"G(1)={g1:.2f} USD   |   G(12)={g12:.2f} USD   |   "
                    f"Break-even: {be_txt}"
                )
            )

            # Detalle numérico del mes 1
            # E[R_1 | camp] - E[R_1 | base] - costo
            escribir_paso(
                self.txt_paso,
                "\n".join(
                    [
                        describir_eje(20),
                        "",
                        "Campaña one-shot: se modifica solo la primera transición desde Básico;",
                        "después la cadena vuelve a P.",
                        "El ingreso se cobra tras cada transición.",
                        "",
                        f"Fila campaña Básico = [{', '.join(f'{x:.2f}' for x in fila)}]",
                        f"Costo = {costo:.2f} USD",
                        f"G(1) = E_camp[R_1] − E_base[R_1] − costo = {g1:.2f} USD",
                        f"G(12) = ∑_{{t=1}}^{{12}} (E_camp[R_t]−E_base[R_t]) − costo = {g12:.2f} USD",
                        f"Mes de equilibrio (G(T)≥0): {be_txt}",
                    ]
                ),
            )
            self._ultimo_csv = [[int(h), float(g)] for h, g in zip(hs, gs)]
        except Exception as exc:
            messagebox.showerror("Campaña", f"Error:\n{exc}")
