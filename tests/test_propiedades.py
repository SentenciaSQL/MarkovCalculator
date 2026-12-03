"""Pruebas de propiedades estocásticas y numéricas (pytest)."""
import numpy as np
import pytest

from markov_streaming import config as cfg
from markov_streaming.algebra import matmul, matpow, es_estocastica, es_vector_probabilidad
from markov_streaming.markov import (distribucion, es_regular, estacionaria_sistema,
                                     estacionaria_espectral, simular_cohorte, estimar_P)
from markov_streaming.variables import (esperanza, varianza, conjunta_transicion, covarianza,
                                        son_independientes, ejemplo_cov_cero_dependientes, pmf_de_funcion)

rng = lambda: np.random.default_rng(cfg.SEMILLA)


def matriz_aleatoria(n, r):
    M = r.random((n, n)); return M / M.sum(axis=1, keepdims=True)


def test_matmul_coincide_con_numpy():
    r = rng()
    A, B = r.random((3, 5)), r.random((5, 2))
    assert np.allclose(matmul(A, B), A @ B)


def test_matmul_dimensiones_incompatibles():
    with pytest.raises(ValueError):
        matmul(np.ones((2, 3)), np.ones((2, 3)))


def test_producto_de_estocasticas_es_estocastica():
    r = rng()
    for _ in range(20):
        A, B = matriz_aleatoria(4, r), matriz_aleatoria(4, r)
        assert es_estocastica(matmul(A, B))


def test_pi_t_es_vector_probabilidad():
    for t in range(0, 40):
        assert es_vector_probabilidad(distribucion(cfg.PI0, cfg.P, t))


def test_matpow_semigrupo():
    assert np.allclose(matpow(cfg.P, 7), matmul(matpow(cfg.P, 3), matpow(cfg.P, 4)))


def test_estacionaria_invariante_y_metodos_coinciden():
    pi = estacionaria_sistema(cfg.P)
    assert es_vector_probabilidad(pi)
    assert np.allclose(pi @ cfg.P, pi, atol=1e-12)
    assert np.allclose(pi, estacionaria_espectral(cfg.P)[0], atol=1e-10)


def test_regularidad_y_convergencia_desde_cualquier_inicio():
    assert es_regular(cfg.P)[0]
    pi = estacionaria_sistema(cfg.P)
    for i in range(4):
        assert np.allclose(distribucion(np.eye(4)[i], cfg.P, 80), pi, atol=1e-8)


def test_regularidad_con_ceros_requiere_potencia_mayor():
    escalera = np.array([[0.8, 0.2, 0, 0], [0.1, 0.6, 0.3, 0], [0, 0.1, 0.7, 0.2], [0, 0, 0.2, 0.8]])
    assert es_regular(escalera) == (True, 3)


def test_cadena_periodica_no_es_regular():
    assert not es_regular(np.array([[0., 1.], [1., 0.]]))[0]


def test_propiedades_esperanza_varianza():
    x, p = cfg.INGRESO, estacionaria_sistema(cfg.P)
    a, b = 0.7, -1.0
    assert esperanza(a * x + b, p) == pytest.approx(a * esperanza(x, p) + b)
    assert varianza(a * x + b, p) == pytest.approx(a ** 2 * varianza(x, p))
    assert varianza(x, p) == pytest.approx(esperanza(x ** 2, p) - esperanza(x, p) ** 2)


def test_conjunta_marginales_y_dependencia():
    pi = estacionaria_sistema(cfg.P)
    J = conjunta_transicion(pi, cfg.P)
    assert J.sum() == pytest.approx(1)
    assert np.allclose(J.sum(axis=0), pi)          # estacionariedad: marginal de X_{t+1} = pi
    assert not son_independientes(J)[0]


def test_cov_cero_no_implica_independencia():
    J, d, z = ejemplo_cov_cero_dependientes()
    assert covarianza(J, d, z) == pytest.approx(0)
    assert not son_independientes(J)[0]


def test_independencia_implica_factorizacion_y_cov_cero():
    px, py = np.array([.2, .8]), np.array([.5, .3, .2])
    J = np.outer(px, py)
    assert son_independientes(J)[0]
    assert covarianza(J, np.array([0, 1]), np.array([1, 2, 5])) == pytest.approx(0)


def test_pmf_de_funcion_suma_uno():
    s, p = pmf_de_funcion([-1, 0, 1], [1 / 3] * 3, lambda v: v * v)
    assert p.sum() == pytest.approx(1) and list(s) == [0, 1]


def test_simulacion_reproducible_con_semilla():
    a = simular_cohorte(cfg.P, cfg.PI0, 50, 10, np.random.default_rng(7))
    b = simular_cohorte(cfg.P, cfg.PI0, 50, 10, np.random.default_rng(7))
    assert np.array_equal(a, b)


def test_lgn_frecuencias_convergen_a_pi():
    X = simular_cohorte(cfg.P, cfg.PI0, 20000, 40, rng())
    frec = np.bincount(X[:, -1], minlength=4) / 20000
    assert np.abs(frec - estacionaria_sistema(cfg.P)).max() < 0.015


def test_estimador_mle_recupera_P():
    X = simular_cohorte(cfg.P, cfg.PI0, 3000, 24, rng())
    assert np.abs(estimar_P(X, 4) - cfg.P).max() < 0.02
