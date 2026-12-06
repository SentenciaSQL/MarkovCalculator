"""Vista LGN/TLC — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from app.vista.debounce import Debouncer
from app.vista.figuras import fig_lgn, fig_tlc
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaLGNTLC(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._debouncer: Optional[Debouncer] = None
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular
        self._debouncer = Debouncer(self, calcular, delay_ms=400)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="T trayectoria:").pack(side=tk.LEFT)
        self.var_T = tk.StringVar(value="5000")
        self.var_T.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_T, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="n (TLC):").pack(side=tk.LEFT, padx=(8, 0))
        self.var_n = tk.IntVar(value=30)
        self.lbl_n = ttk.Label(top, text="n=30")
        self.scale = ttk.Scale(top, from_=5, to=100, orient=tk.HORIZONTAL, command=self._on_scale, length=160)
        self.scale.set(30)
        self.scale.pack(side=tk.LEFT, padx=4)
        self.lbl_n.pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=lambda: self._on_calcular and self._on_calcular()).pack(
            side=tk.LEFT, padx=8
        )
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
        if self._debouncer:
            self._debouncer.trigger()

    def leer_params(self) -> tuple[int, int]:
        return int(self.var_T.get()), int(self.var_n.get())

    def mostrar(self, res: dict) -> None:
        self.plgn.mostrar(fig_lgn(res["prom"], res["mu"]))
        self.ptlc.mostrar(fig_tlc(res["medias"], res["mu"], res["sd"], res["n"]))
        escribir_paso(self.paso, res["paso"])
        self._csv = res["csv"]

    def _png(self) -> None:
        (self.plgn if self.nb.index(self.nb.select()) == 0 else self.ptlc).exportar_png("lgn_tlc.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="lgn_tlc.csv")
