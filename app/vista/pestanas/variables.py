"""Vista variables discretas — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from app.vista.figuras import fig_heatmap, fig_pmf_fda
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaVariablesDiscretas(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Y = aR + b · a=").pack(side=tk.LEFT)
        self.var_a = tk.StringVar(value="0.7")
        ttk.Entry(top, textvariable=self.var_a, width=6).pack(side=tk.LEFT)
        ttk.Label(top, text=" b=").pack(side=tk.LEFT)
        self.var_b = tk.StringVar(value="-1")
        ttk.Entry(top, textvariable=self.var_b, width=6).pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=lambda: self._on_calcular and self._on_calcular()).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._png).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)

        mid = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        mid.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        izq, der = ttk.Frame(mid), ttk.Frame(mid)
        mid.add(izq, weight=1)
        mid.add(der, weight=1)
        self.txt = tk.Text(izq, wrap=tk.WORD, font=("Consolas", 10))
        self.txt.pack(fill=tk.BOTH, expand=True)
        self.nb = ttk.Notebook(der)
        self.nb.pack(fill=tk.BOTH, expand=True)
        self.pmf, self.heat = PanelGrafica(self.nb), PanelGrafica(self.nb)
        self.nb.add(self.pmf, text="PMF / FDA")
        self.nb.add(self.heat, text="Conjunta")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def leer_ab(self) -> tuple[float, float]:
        return float(self.var_a.get().replace(",", ".")), float(self.var_b.get().replace(",", "."))

    def mostrar(self, res: dict) -> None:
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.END, res["texto"])
        escribir_paso(self.paso, res["paso"])
        self.pmf.mostrar(fig_pmf_fda(res["R"], res["pi"], res["vals"], res["F"]))
        self.heat.mostrar(fig_heatmap(res["J"], res["estados"]))
        self._csv = res["csv"]

    def _png(self) -> None:
        (self.pmf if self.nb.index(self.nb.select()) == 0 else self.heat).exportar_png("variables.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="variables.csv")
