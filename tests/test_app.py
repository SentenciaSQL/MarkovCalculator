"""Verifica las cifras del caso base (semilla 2026) usando el paquete del Colab."""

from __future__ import annotations

import numpy as np
import pytest

from markov_streaming import config as cfg
from markov_streaming.analisis import ejecutar
from markov_streaming.markov import estacionaria_sistema, tiempo_mezcla
from markov_streaming.variables import esperanza, varianza


@pytest.fixture(scope="module")
def res():
    return ejecutar(semilla=2026, rapido=False)


def test_estacionaria(res):
    assert res["pi"] == pytest.approx([0.174, 0.215, 0.317, 0.293], abs=5e-3)


def test_esperanza_sigma(res):
    assert res["ER"] == pytest.approx(9.47, abs=5e-3)
    assert res["sdR"] == pytest.approx(5.61, abs=5e-3)


def test_mezcla_y_espectro(res):
    assert res["lambda2"] == pytest.approx(0.752, abs=5e-3)
    assert res["t_mezcla"] == 16
    assert tiempo_mezcla(cfg.P, estacionaria_sistema(cfg.P), 0.01) == 16


def test_correlacion(res):
    assert res["corr_Rt_Rt1"] == pytest.approx(0.749, abs=5e-3)


def test_ks(res):
    assert res["H_ks"] == pytest.approx(0.0087, abs=5e-4)


def test_campana(res):
    assert res["campana"]["ventaja_1m"] == pytest.approx(-0.63, abs=5e-3)
    assert res["campana"]["ventaja_12m"] == pytest.approx(1.80, abs=5e-2)


def test_config_caso_base():
    assert list(cfg.ESTADOS) == ["Inactivo", "Básico", "Estándar", "Premium"]
    assert cfg.INGRESO.tolist() == [0.0, 6.0, 11.0, 16.0]
    assert cfg.MEDIA_HORAS.tolist() == [0.0, 1.2, 1.8, 2.6]
    assert np.allclose(cfg.PI0, [0, 1, 0, 0])
    assert cfg.SEMILLA == 2026


def test_app_estado_importable():
    from app.estado import ESTADO

    assert ESTADO.semilla == 2026
    assert ESTADO.ingresos.tolist() == [0.0, 6.0, 11.0, 16.0]


def test_momentos_directos():
    pi = estacionaria_sistema(cfg.P)
    assert esperanza(cfg.INGRESO, pi) == pytest.approx(9.47, abs=5e-3)
    assert varianza(cfg.INGRESO, pi) ** 0.5 == pytest.approx(5.61, abs=5e-3)
