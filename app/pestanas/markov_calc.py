"""Pestaña Calculadora de Markov — Ejes 18–20 (+ álgebra 14–17)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.figuras import fig_evolucion, fig_iniciales
from app.graficas import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso
from markov_streaming.algebra import matpow
from markov_streaming.markov import (
    distribucion,
    es_regular,
    estacionaria_espectral,
    estacionaria_sistema,
    tiempo_mezcla,
    trayectoria_distribucion,
)


class PestanaMarkov(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._csv: list[dict] = []
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(100, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="t (meses):").pack(side=tk.LEFT)
        self.var_t = tk.StringVar(value="12")
        ttk.Entry(top, textvariable=self.var_t, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=4)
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
        self.p1, self.p2 = PanelGrafica(self.nb), PanelGrafica(self.nb)
        self.nb.add(self.p1, text="Evolución π(t)")
        self.nb.add(self.p2, text="Indep. del inicio")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def _png(self) -> None:
        (self.p1 if self.nb.index(self.nb.select()) == 0 else self.p2).exportar_png("markov.png")

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, nombre_sugerido="markov.csv")

    def calcular(self) -> None:
        try:
            t = int(self.var_t.get())
            if t < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Markov", "t entero ≥ 0.")
            return
        try:
            P, pi0, nombres = self.estado.P, self.estado.pi0, self.estado.estados
            Pt = matpow(P, t)
            pi_t = distribucion(pi0, P, t)
            pi = estacionaria_sistema(P)
            pi_e, autos = estacionaria_espectral(P)
            lam2 = float(autos[1])
            tmix = tiempo_mezcla(P, pi, 0.01)
            regular, k = es_regular(P)
            retornos = 1.0 / pi
            traj = trayectoria_distribucion(pi0, P, max(t, 40))
            iniciales = {
                "Todo Inactivo": trayectoria_distribucion(np.array([1.0, 0, 0, 0]), P, 40),
                "Todo Básico": trayectoria_distribucion(np.array([0, 1.0, 0, 0]), P, 40),
                "Todo Premium": trayectoria_distribucion(np.array([0, 0, 0, 1.0]), P, 40),
                "Uniforme": trayectoria_distribucion(np.full(4, 0.25), P, 40),
            }

            self.txt.delete("1.0", tk.END)
            self.txt.insert(
                tk.END,
                "\n".join(
                    [
                        f"=== P^{t} ===",
                        np.array2string(Pt, precision=4, suppress_small=True),
                        "",
                        f"π({t}) = [" + ", ".join(f"{x:.4f}" for x in pi_t) + "]",
                        f"Regular: {regular}, k={k}",
                        "π (sistema): [" + ", ".join(f"{x:.4f}" for x in pi) + "]",
                        "π (autovector): [" + ", ".join(f"{x:.4f}" for x in pi_e) + "]",
                        f"max |π_s − π_e| = {np.max(np.abs(pi - pi_e)):.2e}",
                        f"|λ₂| = {lam2:.3f} · mezcla (ε=0.01) = {tmix} meses",
                        "1/π_i = [" + ", ".join(f"{x:.3f}" for x in retornos) + "]",
                    ]
                ),
            )
            escribir_paso(
                self.paso,
                "\n".join(
                    [
                        "Eje 19: π(t) = π(0) P^t",
                        f"π(0)=[{', '.join(f'{x:.3f}' for x in pi0)}]",
                        f"π({t})=[{', '.join(f'{x:.4f}' for x in pi_t)}]",
                        "Eje 20: π(P−I)=0, ∑π=1  →  π≈["
                        + ", ".join(f"{x:.3f}" for x in pi)
                        + "]",
                        f"|λ₂|={lam2:.3f} ⇒ mezcla≈{tmix} meses (ε=0.01)",
                        "m_i=1/π_i = [" + ", ".join(f"{x:.2f}" for x in retornos) + "]",
                    ]
                ),
            )
            self.p1.mostrar(fig_evolucion(traj, pi, nombres))
            self.p2.mostrar(fig_iniciales(iniciales, pi, nombres))
            self._csv = [
                {"concepto": "pi", **{nombres[i]: float(pi[i]) for i in range(4)}},
                {"concepto": f"pi_{t}", **{nombres[i]: float(pi_t[i]) for i in range(4)}},
                {"concepto": "lambda2", "valor": lam2},
                {"concepto": "tiempo_mezcla", "valor": tmix},
            ]
        except Exception as exc:
            messagebox.showerror("Markov", str(exc))
