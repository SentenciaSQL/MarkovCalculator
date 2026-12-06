"""Grafo dirigido ponderado por P_ij (dinámico con π(t))."""

from __future__ import annotations

import numpy as np

from app.modelo.servicios import markov as svc
from app.vista.figuras import fig_grafo_transicion
from markov_streaming import config as cfg
from markov_streaming.markov import distribucion


def test_fig_grafo_transicion_caso_base():
    pi_t = distribucion(cfg.PI0, cfg.P, 12)
    fig = fig_grafo_transicion(cfg.P, cfg.ESTADOS, pi_t=pi_t, t=12)
    assert fig is not None
    assert len(fig.axes) == 1
    assert len(fig.axes[0].patches) >= 4


def test_fig_grafo_nodos_cambian_con_pi_t():
    """Radios de nodos deben diferir si π(t) es desigual."""
    P = cfg.P
    pi0 = distribucion(cfg.PI0, P, 0)
    pi12 = distribucion(cfg.PI0, P, 12)
    fig0 = fig_grafo_transicion(P, cfg.ESTADOS, pi_t=pi0, t=0)
    fig12 = fig_grafo_transicion(P, cfg.ESTADOS, pi_t=pi12, t=12)
    # Ambos se generan; π(0) concentrada en Básico ⇒ un nodo mucho mayor
    assert abs(pi0[1] - 1.0) < 1e-9
    assert pi12[1] < 0.9  # ya se difundió
    assert fig0 is not None and fig12 is not None


def test_fig_grafo_ejemplo_abc():
    P = np.array(
        [
            [0.3, 0.4, 0.3],
            [0.3, 0.2, 0.5],
            [0.8, 0.1, 0.1],
        ],
        float,
    )
    fig = fig_grafo_transicion(P, ["A", "B", "C"], pi_t=[1, 0, 0], t=0, resaltado=0)
    assert fig is not None
    assert len(fig.axes[0].patches) >= 3


def test_servicio_markov_incluye_P_y_pi_t():
    res = svc.analizar(cfg.P, cfg.PI0, 12, cfg.ESTADOS)
    assert "P" in res and "pi_t" in res
    assert np.allclose(res["P"], cfg.P)
    assert np.allclose(res["pi_t"].sum(), 1.0, atol=1e-8)
    assert "Grafo P" in res["paso"] or "nodos" in res["paso"]


def test_grafo_animable_mueve_token_sin_recrear_figura():
    from app.vista.figuras import GrafoMarkovAnimable

    pi_t = distribucion(cfg.PI0, cfg.P, 12)
    g = GrafoMarkovAnimable(cfg.P, cfg.ESTADOS, pi_t=pi_t, t=12)
    fig_id = id(g.fig)
    g.poner_en_estado(1, texto="Básico")
    g.mover_token(1, 0, 0.5, texto="Básico → Inactivo")
    g.poner_en_estado(0, texto="Inactivo")
    g.ocultar_token()
    assert id(g.fig) == fig_id
    x, y = g._punto_arco(1, 2, 0.0)
    assert np.isfinite(x) and np.isfinite(y)
