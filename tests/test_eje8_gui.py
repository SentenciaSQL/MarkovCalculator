"""Eje 8 visible vía servicio de la app (permanencia geométrica)."""

from __future__ import annotations

import pytest

from app.modelo.servicios.variables import eje8_geometrica
from markov_streaming import config as cfg


def test_eje8_geometrica_premium():
    res = eje8_geometrica(cfg.P, cfg.ESTADOS, estado=3, T=30000)
    assert res["nombre_estado"] == "Premium"
    assert res["g"]["E_teo"] == pytest.approx(1 / (1 - cfg.P[3, 3]), rel=1e-9)
    # La media empírica debe acercarse a la teórica
    assert res["g"]["E_emp"] == pytest.approx(res["g"]["E_teo"], rel=0.15)
    assert "Eje 8" in res["texto"]
    assert len(res["g"]["k"]) == 10
