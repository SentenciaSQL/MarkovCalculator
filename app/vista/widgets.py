"""
graficas.py — Embebido de figuras matplotlib en Tkinter y utilidades de exportación.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence, Union

import tkinter as tk
from tkinter import filedialog, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure


class PanelGrafica(tk.Frame):
    """
    Contenedor con FigureCanvasTkAgg + NavigationToolbar2Tk y botón de exportar PNG.
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._canvas: Optional[FigureCanvasTkAgg] = None
        self._toolbar: Optional[NavigationToolbar2Tk] = None
        self._fig: Optional[Figure] = None
        self._holder = tk.Frame(self)
        self._holder.pack(fill=tk.BOTH, expand=True)

    def mostrar(self, fig: Figure) -> None:
        """Sustituye la figura actual por ``fig``."""
        self.limpiar()
        self._fig = fig
        self._canvas = FigureCanvasTkAgg(fig, master=self._holder)
        self._canvas.draw()
        self._toolbar = NavigationToolbar2Tk(self._canvas, self._holder, pack_toolbar=False)
        self._toolbar.update()
        self._toolbar.pack(side=tk.TOP, fill=tk.X)
        self._canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def redibujar(self) -> None:
        """Repinta la figura actual sin destruir el canvas (para animaciones)."""
        if self._canvas is not None:
            self._canvas.draw_idle()

    @property
    def figura(self) -> Optional[Figure]:
        return self._fig

    def limpiar(self) -> None:
        if self._toolbar is not None:
            self._toolbar.destroy()
            self._toolbar = None
        if self._canvas is not None:
            self._canvas.get_tk_widget().destroy()
            self._canvas = None
        if self._fig is not None:
            try:
                import matplotlib.pyplot as plt

                plt.close(self._fig)
            except Exception:
                pass
            self._fig = None

    def exportar_png(self, nombre_sugerido: str = "grafica.png") -> None:
        if self._fig is None:
            messagebox.showwarning("Exportar", "No hay gráfica para exportar.")
            return
        ruta = filedialog.asksaveasfilename(
            title="Exportar gráfica (PNG)",
            defaultextension=".png",
            initialfile=nombre_sugerido,
            filetypes=[("PNG", "*.png"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        try:
            self._fig.savefig(ruta, dpi=150, bbox_inches="tight")
            messagebox.showinfo("Exportar", f"Gráfica guardada en:\n{ruta}")
        except Exception as exc:
            messagebox.showerror("Exportar", f"No se pudo guardar la gráfica:\n{exc}")


def exportar_csv(
    filas: Sequence[Mapping[str, object]] | Sequence[Sequence[object]],
    encabezados: Optional[Sequence[str]] = None,
    nombre_sugerido: str = "resultados.csv",
) -> None:
    """Diálogo para guardar resultados en CSV."""
    ruta = filedialog.asksaveasfilename(
        title="Exportar resultados (CSV)",
        defaultextension=".csv",
        initialfile=nombre_sugerido,
        filetypes=[("CSV", "*.csv"), ("Todos", "*.*")],
    )
    if not ruta:
        return
    try:
        with open(ruta, "w", newline="", encoding="utf-8") as fh:
            if filas and isinstance(filas[0], Mapping):
                campos = list(encabezados) if encabezados else list(filas[0].keys())
                writer = csv.DictWriter(fh, fieldnames=campos)
                writer.writeheader()
                for fila in filas:
                    writer.writerow({k: fila.get(k, "") for k in campos})
            else:
                writer = csv.writer(fh)
                if encabezados:
                    writer.writerow(list(encabezados))
                for fila in filas:
                    writer.writerow(list(fila))
        messagebox.showinfo("Exportar", f"Resultados guardados en:\n{ruta}")
    except Exception as exc:
        messagebox.showerror("Exportar", f"No se pudo guardar el CSV:\n{exc}")


def panel_paso_a_paso(parent) -> tuple[tk.Frame, tk.Text]:
    """Crea un panel «Paso a paso» con Text scrolleable."""
    marco = tk.LabelFrame(parent, text="Paso a paso", padx=6, pady=6)
    texto = tk.Text(marco, height=8, wrap=tk.WORD, font=("Consolas", 10))
    scroll = tk.Scrollbar(marco, command=texto.yview)
    texto.configure(yscrollcommand=scroll.set)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)
    texto.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    return marco, texto


def escribir_paso(texto: tk.Text, contenido: str) -> None:
    texto.configure(state=tk.NORMAL)
    texto.delete("1.0", tk.END)
    texto.insert(tk.END, contenido)
    texto.configure(state=tk.DISABLED)
