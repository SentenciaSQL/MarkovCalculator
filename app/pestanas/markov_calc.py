"""
Pestaña Calculadora de Markov — P^t, π(t), estacionaria, espectro, mezcla.
Ejes 13–17.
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
from markov_streaming.graficos import fig_evolucion_pi, fig_independencia_inicial
from markov_streaming.markov import (
    autovalores_P,
    distribucion_estacionaria,
    es_regular,
    estacionaria_autovector,
    evolucionar,
    tiempo_mezcla,
    tiempos_retorno_medios,
)


class PestanaMarkov(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._ultimo_csv: list[dict] = []
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(100, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Horizonte t (meses):").pack(side=tk.LEFT)
        self.var_t = tk.StringVar(value="12")
        ttk.Entry(top, textvariable=self.var_t, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Exportar gráfica (PNG)", command=self._export_png).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Exportar resultados (CSV)", command=self._export_csv).pack(
            side=tk.LEFT, padx=4
        )

        cuerpo = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        cuerpo.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        izq = ttk.Frame(cuerpo)
        der = ttk.Frame(cuerpo)
        cuerpo.add(izq, weight=1)
        cuerpo.add(der, weight=1)

        self.txt_res = tk.Text(izq, height=22, wrap=tk.WORD, font=("Consolas", 10))
        self.txt_res.pack(fill=tk.BOTH, expand=True)

        self.nb_graf = ttk.Notebook(der)
        self.nb_graf.pack(fill=tk.BOTH, expand=True)
        self.panel1 = PanelGrafica(self.nb_graf)
        self.panel2 = PanelGrafica(self.nb_graf)
        self.nb_graf.add(self.panel1, text="Evolución π(t)")
        self.nb_graf.add(self.panel2, text="Indep. del inicio")

        self.marco_paso, self.txt_paso = panel_paso_a_paso(self)
        self.marco_paso.pack(fill=tk.BOTH, padx=8, pady=6)

    def _export_png(self) -> None:
        tab = self.nb_graf.index(self.nb_graf.select())
        (self.panel1 if tab == 0 else self.panel2).exportar_png("markov.png")

    def _export_csv(self) -> None:
        if not self._ultimo_csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._ultimo_csv, nombre_sugerido="markov_resultados.csv")

    def calcular(self) -> None:
        try:
            t = int(self.var_t.get())
            if t < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Markov", "t debe ser un entero ≥ 0.")
            return
        try:
            P = self.estado.P
            pi0 = self.estado.pi0
            nombres = self.estado.estados
            Pt, pi_t = evolucionar(pi0, P, t)
            pi_lin = distribucion_estacionaria(P)
            pi_eig = estacionaria_autovector(P)
            w, lam2 = autovalores_P(P)
            tmix = tiempo_mezcla(P, epsilon=0.01, pi=pi_lin)
            regular, k_reg, _ = es_regular(P)
            retornos = tiempos_retorno_medios(pi_lin)

            lineas = []
            lineas.append(f"=== P^{t} ===")
            lineas.append(np.array2string(Pt, precision=4, suppress_small=True))
            lineas.append("")
            lineas.append(
                f"π({t}) = π(0) P^{t} = ["
                + ", ".join(f"{x:.4f}" for x in pi_t)
                + "]"
            )
            lineas.append("")
            lineas.append(
                "Regularidad: "
                + (
                    f"sí, menor k con P^k > 0 es k={k_reg}"
                    if regular
                    else "no detectada en el límite buscado"
                )
            )
            lineas.append(
                "π estacionaria (sistema lineal): ["
                + ", ".join(f"{x:.4f}" for x in pi_lin)
                + "]"
            )
            lineas.append(
                "π estacionaria (autovector):     ["
                + ", ".join(f"{x:.4f}" for x in pi_eig)
                + "]"
            )
            lineas.append(
                f"Diferencia máx. entre métodos: {np.max(np.abs(pi_lin - pi_eig)):.2e}"
            )
            lineas.append(
                "Autovalores: ["
                + ", ".join(f"{z.real:.4f}{z.imag:+.4f}j" for z in w)
                + f"]  |λ₂|={lam2:.3f}"
            )
            lineas.append(f"Tiempo de mezcla (ε=0.01, peor caso): {tmix} meses")
            lineas.append(
                "Tiempos medios de retorno 1/π_i: ["
                + ", ".join(f"{x:.3f}" for x in retornos)
                + "]"
            )
            self.txt_res.delete("1.0", tk.END)
            self.txt_res.insert(tk.END, "\n".join(lineas))

            paso = [
                describir_eje(14),
                describir_eje(15),
                describir_eje(17),
                "",
                f"π(t) = π(0) P^t",
                f"π(0) = [{', '.join(f'{x:.3f}' for x in pi0)}]",
                f"π({t}) = [{', '.join(f'{x:.4f}' for x in pi_t)}]",
                "",
                "Sistema lineal: π(P−I)=0, ∑π_i=1",
                "π ≈ [" + ", ".join(f"{x:.3f}" for x in pi_lin) + "]",
                f"|λ₂| = {lam2:.3f}  →  tiempo de mezcla ≈ {tmix} (ε=0.01)",
                "m_i = 1/π_i = [" + ", ".join(f"{x:.2f}" for x in retornos) + "]",
            ]
            escribir_paso(self.txt_paso, "\n".join(paso))

            self.panel1.mostrar(fig_evolucion_pi(pi0, P, T=max(t, 40), estados=nombres, pi=pi_lin))
            self.panel2.mostrar(fig_independencia_inicial(P, T=max(t, 40), estados=nombres))

            self._ultimo_csv = [
                {
                    "concepto": "pi_estacionaria",
                    **{nombres[i]: float(pi_lin[i]) for i in range(4)},
                },
                {
                    "concepto": f"pi_{t}",
                    **{nombres[i]: float(pi_t[i]) for i in range(4)},
                },
                {"concepto": "lambda2_mod", "valor": float(lam2)},
                {"concepto": "tiempo_mezcla", "valor": int(tmix)},
                {"concepto": "k_regularidad", "valor": k_reg if k_reg is not None else ""},
            ]
        except Exception as exc:
            messagebox.showerror("Markov", f"Error en el cálculo:\n{exc}")
