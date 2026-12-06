"""Vista Monte Carlo — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from app.vista.debounce import Debouncer
from app.vista.figuras import fig_error_loglog, fig_mc_barras
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaMonteCarlo(ttk.Frame):
    def __init__(self, master, n_ini: int = 5000, **kwargs):
        super().__init__(master, **kwargs)
        self._on_simular: Optional[Callable] = None
        self._on_datos: Optional[Callable] = None
        self._on_informe: Optional[Callable] = None
        self._csv = []
        self._n_ini = n_ini
        self._debouncer: Optional[Debouncer] = None
        self._construir()

    def set_callbacks(self, *, simular, datos=None, informe=None) -> None:
        self._on_simular = simular
        self._on_datos = datos
        self._on_informe = informe
        self._debouncer = Debouncer(self, simular, delay_ms=450)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="T:").pack(side=tk.LEFT)
        self.var_T = tk.StringVar(value="24")
        self.var_T.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_T, width=6).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="N:").pack(side=tk.LEFT)
        self.var_N = tk.StringVar(value=str(self._n_ini))
        self.var_N.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_N, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Simular", command=lambda: self._on_simular and self._on_simular()).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._png).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            top,
            text="Datos simulación (Excel)",
            command=lambda: self._on_datos and self._on_datos(),
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            top,
            text="Informe ejecutivo (PDF)",
            command=lambda: self._on_informe and self._on_informe(),
        ).pack(side=tk.LEFT, padx=4)
        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor=tk.W, padx=8)
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.pbar, self.perr = PanelGrafica(self.nb), PanelGrafica(self.nb)
        self.nb.add(self.pbar, text="Frecuencias vs π(T)")
        self.nb.add(self.perr, text="Error vs N")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def leer_params(self) -> tuple[int, int]:
        return int(self.var_T.get()), int(self.var_N.get())

    def sincronizar_n(self, n: int) -> None:
        """Actualiza N desde el estado global sin disparar debounce en bucle."""
        actual = self.var_N.get()
        if actual != str(n):
            self.var_N.set(str(n))

    def mostrar(self, res: dict) -> None:
        self.pbar.mostrar(fig_mc_barras(res["freq"], res["pi_t"], res["estados"]))
        self.perr.mostrar(fig_error_loglog(res["mc"], n_actual=res.get("N")))
        self.lbl.configure(text=res["etiqueta"])
        escribir_paso(self.paso, res["paso"])
        self._csv = res["csv"]

    def set_busy(self, busy: bool) -> None:
        if busy:
            self.lbl.configure(text="Simulando…")

    def _png(self) -> None:
        (self.pbar if self.nb.index(self.nb.select()) == 0 else self.perr).exportar_png("mc.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Simule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="montecarlo.csv")
