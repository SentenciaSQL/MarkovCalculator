"""Vista Calculadora Markov — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

import numpy as np

from app.vista.debounce import Debouncer
from app.vista.figuras import fig_evolucion, fig_grafo_transicion, fig_iniciales
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaMarkov(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._paneles: list[PanelGrafica] = []
        self._ultimo: Optional[dict] = None
        self._anim_id: Optional[str] = None
        self._anim_paso = 0
        self._anim_estado = 0
        self._anim_trayectoria: list[int] = []
        self._debouncer: Optional[Debouncer] = None
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular
        self._debouncer = Debouncer(self, calcular, delay_ms=300)

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="t (meses):").pack(side=tk.LEFT)
        self.var_t = tk.StringVar(value="12")
        self.var_t.trace_add("write", lambda *_: self._debouncer and self._debouncer.trigger())
        ttk.Entry(top, textvariable=self.var_t, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Calcular", command=lambda: self._on_calcular and self._on_calcular()).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top, text="Animar paseo", command=self._animar).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Detener", command=self._detener_anim).pack(side=tk.LEFT, padx=4)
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
        self.p1 = PanelGrafica(self.nb)
        self.p2 = PanelGrafica(self.nb)
        self.p3 = PanelGrafica(self.nb)
        self._paneles = [self.p1, self.p2, self.p3]
        self.nb.add(self.p1, text="Evolución π(t)")
        self.nb.add(self.p2, text="Indep. del inicio")
        self.nb.add(self.p3, text="Grafo P")
        self.marco, self.paso = panel_paso_a_paso(self)
        self.marco.pack(fill=tk.BOTH, padx=8, pady=6)

    def leer_t(self) -> int:
        return int(self.var_t.get())

    def mostrar(self, res: dict) -> None:
        self._detener_anim()
        self._ultimo = res
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.END, res["texto"])
        escribir_paso(self.paso, res["paso"])
        self.p1.mostrar(
            fig_evolucion(
                res["traj"],
                res["pi"],
                res["estados"],
                t_marca=res.get("t"),
                pi_t=res.get("pi_t"),
            )
        )
        self.p2.mostrar(
            fig_iniciales(
                res["iniciales"],
                res["pi"],
                res["estados"],
                t_marca=res.get("t"),
            )
        )
        self._dibujar_grafo()
        self._csv = res["csv"]

    def _dibujar_grafo(self, resaltado: Optional[int] = None) -> None:
        if not self._ultimo:
            return
        res = self._ultimo
        self.p3.mostrar(
            fig_grafo_transicion(
                res["P"],
                res["estados"],
                pi_t=res.get("pi_t"),
                t=res.get("t"),
                resaltado=resaltado,
            )
        )

    def _animar(self) -> None:
        from tkinter import messagebox

        if not self._ultimo:
            messagebox.showwarning("Animar", "Calcule primero.")
            return
        self._detener_anim()
        self.nb.select(self.p3)
        P = np.asarray(self._ultimo["P"], float)
        n = P.shape[0]
        # Arranca en el estado más probable de π(0) implícito: el de mayor π(t=0) en traj[0]
        traj = self._ultimo.get("traj")
        if traj is not None and len(traj):
            self._anim_estado = int(np.argmax(traj[0]))
        else:
            self._anim_estado = int(np.argmax(np.diag(P)))
        rng = np.random.default_rng()
        self._anim_trayectoria = [self._anim_estado]
        for _ in range(40):
            self._anim_estado = int(rng.choice(n, p=P[self._anim_estado]))
            self._anim_trayectoria.append(self._anim_estado)
        self._anim_paso = 0
        self._tick_anim()

    def _tick_anim(self) -> None:
        if self._anim_paso >= len(self._anim_trayectoria):
            self._anim_id = None
            escribir_paso(
                self.paso,
                (self._ultimo["paso"] if self._ultimo else "")
                + f"\nAnimación terminada. Último estado: "
                + self._ultimo["estados"][self._anim_trayectoria[-1]],
            )
            return
        estado = self._anim_trayectoria[self._anim_paso]
        self._dibujar_grafo(resaltado=estado)
        nombre = self._ultimo["estados"][estado]
        escribir_paso(
            self.paso,
            f"Paseo aleatorio sobre el grafo P\n"
            f"Paso {self._anim_paso} · estado actual: {nombre} (idx={estado})\n"
            f"Trayectoria: "
            + " → ".join(self._ultimo["estados"][s] for s in self._anim_trayectoria[: self._anim_paso + 1]),
        )
        self._anim_paso += 1
        self._anim_id = self.after(450, self._tick_anim)

    def _detener_anim(self) -> None:
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except Exception:
                pass
            self._anim_id = None

    def _png(self) -> None:
        idx = self.nb.index(self.nb.select())
        nombres = ["markov_evolucion.png", "markov_iniciales.png", "markov_grafo_P.png"]
        self._paneles[idx].exportar_png(nombres[idx])

    def _csv_btn(self) -> None:
        from tkinter import messagebox

        if not self._csv:
            messagebox.showwarning("CSV", "Calcule primero.")
            return
        exportar_csv(self._csv, nombre_sugerido="markov.csv")
