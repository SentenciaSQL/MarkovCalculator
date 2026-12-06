"""Vista variable continua — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional, Sequence

import numpy as np

from app.vista.debounce import Debouncer
from app.vista.figuras import fig_horas
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaContinua(ttk.Frame):
    def __init__(self, master, nombres: Sequence[str], medias_ini: np.ndarray, n_ini: int, **kwargs):
        super().__init__(master, **kwargs)
        self._on_simular: Optional[Callable] = None
        self._csv = []
        self._nombres = list(nombres)
        self._medias_ini = medias_ini
        self._n_ini = n_ini
        self._debouncer: Optional[Debouncer] = None
        self._construir()

    def set_callbacks(self, *, simular) -> None:
        self._on_simular = simular
        self._debouncer = Debouncer(self, simular, delay_ms=500)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Medias horas/día:").pack(side=tk.LEFT)
        self.vars_m = []
        for i, nombre in enumerate(self._nombres):
            ttk.Label(top, text=nombre[:3]).pack(side=tk.LEFT, padx=(6, 0))
            v = tk.StringVar(value=f"{self._medias_ini[i]:.1f}")
            v.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
            ttk.Entry(top, textvariable=v, width=5).pack(side=tk.LEFT)
            self.vars_m.append(v)
        ttk.Label(top, text="n=").pack(side=tk.LEFT, padx=(8, 0))
        self.var_n = tk.StringVar(value=str(self._n_ini))
        self.var_n.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_n, width=7).pack(side=tk.LEFT)
        ttk.Button(top, text="Simular", command=lambda: self._on_simular and self._on_simular()).pack(
            side=tk.LEFT, padx=8
        )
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

    def leer_params(self) -> tuple[np.ndarray, int]:
        medias = np.array([float(v.get().replace(",", ".")) for v in self.vars_m], float)
        return medias, int(self.var_n.get())

    def mostrar(self, res: dict) -> None:
        self.panel.mostrar(fig_horas(res["H"], res["Fmix"], res["ks"]))
        self.lbl.configure(text=res["etiqueta"])
        escribir_paso(self.paso, res["paso"])
        self._csv = res["csv"]

    def set_busy(self, busy: bool) -> None:
        if busy:
            self.lbl.configure(text="Simulando…")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Simule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="horas.csv")
