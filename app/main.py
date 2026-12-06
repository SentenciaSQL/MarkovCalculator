"""
main.py — Punto de entrada (MVC).

Uso:
    python -m app.main

Empaquetado (PyInstaller --onefile): un solo MarkovStreaming.exe en dist/,
sin carpeta _internal junto al ejecutable.
"""

from __future__ import annotations

import sys


def _preparar_entorno_empaquetado() -> None:
    """sys.path con _MEIPASS cuando corre el .exe one-file de PyInstaller."""
    if not getattr(sys, "frozen", False):
        return
    base = getattr(sys, "_MEIPASS", None)
    if base and base not in sys.path:
        sys.path.insert(0, base)


def crear_ventana():
    """Compatibilidad: delega en el ensamblador MVC."""
    from app.controlador.principal import arrancar_aplicacion

    return arrancar_aplicacion()


def main() -> int:
    _preparar_entorno_empaquetado()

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
            "Windows: reinstale Python desde python.org y marque "
            "'tcl/tk and IDLE' + 'Add python.exe to PATH'.\n"
            "Linux: sudo apt-get install python3-tk\n"
            "macOS: use el Python de python.org o reinstale con Tcl/Tk.",
            file=sys.stderr,
        )
        return 1

    try:
        root = crear_ventana()
    except ModuleNotFoundError as exc:
        print(
            f"No se pudo iniciar la interfaz: falta el módulo {exc.name!r}.\n"
            "Windows:  py -3 -m pip install -r requirements.txt\n"
            "Otros:    pip install -r requirements.txt\n"
            "O ejecute scripts\\run_windows.bat / scripts/run_unix.sh",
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
