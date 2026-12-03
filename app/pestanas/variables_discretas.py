"""
Pestaña Variables aleatorias discretas — PMF, momentos, conjunta, ρ.
Ejes 5–11.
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
from markov_streaming.ejes import describir_eje
from markov_streaming.graficos import fig_heatmap_conjunta, fig_pmf_fda
from markov_streaming.markov import distribucion_estacionaria
from markov_streaming.variables import (
    correlacion_consecutiva,
    covarianza_consecutiva,
    conjunta_consecutiva,
    desviacion_R,
    esperanza_R,
    ejemplo_cov_cero_dependientes,
    fda_discreta,
    pmf_ingreso,
    prueba_independencia_conjunta,
    transformar_lineal,
    varianza_R,
)


class PestanaVariablesDiscretas(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._ultimo_csv: list[list[object]] = []
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(120, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Y = aR + b   a=").pack(side=tk.LEFT)
        self.var_a = tk.StringVar(value="1")
        ttk.Entry(top, textvariable=self.var_a, width=6).pack(side=tk.LEFT)
        ttk.Label(top, text=" b=").pack(side=tk.LEFT)
        self.var_b = tk.StringVar(value="0")
        ttk.Entry(top, textvariable=self.var_b, width=6).pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._export_png).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._export_csv).pack(
            side=tk.LEFT, padx=4
        )

        mid = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        mid.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        izq = ttk.Frame(mid)
        der = ttk.Frame(mid)
        mid.add(izq, weight=1)
        mid.add(der, weight=1)

        self.txt_res = tk.Text(izq, wrap=tk.WORD, font=("Consolas", 10))
        self.txt_res.pack(fill=tk.BOTH, expand=True)

        self.nb_graf = ttk.Notebook(der)
        self.nb_graf.pack(fill=tk.BOTH, expand=True)
        self.panel_pmf = PanelGrafica(self.nb_graf)
        self.panel_heat = PanelGrafica(self.nb_graf)
        self.nb_graf.add(self.panel_pmf, text="PMF / FDA")
        self.nb_graf.add(self.panel_heat, text="Conjunta")

        self.marco_paso, self.txt_paso = panel_paso_a_paso(self)
        self.marco_paso.pack(fill=tk.BOTH, padx=8, pady=6)

    def _export_png(self) -> None:
        tab = self.nb_graf.index(self.nb_graf.select())
        (self.panel_pmf if tab == 0 else self.panel_heat).exportar_png("variables.png")

    def _export_csv(self) -> None:
        if not self._ultimo_csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(
            self._ultimo_csv,
            encabezados=["concepto", "valor"],
            nombre_sugerido="variables_discretas.csv",
        )

    def calcular(self) -> None:
        try:
            a = float(self.var_a.get().replace(",", "."))
            b = float(self.var_b.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Variables", "a y b deben ser numéricos.")
            return
        try:
            P = self.estado.P
            r = self.estado.ingresos
            pi = distribucion_estacionaria(P)
            vals, probs = pmf_ingreso(pi, r)
            mu = esperanza_R(pi, r)
            var_def = varianza_R(pi, r, por_atajo=False)
            var_at = varianza_R(pi, r, por_atajo=True)
            sigma = desviacion_R(pi, r)
            v_fda, F = fda_discreta(vals, probs)
            ey, vary = transformar_lineal(a, b, mu, var_at)
            joint = conjunta_consecutiva(P, pi)
            cov = covarianza_consecutiva(P, r, pi)
            rho = correlacion_consecutiva(P, r, pi)
            indep = prueba_independencia_conjunta(joint)
            ej = ejemplo_cov_cero_dependientes()

            paso = [
                describir_eje(7),
                describir_eje(8),
                describir_eje(11),
                "",
                f"E[R] = {' + '.join(f'{ri:.0f}·{pi_i:.3f}' for ri, pi_i in zip(r, pi))} = {mu:.2f}",
                f"Var(R) definición = E[(R−μ)²] = {var_def:.4f}",
                f"Var(R) atajo = E[R²]−μ² = {var_at:.4f}",
                f"σ = √Var(R) = {sigma:.2f}",
                f"Y=aR+b → E[Y]={ey:.2f}, Var(Y)={vary:.4f}",
                f"Cov(R_t, R_t+1) = {cov:.4f},  ρ = {rho:.3f}",
                f"Independencia conjunta: max|J − producto marginales| = {indep['max_diff']:.4e} "
                f"→ independientes={indep['independientes']}",
                "",
                str(ej["mensaje"]),
            ]
            escribir_paso(self.txt_paso, "\n".join(paso))

            texto = [
                "PMF de R bajo π estacionaria:",
            ]
            for v, p in zip(vals, probs):
                texto.append(f"  P(R={v:.0f}) = {p:.4f}")
            texto.extend(
                [
                    f"E[R] = {mu:.4f}",
                    f"Var (definición) = {var_def:.4f}",
                    f"Var (atajo)      = {var_at:.4f}",
                    f"σ = {sigma:.4f}",
                    f"Y = {a}·R + {b} → E[Y]={ey:.4f}, Var(Y)={vary:.4f}",
                    "",
                    "Conjunta π_i P_ij:",
                    np.array2string(joint, precision=4, suppress_small=True),
                    f"Cov={cov:.4f}, ρ={rho:.4f}",
                    f"Prueba independencia: max_diff={indep['max_diff']:.6f}, "
                    f"independientes={indep['independientes']}",
                    "",
                    str(ej["mensaje"]),
                ]
            )
            self.txt_res.delete("1.0", tk.END)
            self.txt_res.insert(tk.END, "\n".join(texto))

            self.panel_pmf.mostrar(fig_pmf_fda(vals, probs, v_fda, F))
            self.panel_heat.mostrar(fig_heatmap_conjunta(joint, self.estado.estados))

            self._ultimo_csv = [
                ["E_R", mu],
                ["Var_def", var_def],
                ["Var_atajo", var_at],
                ["sigma", sigma],
                ["cov", cov],
                ["rho", rho],
                ["E_Y", ey],
                ["Var_Y", vary],
            ]
        except Exception as exc:
            messagebox.showerror("Variables", f"Error:\n{exc}")
