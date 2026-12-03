"""Pestaña Variables discretas — Ejes 1–7 (PMF, momentos, conjunta, ρ)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.figuras import fig_heatmap, fig_pmf_fda
from app.graficas import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso
from markov_streaming.markov import estacionaria_sistema
from markov_streaming.variables import (
    covarianza,
    conjunta_transicion,
    esperanza,
    ejemplo_cov_cero_dependientes,
    fda_discreta,
    pmf_de_funcion,
    son_independientes,
    varianza,
)


class PestanaVariablesDiscretas(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._csv: list[list[object]] = []
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(120, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Y = aR + b · a=").pack(side=tk.LEFT)
        self.var_a = tk.StringVar(value="0.7")
        ttk.Entry(top, textvariable=self.var_a, width=6).pack(side=tk.LEFT)
        ttk.Label(top, text=" b=").pack(side=tk.LEFT)
        self.var_b = tk.StringVar(value="-1")
        ttk.Entry(top, textvariable=self.var_b, width=6).pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=8)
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
        self.pmf = PanelGrafica(self.nb)
        self.heat = PanelGrafica(self.nb)
        self.nb.add(self.pmf, text="PMF / FDA")
        self.nb.add(self.heat, text="Conjunta")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def _png(self) -> None:
        (self.pmf if self.nb.index(self.nb.select()) == 0 else self.heat).exportar_png("variables.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["concepto", "valor"], nombre_sugerido="variables.csv")

    def calcular(self) -> None:
        try:
            a = float(self.var_a.get().replace(",", "."))
            b = float(self.var_b.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Variables", "a y b numéricos.")
            return
        try:
            P, R = self.estado.P, self.estado.ingresos
            pi = estacionaria_sistema(P)
            mu = esperanza(R, pi)
            var = varianza(R, pi)
            sigma = var ** 0.5
            vals, F = fda_discreta(R, pi)
            g = lambda r: a * r + b
            ys, yp = pmf_de_funcion(R, pi, g)
            ey = esperanza(ys, yp)
            J = conjunta_transicion(pi, P)
            cov = covarianza(J, R, R)
            rho = cov / var
            indep, maxdiff = son_independientes(J)
            Jd, d, z = ejemplo_cov_cero_dependientes()
            cov0 = covarianza(Jd, d, z)
            indep0, _ = son_independientes(Jd)

            self.txt.delete("1.0", tk.END)
            self.txt.insert(
                tk.END,
                "\n".join(
                    [
                        "PMF de R (= π): " + ", ".join(f"P(R={r:.0f})={p:.4f}" for r, p in zip(R, pi)),
                        f"E[R]={mu:.4f}  Var={var:.4f}  σ={sigma:.4f}",
                        f"Y=aR+b → soporte={ys}, E[Y]={ey:.4f}",
                        f"Cov(R_t,R_t+1)={cov:.4f}  ρ={rho:.3f}",
                        f"Independientes={indep} (max_diff={maxdiff:.3e})",
                        f"Ejemplo Cov=0 pero dependientes: Cov(D,Z)={cov0:.4f}, indep={indep0}",
                        "",
                        "Conjunta:",
                        np.array2string(J, precision=4),
                    ]
                ),
            )
            escribir_paso(
                self.paso,
                "\n".join(
                    [
                        "Eje 3: E[R] = "
                        + " + ".join(f"{r:.0f}·{p:.3f}" for r, p in zip(R, pi))
                        + f" = {mu:.2f}",
                        f"Eje 4: Var(R)=E[(R−μ)²]={var:.4f}, σ={sigma:.2f}",
                        f"Eje 7: Y=aR+b → E[Y]={ey:.2f}",
                        f"Ejes 5–6: Cov={cov:.2f}, ρ={rho:.3f}; independientes={indep}",
                        f"Contraejemplo: Cov(D,Z)={cov0:.4f}=0 pero indep={indep0}",
                    ]
                ),
            )
            self.pmf.mostrar(fig_pmf_fda(R, pi, vals, F))
            self.heat.mostrar(fig_heatmap(J, self.estado.estados))
            self._csv = [
                ["E_R", mu],
                ["Var_R", var],
                ["sigma", sigma],
                ["rho", rho],
                ["cov", cov],
                ["E_Y", ey],
            ]
        except Exception as exc:
            messagebox.showerror("Variables", str(exc))
