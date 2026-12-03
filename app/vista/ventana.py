"""Ventana principal: chrome y notebook (sin lógica de negocio)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk


def configurar_estilo(root: tk.Tk) -> None:
    style = ttk.Style(root)
    for candidato in ("clam", "vista", "xpnative", "aqua", "default"):
        if candidato in style.theme_names():
            style.theme_use(candidato)
            break
    style.configure("TNotebook.Tab", padding=(12, 6), font=("Segoe UI", 10))
    style.configure("TButton", padding=5)
    style.configure("TLabel", font=("Segoe UI", 10))
    style.configure("Titulo.TLabel", font=("Segoe UI", 14, "bold"))


def crear_shell() -> tuple[tk.Tk, ttk.Notebook]:
    """Crea la ventana y el notebook vacío; el controlador añade pestañas."""
    root = tk.Tk()
    root.title("Laboratorio Markov Streaming — Variables Aleatorias y Procesos de Markov")
    root.geometry("1180x780")
    root.minsize(960, 640)
    configurar_estilo(root)

    cabecera = ttk.Frame(root, padding=8)
    cabecera.pack(fill=tk.X)
    ttk.Label(
        cabecera,
        text="Calculadora / Laboratorio · Streaming Markov",
        style="Titulo.TLabel",
    ).pack(side=tk.LEFT)
    ttk.Label(cabecera, text="Maestría en Ciencia de Datos e IA · UASD").pack(side=tk.RIGHT)

    nb = ttk.Notebook(root)
    nb.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

    def _on_close() -> None:
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", _on_close)

    def _report(exc, val, tb):  # noqa: ANN001
        try:
            messagebox.showerror("Error", f"{exc.__name__}: {val}")
        except Exception:
            pass

    root.report_callback_exception = _report  # type: ignore[assignment]
    return root, nb
