"""Prueba de exportación MegaStat (Excel)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from openpyxl import load_workbook

from app.modelo.servicios.megastat import generar_megastat
from markov_streaming import config as cfg


def test_generar_megastat_xlsx(tmp_path: Path):
    salida = tmp_path / "MegaStat_test.xlsx"
    ruta = generar_megastat(
        salida,
        P=cfg.P,
        ingresos=cfg.INGRESO,
        pi0=cfg.PI0,
        estados=cfg.ESTADOS,
        semilla=cfg.SEMILLA,
        N=500,
        costo_campana=cfg.COSTO_CAMPANA,
        fila_campana=cfg.P_FILA_B_CAMPANA,
    )
    assert ruta.exists()
    wb = load_workbook(ruta)
    esperadas = {
        "Portada",
        "Descriptive Statistics",
        "Frequency Distribution",
        "Sample Data",
        "Correlation",
        "Markov Summary",
        "Campaign Analysis",
    }
    assert esperadas.issubset(set(wb.sheetnames))
    # E[R] ≈ 9.47 aparece en Descriptive Statistics
    ws = wb["Descriptive Statistics"]
    valores = [c.value for row in ws.iter_rows(max_col=2) for c in row]
    assert any(isinstance(v, (int, float)) and abs(float(v) - 9.47) < 0.05 for v in valores if v is not None)
