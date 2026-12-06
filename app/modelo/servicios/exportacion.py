"""
Exportación de datos de simulación a Excel (openpyxl).

Complementa el informe ejecutivo PDF con tablas crudas: KPIs, frecuencias,
error vs N, muestra de R, trayectoria eriódica y campaña.
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.modelo.servicios.simulaciones import ResultadoSimulaciones, ejecutar_simulaciones


PathLike = Union[str, Path]

_HEADER = Font(name="Calibri", bold=True, size=13, color="1F4E79")
_SUB = Font(name="Calibri", bold=True, size=10)
_BODY = Font(name="Calibri", size=10)
_FILL = PatternFill("solid", fgColor="D6EAF8")
_FILL_ALT = PatternFill("solid", fgColor="F7F9FB")
_THIN = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)


def _autosize(ws) -> None:
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        width = max((len(str(c.value)) if c.value is not None else 0) for c in col)
        ws.column_dimensions[letter].width = min(max(width + 2, 12), 40)


def _write_table(ws, rows) -> None:
    for i, row in enumerate(rows):
        for j, val in enumerate(row, 1):
            cell = ws.cell(i + 1, j, val)
            cell.border = _THIN
            cell.font = _SUB if i == 0 else _BODY
            if i == 0:
                cell.fill = _FILL
                cell.alignment = Alignment(horizontal="center")
            elif i % 2 == 0:
                cell.fill = _FILL_ALT


def exportar_datos_simulacion(
    ruta: PathLike,
    resultado: ResultadoSimulaciones | None = None,
    **kwargs,
) -> Path:
    """
    Escribe un ``.xlsx`` con las tablas de simulación.

    Si no se pasa ``resultado``, se ejecuta ``ejecutar_simulaciones(**kwargs)``.
    """
    ruta = Path(ruta)
    if resultado is None:
        resultado = ejecutar_simulaciones(**kwargs)

    wb = Workbook()
    portada = wb.active
    portada.title = "Resumen"
    portada["A1"] = "Exportación de datos · Simulaciones Markov Streaming"
    portada["A1"].font = _HEADER
    portada["A3"] = "Semilla"
    portada["B3"] = resultado.semilla
    portada["A4"] = "N"
    portada["B4"] = resultado.N
    portada["A5"] = "T"
    portada["B5"] = resultado.T
    portada["A6"] = "Estados"
    portada["B6"] = ", ".join(resultado.estados)
    portada["A8"] = "Resumen ejecutivo"
    portada["A8"].font = _SUB
    for i, linea in enumerate(resultado.resumen_ejecutivo(), start=9):
        portada.cell(i, 1, linea).font = _BODY
    _autosize(portada)

    nombres = {
        "kpis": "KPIs",
        "frecuencias": "Frecuencias",
        "error_vs_N": "Error_vs_N",
        "pmf_fda": "PMF_FDA",
        "campana": "Campana",
        "muestra_R": "Muestra_R",
        "trayectoria_eriodica": "Trayectoria",
    }
    for clave, titulo in nombres.items():
        ws = wb.create_sheet(titulo)
        _write_table(ws, resultado.tablas[clave])
        _autosize(ws)

    wb.save(ruta)
    return ruta
