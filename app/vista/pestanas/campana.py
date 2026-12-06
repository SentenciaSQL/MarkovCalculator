"""Vista campaña — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional, Sequence

import numpy as np

from app.vista.debounce import Debouncer
from app.vista.figuras import fig_campana
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaCampana(ttk.Frame):
    def __init__(self, master, costo_ini: float, fila_ini: Sequence[float], **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._costo_ini = costo_ini
        self._fila_ini = list(fila_ini)
        self._debouncer: Optional[Debouncer] = None
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular
        self._debouncer = Debouncer(self, calcular, delay_ms=250)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Costo:").pack(side=tk.LEFT)
        self.var_costo = tk.StringVar(value=f"{self._costo_ini:.2f}")
        self.var_costo.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_costo, width=7).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="Fila Básico →").pack(side=tk.LEFT, padx=(8, 0))
        self.vars_fila = []
        for x in self._fila_ini:
            v = tk.StringVar(value=f"{x:.2f}")
            v.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
            ttk.Entry(top, textvariable=v, width=6).pack(side=tk.LEFT, padx=2)
            self.vars_fila.append(v)
        ttk.Label(top, text="Horizonte:").pack(side=tk.LEFT, padx=(8, 0))
        self.var_h = tk.IntVar(value=24)
        self.lbl_h = ttk.Label(top, text="24")
        self.scale = ttk.Scale(top, from_=1, to=24, orient=tk.HORIZONTAL, command=self._on_scale, length=140)
        self.scale.set(24)
        self.scale.pack(side=tk.LEFT, padx=4)
        self.lbl_h.pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=lambda: self._on_calcular and self._on_calcular()).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(top, text="Exportar gráfica (PNG)", command=lambda: self.panel.exportar_png("campana.png")).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)
        self.lbl = ttk.Label(self, text="", font=("Segoe UI", 10, "bold"))
        self.lbl.pack(anchor=tk.W, padx=8, pady=4)
        self.panel = PanelGrafica(self)
        self.panel.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def _on_scale(self, _=None) -> None:
        h = int(float(self.scale.get()))
        self.var_h.set(h)
        if hasattr(self, "lbl_h"):
            self.lbl_h.configure(text=str(h))
        if self._debouncer:
            self._debouncer.trigger()

    def leer_params(self) -> tuple[float, np.ndarray, int]:
        costo = float(self.var_costo.get().replace(",", "."))
        fila = np.array([float(v.get().replace(",", ".")) for v in self.vars_fila], float)
        return costo, fila, int(self.var_h.get())

    def mostrar(self, res: dict) -> None:
        hmax = int(res["hs"][-1]) if len(res["hs"]) else None
        self.panel.mostrar(fig_campana(res["hs"], res["gs"], h_marca=hmax))
        self.lbl.configure(text=res["etiqueta"])
        escribir_paso(self.paso, res["paso"])
        self._csv = res["csv"]

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["horizonte", "ganancia"], nombre_sugerido="campana.csv")
