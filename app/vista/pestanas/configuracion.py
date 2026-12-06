"""Vista Configuración — solo widgets (MVC · Vista)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional, Sequence

import numpy as np

from app.vista.widgets import escribir_paso, panel_paso_a_paso
from markov_streaming.ejes import TRAZABILIDAD


class VistaConfiguracion(ttk.Frame):
    def __init__(self, master, nombres_estados: Sequence[str], **kwargs):
        super().__init__(master, **kwargs)
        self._nombres = list(nombres_estados)
        self._entries_P: list[list[ttk.Entry]] = []
        self._entries_ing: list[ttk.Entry] = []
        self._entries_pi0: list[ttk.Entry] = []
        self._on_validar: Optional[Callable] = None
        self._on_normalizar: Optional[Callable] = None
        self._on_restaurar: Optional[Callable] = None
        self._on_aplicar: Optional[Callable] = None
        self._on_megastat: Optional[Callable] = None
        self._on_informe: Optional[Callable] = None
        self._on_datos: Optional[Callable] = None
        self._construir()

    def set_callbacks(
        self,
        *,
        validar,
        normalizar,
        restaurar,
        aplicar,
        megastat=None,
        informe=None,
        datos=None,
    ) -> None:
        self._on_validar = validar
        self._on_normalizar = normalizar
        self._on_restaurar = restaurar
        self._on_aplicar = aplicar
        self._on_megastat = megastat
        self._on_informe = informe
        self._on_datos = datos

    def _construir(self) -> None:
        izq = ttk.Frame(self)
        izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        ttk.Label(izq, text="Matriz de transición P", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W)
        grid = ttk.Frame(izq)
        grid.pack(anchor=tk.W, pady=4)
        ttk.Label(grid, text="").grid(row=0, column=0)
        for j, nombre in enumerate(self._nombres):
            ttk.Label(grid, text=nombre, width=10).grid(row=0, column=j + 1)
        for i, nombre in enumerate(self._nombres):
            ttk.Label(grid, text=nombre, width=10).grid(row=i + 1, column=0, sticky=tk.W)
            fila = []
            for j in range(4):
                e = ttk.Entry(grid, width=10, justify=tk.CENTER)
                e.grid(row=i + 1, column=j + 1, padx=2, pady=2)
                fila.append(e)
            self._entries_P.append(fila)

        params = ttk.LabelFrame(izq, text="Ingresos (USD/mes) y π(0)", padding=8)
        params.pack(fill=tk.X, pady=8)
        ttk.Label(params, text="Estado").grid(row=0, column=0)
        ttk.Label(params, text="Ingreso").grid(row=0, column=1)
        ttk.Label(params, text="π(0)").grid(row=0, column=2)
        for i, nombre in enumerate(self._nombres):
            ttk.Label(params, text=nombre).grid(row=i + 1, column=0, sticky=tk.W)
            ei = ttk.Entry(params, width=10, justify=tk.CENTER)
            ei.grid(row=i + 1, column=1, padx=4, pady=2)
            self._entries_ing.append(ei)
            ep = ttk.Entry(params, width=10, justify=tk.CENTER)
            ep.grid(row=i + 1, column=2, padx=4, pady=2)
            self._entries_pi0.append(ep)

        extras = ttk.Frame(izq)
        extras.pack(fill=tk.X, pady=4)
        ttk.Label(extras, text="Semilla:").pack(side=tk.LEFT)
        self.var_semilla = tk.StringVar()
        ttk.Entry(extras, textvariable=self.var_semilla, width=10).pack(side=tk.LEFT, padx=4)
        ttk.Label(extras, text="N (MC):").pack(side=tk.LEFT, padx=(12, 0))
        self.var_N = tk.StringVar()
        ttk.Entry(extras, textvariable=self.var_N, width=10).pack(side=tk.LEFT, padx=4)

        botones = ttk.Frame(izq)
        botones.pack(fill=tk.X, pady=10)
        ttk.Button(botones, text="Validar", command=lambda: self._on_validar and self._on_validar()).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(
            botones, text="Normalizar filas", command=lambda: self._on_normalizar and self._on_normalizar()
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            botones, text="Restaurar caso base", command=lambda: self._on_restaurar and self._on_restaurar()
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            botones, text="Aplicar y recalcular", command=lambda: self._on_aplicar and self._on_aplicar()
        ).pack(side=tk.LEFT, padx=4)

        export = ttk.Frame(izq)
        export.pack(fill=tk.X, pady=4)
        ttk.Label(export, text="Exportar:", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            export,
            text="MegaStat (Excel)",
            command=lambda: self._on_megastat and self._on_megastat(),
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            export,
            text="Datos simulación (Excel)",
            command=lambda: self._on_datos and self._on_datos(),
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            export,
            text="Informe ejecutivo (PDF)",
            command=lambda: self._on_informe and self._on_informe(),
        ).pack(side=tk.LEFT, padx=4)

        der = ttk.Frame(self)
        der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.marco_paso, self.txt_paso = panel_paso_a_paso(der)
        self.marco_paso.pack(fill=tk.BOTH, expand=True)
        ejes = "\n".join(f"Eje {e[0]}: {e[1]}" for e in TRAZABILIDAD[:4])
        escribir_paso(
            self.txt_paso,
            "Ejes 14–17 · Vectores, matrices y matrices estocásticas\n\n"
            "P_ij ≥ 0 y cada fila suma 1.  π(0)_i ≥ 0 y ∑ π_i = 1.\n"
            "«Aplicar y recalcular» propaga los cambios a todas las pestañas.\n\n"
            "Exportar:\n"
            "· MegaStat (Excel) — reporte estadístico clásico\n"
            "· Datos simulación (Excel) — tablas MC, KPIs, trayectoria\n"
            "· Informe ejecutivo (PDF) — documento estilizado con gráficas\n\n"
            + ejes,
        )

    def leer_matriz(self) -> np.ndarray:
        P = np.zeros((4, 4))
        for i in range(4):
            for j in range(4):
                P[i, j] = float(self._entries_P[i][j].get().replace(",", "."))
        return P

    def leer_ingresos(self) -> np.ndarray:
        return np.array([float(e.get().replace(",", ".")) for e in self._entries_ing], float)

    def leer_pi0(self) -> np.ndarray:
        return np.array([float(e.get().replace(",", ".")) for e in self._entries_pi0], float)

    def leer_semilla_n(self) -> tuple[int, int]:
        return int(self.var_semilla.get()), int(self.var_N.get())

    def pintar_filas(self, malas: list[int]) -> None:
        for i in range(4):
            color = "#a40000" if i in malas else "black"
            for j in range(4):
                self._entries_P[i][j].configure(foreground=color)

    def mostrar_paso(self, texto: str) -> None:
        escribir_paso(self.txt_paso, texto)

    def escribir_matriz(self, P: np.ndarray) -> None:
        for i in range(4):
            for j in range(4):
                self._entries_P[i][j].delete(0, tk.END)
                self._entries_P[i][j].insert(0, f"{P[i, j]:.6f}")

    def cargar(self, P, ingresos, pi0, semilla, N) -> None:
        for i in range(4):
            for j in range(4):
                self._entries_P[i][j].delete(0, tk.END)
                self._entries_P[i][j].insert(0, f"{P[i, j]:.4f}")
            self._entries_ing[i].delete(0, tk.END)
            self._entries_ing[i].insert(0, f"{ingresos[i]:.2f}")
            self._entries_pi0[i].delete(0, tk.END)
            self._entries_pi0[i].insert(0, f"{pi0[i]:.4f}")
        self.var_semilla.set(str(semilla))
        self.var_N.set(str(N))
        self.pintar_filas([])
