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
        root = crear_ventana()
    except Exception as exc:
        print(f"No se pudo iniciar la interfaz: {exc}", file=sys.stderr)
        return 1

    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
