"""
main.py — Arranque de la aplicación de escritorio Markov Streaming.

Uso:
    python -m app.main
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox, ttk


def _configurar_estilo(root: tk.Tk) -> None:
    style = ttk.Style(root)
    # Preferir un tema moderno disponible en el sistema
    for candidato in ("clam", "vista", "xpnative", "aqua", "default"):
        if candidato in style.theme_names():
            style.theme_use(candidato)
            break
    style.configure("TNotebook.Tab", padding=(12, 6), font=("Segoe UI", 10))
    style.configure("TButton", padding=5)
    style.configure("TLabel", font=("Segoe UI", 10))
    style.configure("Titulo.TLabel", font=("Segoe UI", 14, "bold"))


def crear_ventana() -> tk.Tk:
    # Importaciones diferidas para que `python -m app.main` resuelva el paquete
    from app.estado import ESTADO
    from app.pestanas import (
        PestanaCampana,
        PestanaConfiguracion,
        PestanaLGNTLC,
        PestanaMarkov,
        PestanaMonteCarlo,
        PestanaVariableContinua,
        PestanaVariablesDiscretas,
    )

    root = tk.Tk()
    root.title("Laboratorio Markov Streaming — Variables Aleatorias y Procesos de Markov")
    root.geometry("1180x780")
    root.minsize(960, 640)
    _configurar_estilo(root)

    cabecera = ttk.Frame(root, padding=8)
    cabecera.pack(fill=tk.X)
    ttk.Label(
        cabecera,
        text="Calculadora / Laboratorio · Streaming Markov",
        style="Titulo.TLabel",
    ).pack(side=tk.LEFT)
    ttk.Label(
        cabecera,
        text="Maestría en Ciencia de Datos e IA · UASD",
    ).pack(side=tk.RIGHT)

    nb = ttk.Notebook(root)
    nb.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

    pestanas = [
        ("1. Configuración", PestanaConfiguracion),
        ("2. Calculadora Markov", PestanaMarkov),
        ("3. Variables discretas", PestanaVariablesDiscretas),
        ("4. Variable continua", PestanaVariableContinua),
        ("5. Monte Carlo", PestanaMonteCarlo),
        ("6. LGN y TLC", PestanaLGNTLC),
        ("7. Campaña upgrade", PestanaCampana),
    ]
    for titulo, cls in pestanas:
        frame = cls(nb, ESTADO)
        nb.add(frame, text=titulo)

    def _on_close() -> None:
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", _on_close)

    # Captura global de excepciones de callbacks Tk para no cerrar la app
    def _report(exc, val, tb):  # noqa: ANN001
        try:
            messagebox.showerror("Error", f"{exc.__name__}: {val}")
        except Exception:
            pass

    root.report_callback_exception = _report  # type: ignore[assignment]
    return root


def main() -> int:
    try:
        # Backend no interactivo por si se importa matplotlib antes del GUI
        import matplotlib

        matplotlib.use("TkAgg")
    except Exception:
        pass

    try:
        root = crear_ventana()
    except Exception as exc:
        print(f"No se pudo iniciar la interfaz: {exc}", file=sys.stderr)
        return 1

    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
