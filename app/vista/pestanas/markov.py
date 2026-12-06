"""Vista Calculadora Markov — solo presentación."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

import numpy as np

from app.vista.figuras import GrafoMarkovAnimable, fig_evolucion, fig_grafo_transicion, fig_iniciales
from app.vista.widgets import PanelGrafica, escribir_paso, exportar_csv, panel_paso_a_paso


class VistaMarkov(ttk.Frame):
    # Animación suave: frames de interpolación por salto + pausa en el nodo
    _FRAMES_SALTO = 14
    _MS_FRAME = 28
    _MS_PAUSA_NODO = 220
    _PASOS_PASEO = 24

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._on_calcular: Optional[Callable] = None
        self._csv = []
        self._paneles: list[PanelGrafica] = []
        self._ultimo: Optional[dict] = None
        self._anim_id: Optional[str] = None
        self._anim_grafo: Optional[GrafoMarkovAnimable] = None
        self._anim_trayectoria: list[int] = []
        self._anim_hop = 0
        self._anim_frame = 0
        self._construir()

    def set_callbacks(self, *, calcular) -> None:
        self._on_calcular = calcular

    def _construir(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(top, text="t (meses):").pack(side=tk.LEFT)
        self.var_t = tk.StringVar(value="12")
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
        self._detener_anim(restaurar=False)
        self._ultimo = res
        self._anim_grafo = None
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
        self.p3.mostrar(
            fig_grafo_transicion(
                res["P"],
                res["estados"],
                pi_t=res.get("pi_t"),
                t=res.get("t"),
            )
        )
        self._csv = res["csv"]

    def _animar(self) -> None:
        from tkinter import messagebox

        if not self._ultimo:
            messagebox.showwarning("Animar", "Calcule primero.")
            return
        self._detener_anim(restaurar=False)
        self.nb.select(self.p3)
        P = np.asarray(self._ultimo["P"], float)
        n = P.shape[0]
        traj = self._ultimo.get("traj")
        if traj is not None and len(traj):
            inicio = int(np.argmax(traj[0]))
        else:
            inicio = int(np.argmax(np.diag(P)))
        rng = np.random.default_rng(int(self._ultimo.get("t", 0)) + 2026)
        camino = [inicio]
        estado = inicio
        for _ in range(self._PASOS_PASEO):
            estado = int(rng.choice(n, p=P[estado]))
            camino.append(estado)
        self._anim_trayectoria = camino
        self._anim_hop = 0
        self._anim_frame = 0

        self._anim_grafo = GrafoMarkovAnimable(
            P,
            self._ultimo["estados"],
            pi_t=self._ultimo.get("pi_t"),
            t=self._ultimo.get("t"),
        )
        self.p3.mostrar(self._anim_grafo.fig)
        nombre0 = self._ultimo["estados"][inicio]
        self._anim_grafo.poner_en_estado(inicio, texto=f"Inicio · {nombre0}")
        escribir_paso(
            self.paso,
            "Paseo aleatorio suave sobre el grafo P\n"
            f"Inicio: {nombre0}\n"
            "El token se desplaza por las aristas (sin redibujar el grafo).",
        )
        self.p3.redibujar()
        self._anim_id = self.after(self._MS_PAUSA_NODO, self._tick_anim)

    def _tick_anim(self) -> None:
        if self._anim_grafo is None or not self._anim_trayectoria:
            self._anim_id = None
            return
        if self._anim_hop >= len(self._anim_trayectoria) - 1:
            ultimo = self._anim_trayectoria[-1]
            nombre = self._ultimo["estados"][ultimo]
            self._anim_grafo.poner_en_estado(ultimo, texto=f"Fin · {nombre}")
            self.p3.redibujar()
            escribir_paso(
                self.paso,
                (self._ultimo["paso"] if self._ultimo else "")
                + f"\nAnimación terminada. Último estado: {nombre}\n"
                + "Trayectoria: "
                + " → ".join(self._ultimo["estados"][s] for s in self._anim_trayectoria),
            )
            self._anim_id = None
            return

        i = self._anim_trayectoria[self._anim_hop]
        j = self._anim_trayectoria[self._anim_hop + 1]
        n_frames = self._FRAMES_SALTO
        u = (self._anim_frame + 1) / n_frames
        # ease in-out (suave al salir/entrar al nodo)
        u_ease = u * u * (3 - 2 * u)
        ni = self._ultimo["estados"][i]
        nj = self._ultimo["estados"][j]
        self._anim_grafo.mover_token(
            i,
            j,
            u_ease,
            texto=f"Paso {self._anim_hop + 1}: {ni} → {nj}",
        )
        self.p3.redibujar()
        self._anim_frame += 1

        if self._anim_frame >= n_frames:
            self._anim_hop += 1
            self._anim_frame = 0
            self._anim_grafo.poner_en_estado(j, texto=f"En {nj}")
            self.p3.redibujar()
            escribir_paso(
                self.paso,
                f"Paseo aleatorio suave\n"
                f"Paso {self._anim_hop} · estado: {nj}\n"
                + " → ".join(self._ultimo["estados"][s] for s in self._anim_trayectoria[: self._anim_hop + 1]),
            )
            self._anim_id = self.after(self._MS_PAUSA_NODO, self._tick_anim)
        else:
            self._anim_id = self.after(self._MS_FRAME, self._tick_anim)

    def _detener_anim(self, restaurar: bool = True) -> None:
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except Exception:
                pass
            self._anim_id = None
        if restaurar and self._ultimo is not None and self._anim_grafo is not None:
            self._anim_grafo.ocultar_token()
            self.p3.redibujar()
            # vuelve al grafo estático limpio
            self.p3.mostrar(
                fig_grafo_transicion(
                    self._ultimo["P"],
                    self._ultimo["estados"],
                    pi_t=self._ultimo.get("pi_t"),
                    t=self._ultimo.get("t"),
                )
            )
            self._anim_grafo = None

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
