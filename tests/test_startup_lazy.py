"""El arranque de la GUI no debe exigir reportlab."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_principal_importable_sin_reportlab():
    """Subproceso aislado: bloquea reportlab y comprueba que carga el ensamblador."""
    code = r"""
import builtins, importlib, sys
real = builtins.__import__

def blocked(name, globals=None, locals=None, fromlist=(), level=0):
    if name == "reportlab" or (isinstance(name, str) and name.startswith("reportlab.")):
        raise ModuleNotFoundError(name)
    return real(name, globals, locals, fromlist, level)

builtins.__import__ = blocked
principal = importlib.import_module("app.controlador.principal")
assert hasattr(principal, "arrancar_aplicacion")
servicios = importlib.import_module("app.modelo.servicios")
assert "informe" in servicios.__all__
print("OK")
"""
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout
    assert "OK" in proc.stdout
