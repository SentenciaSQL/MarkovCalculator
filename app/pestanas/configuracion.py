"""Pestaña Configuración — P editable, ingresos, π(0), semilla y N (Ejes 14–17)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from app.estado import EstadoApp
from app.graficas import escribir_paso, panel_paso_a_paso
from app.validacion import normalizar_filas, validar_matriz_transicion, validar_vector_probabilidad
from markov_streaming.ejes import TRAZABILIDAD


class PestanaConfiguracion(ttk.Frame):
    def __init__(self, master, estado: EstadoApp, **kwargs):
        super().__init__(master, **kwargs)
        self.estado = estado
        self._entries_P: list[list[ttk.Entry]] = []
        self._entries_ing: list[ttk.Entry] = []
        self._entries_pi0: list[ttk.Entry] = []
        self._construir()
        self.cargar_desde_estado()
        estado.suscribir(lambda _e: self.cargar_desde_estado())

    def _construir(self) -> None:
        izq = ttk.Frame(self)
        izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        ttk.Label(izq, text="Matriz de transición P", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W)
        grid = ttk.Frame(izq)
        grid.pack(anchor=tk.W, pady=4)
        ttk.Label(grid, text="").grid(row=0, column=0)
        for j, nombre in enumerate(self.estado.estados):
            ttk.Label(grid, text=nombre, width=10).grid(row=0, column=j + 1)
        for i, nombre in enumerate(self.estado.estados):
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
        for i, nombre in enumerate(self.estado.estados):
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
        ttk.Button(botones, text="Validar", command=self.validar).pack(side=tk.LEFT, padx=4)
        ttk.Button(botones, text="Normalizar filas", command=self.normalizar).pack(side=tk.LEFT, padx=4)
        ttk.Button(botones, text="Restaurar caso base", command=self.restaurar).pack(side=tk.LEFT, padx=4)
        ttk.Button(botones, text="Aplicar y recalcular", command=self.aplicar).pack(side=tk.LEFT, padx=4)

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
            + ejes,
        )

    def _leer_matriz(self) -> np.ndarray:
        P = np.zeros((4, 4))
        for i in range(4):
            for j in range(4):
                P[i, j] = float(self._entries_P[i][j].get().replace(",", "."))
        return P

    def _leer_vector(self, entries) -> np.ndarray:
        return np.array([float(e.get().replace(",", ".")) for e in entries], dtype=float)

    def _pintar_filas(self, malas: list[int]) -> None:
        for i in range(4):
            color = "#a40000" if i in malas else "black"
            for j in range(4):
                self._entries_P[i][j].configure(foreground=color)

    def cargar_desde_estado(self) -> None:
        for i in range(4):
            for j in range(4):
                self._entries_P[i][j].delete(0, tk.END)
                self._entries_P[i][j].insert(0, f"{self.estado.P[i, j]:.4f}")
            self._entries_ing[i].delete(0, tk.END)
            self._entries_ing[i].insert(0, f"{self.estado.ingresos[i]:.2f}")
            self._entries_pi0[i].delete(0, tk.END)
            self._entries_pi0[i].insert(0, f"{self.estado.pi0[i]:.4f}")
        self.var_semilla.set(str(self.estado.semilla))
        self.var_N.set(str(self.estado.N))

    def validar(self) -> bool:
        try:
            P = self._leer_matriz()
            pi0 = self._leer_vector(self._entries_pi0)
        except ValueError:
            messagebox.showerror("Validar", "Hay valores no numéricos.")
            return False
        ok_p, msgs, malas = validar_matriz_transicion(P)
        self._pintar_filas(malas)
        ok_pi, msg_pi = validar_vector_probabilidad(pi0)
        lineas = (msgs if not ok_p else ["P válida."]) + [msg_pi]
        for i, fila in enumerate(P):
            lineas.append(
                f"Fila {self.estado.estados[i]}: "
                + " + ".join(f"{x:.4f}" for x in fila)
                + f" = {fila.sum():.4f}"
            )
        escribir_paso(self.txt_paso, "\n".join(lineas))
        if not ok_p or not ok_pi:
            messagebox.showerror("Validar", "\n".join(msgs + ([] if ok_pi else [msg_pi])))
            return False
        messagebox.showinfo("Validar", "P y π(0) son válidos.")
        return True

    def normalizar(self) -> None:
        try:
            Pn = normalizar_filas(self._leer_matriz())
        except ValueError:
            messagebox.showerror("Normalizar", "Valores no numéricos en P.")
            return
        for i in range(4):
            for j in range(4):
                self._entries_P[i][j].delete(0, tk.END)
                self._entries_P[i][j].insert(0, f"{Pn[i, j]:.6f}")
        self._pintar_filas([])

    def restaurar(self) -> None:
        self.estado.restaurar_caso_base()
        self.cargar_desde_estado()
        self._pintar_filas([])
        messagebox.showinfo("Caso base", "Parámetros del cuaderno restaurados.")

    def aplicar(self) -> None:
        try:
            P = self._leer_matriz()
            pi0 = self._leer_vector(self._entries_pi0)
            ingresos = self._leer_vector(self._entries_ing)
            semilla = int(self.var_semilla.get())
            N = int(self.var_N.get())
        except ValueError:
            messagebox.showerror("Aplicar", "Revise campos numéricos (N y semilla enteros).")
            return
        ok_p, msgs, malas = validar_matriz_transicion(P)
        self._pintar_filas(malas)
        ok_pi, msg_pi = validar_vector_probabilidad(pi0)
        if not ok_p or not ok_pi:
            messagebox.showerror("Aplicar", "\n".join(msgs + ([] if ok_pi else [msg_pi])))
            return
        if N < 1:
            messagebox.showerror("Aplicar", "N ≥ 1.")
            return
        self.estado.P = P
        self.estado.pi0 = pi0
        self.estado.ingresos = ingresos
        self.estado.semilla = semilla
        self.estado.N = N
        self.estado.notificar()
        messagebox.showinfo("Aplicar", "Parámetros aplicados a todas las pestañas.")
