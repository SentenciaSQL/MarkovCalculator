"""Pruebas de simulaciones, exportación Excel e informe ejecutivo PDF."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from openpyxl import load_workbook

from app.modelo.servicios.exportacion import exportar_datos_simulacion
from app.modelo.servicios.informe import generar_informe_ejecutivo
from app.modelo.servicios.simulaciones import ejecutar_simulaciones
from markov_streaming import config as cfg


def _kwargs(N: int = 400, T: int = 12) -> dict:
    return dict(
        P=cfg.P,
        ingresos=cfg.INGRESO,
        pi0=cfg.PI0,
        estados=cfg.ESTADOS,
        semilla=cfg.SEMILLA,
        N=N,
        T=T,
        costo_campana=cfg.COSTO_CAMPANA,
        fila_campana=cfg.P_FILA_B_CAMPANA,
    )


def test_ejecutar_simulaciones_kpis():
    res = ejecutar_simulaciones(**_kwargs())
    assert res.N == 400
    assert res.T == 12
    assert abs(res.mu - 9.47) < 0.05
    assert abs(res.sigma - 5.61) < 0.05
    assert res.tmix == 16
    assert res.freq.shape == (4,)
    assert abs(res.freq.sum() - 1.0) < 1e-9
    assert res.error_l1 >= 0
    assert "kpis" in res.tablas
    assert len(res.resumen_ejecutivo()) >= 4


def test_exportar_datos_simulacion_xlsx(tmp_path: Path):
    salida = tmp_path / "datos.xlsx"
    res = ejecutar_simulaciones(**_kwargs())
    ruta = exportar_datos_simulacion(salida, resultado=res)
    assert ruta.exists()
    wb = load_workbook(ruta)
    esperadas = {
        "Resumen",
        "KPIs",
        "Frecuencias",
        "Error_vs_N",
        "PMF_FDA",
        "Campana",
        "Muestra_R",
        "Trayectoria",
    }
    assert esperadas.issubset(set(wb.sheetnames))
    kpis = [c.value for row in wb["KPIs"].iter_rows(max_col=2) for c in row]
    assert "E[R]" in kpis


def test_generar_informe_ejecutivo_pdf(tmp_path: Path):
    salida = tmp_path / "informe.pdf"
    res = ejecutar_simulaciones(**_kwargs(N=300, T=10))
    ruta = generar_informe_ejecutivo(salida, resultado=res)
    assert ruta.exists()
    raw = ruta.read_bytes()
    assert raw.startswith(b"%PDF")
    assert len(raw) > 8_000  # incluye texto + figuras
