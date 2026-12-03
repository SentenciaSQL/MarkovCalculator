"""Pestaña Campaña de upgrade — Eje 3a (esperanza y juego justo)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.figuras import fig_campana
from app.graficas import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso
from markov_streaming.algebra import matmul
from markov_streaming.markov import distribucion
from markov_streaming.variables import esperanza, juego_justo


def ventaja_horizonte(P, ingresos, fila_campana, costo, T, estado_inicial=1):
    """
    Misma lógica que ``analisis.ejecutar``:
    one-shot en el primer mes con P_c, luego P; ingreso tras cada transición.
    """
    n = P.shape[0]
    P_c = P.copy()
    P_c[estado_inicial] = np.asarray(fila_campana, float)

    def acum_base(M):
        return sum(esperanza(ingresos, distribucion(np.eye(n)[estado_inicial], M, t)) for t in range(1, T + 1))

    tot, d = 0.0, np.eye(n)[estado_inicial]
    d = matmul(np.atleast_2d(d), P_c).ravel()
    tot += esperanza(ingresos, d)
    for _ in range(T - 1):
        d = matmul(np.atleast_2d(d), P).ravel()
        tot += esperanza(ingresos, d)
    return tot - acum_base(P) - costo


class PestanaCampana(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._csv: list[list[object]] = []
        self._construir()
        estado.suscribir(lambda _e: self.calcular())
        self.after(200, self.calcular)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="Costo:").pack(side=tk.LEFT)
        self.var_costo = tk.StringVar(value=f"{self.estado.costo_campana:.2f}")
        ttk.Entry(top, textvariable=self.var_costo, width=7).pack(side=tk.LEFT, padx=4)
        ttk.Label(top, text="Fila Básico →").pack(side=tk.LEFT, padx=(8, 0))
        self.vars_fila = []
        for x in self.estado.fila_campana:
            v = tk.StringVar(value=f"{x:.2f}")
            ttk.Entry(top, textvariable=v, width=6).pack(side=tk.LEFT, padx=2)
            self.vars_fila.append(v)
        ttk.Label(top, text="Horizonte:").pack(side=tk.LEFT, padx=(8, 0))
        self.var_h = tk.IntVar(value=24)
        self.lbl_h = ttk.Label(top, text="24")
        self.scale = ttk.Scale(top, from_=1, to=24, orient=tk.HORIZONTAL, command=self._on_scale, length=140)
        self.scale.set(24)
        self.scale.pack(side=tk.LEFT, padx=4)
        self.lbl_h.pack(side=tk.LEFT)
        ttk.Button(top, text="Calcular", command=self.calcular).pack(side=tk.LEFT, padx=8)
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

    def _csv_btn(self) -> None:
        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, encabezados=["horizonte", "ganancia"], nombre_sugerido="campana.csv")

    def calcular(self) -> None:
        try:
            costo = float(self.var_costo.get().replace(",", "."))
            fila = np.array([float(v.get().replace(",", ".")) for v in self.vars_fila], float)
            hmax = int(self.var_h.get())
            if abs(fila.sum() - 1) > 1e-6 or np.any(fila < 0):
                raise ValueError("fila de campaña no es vector de probabilidad")
            if not 1 <= hmax <= 24:
                raise ValueError("horizonte 1–24")
        except ValueError as exc:
            messagebox.showerror("Campaña", f"Datos inválidos: {exc}")
            return
        try:
            P, R = self.estado.P, self.estado.ingresos
            hs = np.arange(1, hmax + 1)
            gs = np.array([ventaja_horizonte(P, R, fila, costo, int(h)) for h in hs])
            g1 = ventaja_horizonte(P, R, fila, costo, 1)
            g12 = ventaja_horizonte(P, R, fila, costo, min(12, hmax))
            # juego justo a 1 mes (como el cuaderno)
            ventaja_jf = juego_justo(R, fila, costo + esperanza(R, P[1]))
            be = next((int(h) for h, g in zip(hs, gs) if g >= 0), None)

            self.estado.costo_campana = costo
            self.estado.fila_campana = fila
            self.panel.mostrar(fig_campana(hs, gs))
            be_txt = f"mes {be}" if be else "no alcanzado"
            self.lbl.configure(text=f"G(1)={g1:.2f} USD  |  G(12)={g12:.2f} USD  |  Break-even: {be_txt}")
            escribir_paso(
                self.paso,
                "\n".join(
                    [
                        "Eje 3a · Esperanza y juego justo",
                        f"E[R|fila base]={esperanza(R, P[1]):.2f}  E[R|campaña]={esperanza(R, fila):.2f}",
                        f"Ventaja 1 mes (juego justo) = {ventaja_jf:.2f} USD",
                        "Campaña one-shot: 1ª transición con fila modificada, luego P.",
                        f"G(1)={g1:.2f} · G(12)={g12:.2f} · equilibrio={be_txt}",
                    ]
                ),
            )
            self._csv = [[int(h), float(g)] for h, g in zip(hs, gs)]
        except Exception as exc:
            messagebox.showerror("Campaña", str(exc))
