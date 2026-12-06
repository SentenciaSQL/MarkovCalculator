"""
main.py — Punto de entrada (MVC).

Uso:
    python -m app.main
"""

from __future__ import annotations

import sys


def crear_ventana():
    """Compatibilidad: delega en el ensamblador MVC."""
    from app.controlador.principal import arrancar_aplicacion

    return arrancar_aplicacion()


def main() -> int:
    try:
        import matplotlib

        matplotlib.use("TkAgg")
    except Exception:
        pass

    try:
        import tkinter  # noqa: F401
    except ModuleNotFoundError:
        print(
            "No se pudo iniciar la interfaz: falta tkinter.\n"
            "Linux: sudo apt-get install python3-tk\n"
            "macOS: use el Python de python.org o reinstale con Tcl/Tk.\n"
            "Windows: marque 'tcl/tk' al instalar Python.",
            file=sys.stderr,
        )
        return 1

    try:
        root = crear_ventana()
    except ModuleNotFoundError as exc:
        print(
            f"No se pudo iniciar la interfaz: falta el módulo {exc.name!r}.\n"
            "Instale dependencias con: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:
        print(f"No se pudo iniciar la interfaz: {exc}", file=sys.stderr)
        return 1

    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
