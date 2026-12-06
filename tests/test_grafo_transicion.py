"""Grafo dirigido ponderado por P_ij."""

from __future__ import annotations

import numpy as np

from app.modelo.servicios import markov as svc
from app.vista.figuras import fig_grafo_transicion
from markov_streaming import config as cfg


def test_fig_grafo_transicion_caso_base():
    fig = fig_grafo_transicion(cfg.P, cfg.ESTADOS)
    assert fig is not None
    assert len(fig.axes) == 1
    # Debe dibujar nodos + aristas (patches)
    assert len(fig.axes[0].patches) >= 4


def test_fig_grafo_ejemplo_abc():
    """Diagrama tipo A/B/C del enunciado (3 estados)."""
    P = np.array(
        [
            [0.3, 0.4, 0.3],
            [0.3, 0.2, 0.5],
            [0.8, 0.1, 0.1],
        ],
        float,
    )
    fig = fig_grafo_transicion(P, ["A", "B", "C"])
    assert fig is not None
    # 3 bucles + 6 aristas entre pares = varias patches
    assert len(fig.axes[0].patches) >= 3


def test_servicio_markov_incluye_P():
    res = svc.analizar(cfg.P, cfg.PI0, 12, cfg.ESTADOS)
    assert "P" in res
    assert np.allclose(res["P"], cfg.P)
    assert "Grafo" in res["paso"]
