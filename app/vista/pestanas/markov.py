"""Vista Calculadora Markov — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from app.vista.figuras import fig_evolucion, fig_grafo_transicion, fig_iniciales
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaMarkov(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._paneles: list[PanelGrafica] = []
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="t (meses):").pack(side=tk.LEFT)
        self.var_t = tk.StringVar(value="12")
        ttk.Entry(top, textvariable=self.var_t, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Calcular", command=lambda: self._on_calcular and self._on_calcular()).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._png).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)

        cuerpo = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        cuerpo.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        izq, der = ttk.Frame(cuerpo), ttk.Frame(cuerpo)
        cuerpo.add(izq, weight=1)
        cuerpo.add(der, weight=1)
        self.txt = tk.Text(izq, wrap=tk.WORD, font=("Consolas", 10))
        self.txt.pack(fill=tk.BOTH, expand=True)
        self.nb = ttk.Notebook(der)
        self.nb.pack(fill=tk.BOTH, expand=True)
        self.p1 = PanelGrafica(self.nb)
        self.p2 = PanelGrafica(self.nb)
        self.p3 = PanelGrafica(self.nb)
        self._paneles = [self.p1, self.p2, self.p3]
        self.nb.add(self.p1, text="Evolución π(t)")
        self.nb.add(self.p2, text="Indep. del inicio")
        self.nb.add(self.p3, text="Grafo P")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def leer_t(self) -> int:
        return int(self.var_t.get())

    def mostrar(self, res: dict) -> None:
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.END, res["texto"])
        escribir_paso(self.paso, res["paso"])
        self.p1.mostrar(fig_evolucion(res["traj"], res["pi"], res["estados"]))
        self.p2.mostrar(fig_iniciales(res["iniciales"], res["pi"], res["estados"]))
        self.p3.mostrar(fig_grafo_transicion(res["P"], res["estados"]))
        self._csv = res["csv"]

    def _png(self) -> None:
        idx = self.nb.index(self.nb.select())
        nombres = ["markov_evolucion.png", "markov_iniciales.png", "markov_grafo_P.png"]
        self._paneles[idx].exportar_png(nombres[idx])

    def _csv_btn(self) -> None:
        from tkinter import messagebox

        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, nombre_sugerido="markov.csv")
