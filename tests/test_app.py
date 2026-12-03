"""
tests/test_app.py — Verifica que el caso base reproduce las cifras del enunciado.
"""

from __future__ import annotations

import numpy as np
import pytest

from markov_streaming import (
    COSTOS_CAMPANA,
    FILA_CAMPANA,
    INGRESOS,
    MEDIAS_HORAS,
    N_HORAS,
    P_BASE,
    PI0_BASE,
    SEMILLA,
    autovalores_P,
    correlacion_consecutiva,
    desviacion_R,
    distribucion_estacionaria,
    esperanza_R,
    estacionaria_autovector,
    estadistico_ks_mezcla,
    ganancia_campana,
    mezclar_horas_exponenciales,
    tiempo_mezcla,
)


@pytest.fixture
def pi():
    return distribucion_estacionaria(P_BASE)


def test_estacionaria_valores(pi):
    assert pi == pytest.approx([0.174, 0.215, 0.317, 0.293], abs=5e-3)


def test_estacionaria_coincide_autovector(pi):
    pi_eig = estacionaria_autovector(P_BASE)
    assert pi == pytest.approx(pi_eig, abs=1e-9)


def test_esperanza_y_sigma(pi):
    assert esperanza_R(pi, INGRESOS) == pytest.approx(9.47, abs=5e-3)
    assert desviacion_R(pi, INGRESOS) == pytest.approx(5.61, abs=5e-3)


def test_autovalor_y_mezcla(pi):
    _, lam2 = autovalores_P(P_BASE)
    assert lam2 == pytest.approx(0.752, abs=5e-3)
    assert tiempo_mezcla(P_BASE, epsilon=0.01, pi=pi) == 16


def test_correlacion(pi):
    rho = correlacion_consecutiva(P_BASE, INGRESOS, pi)
    assert rho == pytest.approx(0.749, abs=5e-3)


def test_ks_mezcla_exponencial(pi):
    muestra = mezclar_horas_exponenciales(MEDIAS_HORAS, pi, N_HORAS, SEMILLA)
    ks = estadistico_ks_mezcla(muestra, MEDIAS_HORAS, pi)
    assert ks == pytest.approx(0.0087, abs=5e-4)


def test_campana_upgrade():
    g1 = ganancia_campana(P_BASE, INGRESOS, FILA_CAMPANA, COSTOS_CAMPANA, 1)
    g12 = ganancia_campana(P_BASE, INGRESOS, FILA_CAMPANA, COSTOS_CAMPANA, 12)
    assert g1 == pytest.approx(-0.63, abs=5e-3)
    assert g12 == pytest.approx(1.80, abs=5e-2)


def test_pi0_y_matriz_caso_base():
    assert PI0_BASE == pytest.approx([0, 1, 0, 0])
    assert P_BASE.shape == (4, 4)
    assert np.allclose(P_BASE.sum(axis=1), 1.0)


def test_estado_app_importable():
    from app.estado import ESTADO

    assert ESTADO.semilla == 2026
    assert list(ESTADO.estados) == ["Inactivo", "Básico", "Estándar", "Premium"]
