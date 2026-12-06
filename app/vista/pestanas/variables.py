"""Vista variables discretas — Ejes 1–8 (incluye geométrica)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from app.vista.debounce import Debouncer
from app.vista.figuras import fig_geometrica, fig_heatmap, fig_pmf_fda
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaVariablesDiscretas(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._ultimo_paso = ""
        self._debouncer: Optional[Debouncer] = None
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular
        self._debouncer = Debouncer(self, calcular, delay_ms=350)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Y = aR + b · a=").pack(side=tk.LEFT)
        self.var_a = tk.StringVar(value="0.7")
        self.var_a.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_a, width=6).pack(side=tk.LEFT)
        ttk.Label(top, text=" b=").pack(side=tk.LEFT)
        self.var_b = tk.StringVar(value="-1")
        self.var_b.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_b, width=6).pack(side=tk.LEFT)
        ttk.Label(top, text="  Plan eje 8:").pack(side=tk.LEFT, padx=(10, 0))
        self.var_plan = tk.StringVar(value="Premium")
        self.cmb_plan = ttk.Combobox(
            top,
            textvariable=self.var_plan,
            values=("Inactivo", "Básico", "Estándar", "Premium"),
            width=10,
            state="readonly",
        )
        self.cmb_plan.bind("<<ComboboxSelected>>", lambda *_: self._debouncer and self._debouncer.trigger())
        self.cmb_plan.pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Calcular", command=lambda: self._on_calcular and self._on_calcular()).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._png).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._csv_btn).pack(side=tk.LEFT, padx=4)
        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor=tk.W, padx=8)

        mid = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        mid.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        izq, der = ttk.Frame(mid), ttk.Frame(mid)
        mid.add(izq, weight=1)
        mid.add(der, weight=1)
        self.txt = tk.Text(izq, wrap=tk.WORD, font=("Consolas", 10))
        self.txt.pack(fill=tk.BOTH, expand=True)
        self.nb = ttk.Notebook(der)
        self.nb.pack(fill=tk.BOTH, expand=True)
        self.pmf = PanelGrafica(self.nb)
        self.heat = PanelGrafica(self.nb)
        self.geo = PanelGrafica(self.nb)
        self.nb.add(self.pmf, text="PMF / FDA")
        self.nb.add(self.heat, text="Conjunta")
        self.nb.add(self.geo, text="Eje 8 · Geométrica")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def leer_ab(self) -> tuple[float, float]:
        return float(self.var_a.get().replace(",", ".")), float(self.var_b.get().replace(",", "."))

    def leer_plan_eje8(self) -> int:
        mapa = {"Inactivo": 0, "Básico": 1, "Estándar": 2, "Premium": 3}
        return mapa.get(self.var_plan.get(), 3)

    def mostrar(self, res: dict) -> None:
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.END, res["texto"])
        self._ultimo_paso = res["paso"]
        escribir_paso(self.paso, self._ultimo_paso)
        self.pmf.mostrar(fig_pmf_fda(res["R"], res["pi"], res["vals"], res["F"]))
        self.heat.mostrar(fig_heatmap(res["J"], res["estados"]))
        self._csv = list(res["csv"])

    def mostrar_eje8(self, res8: dict) -> None:
        g = res8["g"]
        self.geo.mostrar(fig_geometrica(g["k"], g["pmf_teo"], g["pmf_emp"], res8["nombre_estado"]))
        actual = self.txt.get("1.0", tk.END).rstrip()
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.END, actual + "\n\n" + res8["texto"])
        self._ultimo_paso = (self._ultimo_paso + "\n\n" + res8["paso"]).strip()
        escribir_paso(self.paso, self._ultimo_paso)
        self.lbl.configure(
            text=(
                f"Eje 8 · {res8['nombre_estado']}: "
                f"E[T] teo={g['E_teo']:.2f} · emp={g['E_emp']:.2f}"
            )
        )
        self._csv = self._csv + res8["csv"]

    def set_busy_eje8(self, busy: bool) -> None:
        if busy:
            self.lbl.configure(text="Eje 8: simulando permanencia geométrica…")

    def _png(self) -> None:
        idx = self.nb.index(self.nb.select())
        paneles = [self.pmf, self.heat, self.geo]
        paneles[idx].exportar_png("variables.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="variables.csv")
