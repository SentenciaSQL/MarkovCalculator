"""Marcadores dinámicos y debounce de gráficas."""

from __future__ import annotations

import numpy as np

from app.modelo.servicios import markov as svc
from app.vista.debounce import Debouncer
from app.vista.figuras import fig_campana, fig_error_loglog, fig_evolucion, fig_iniciales
from markov_streaming import config as cfg


def test_fig_evolucion_marca_t_y_pi_t():
    res = svc.analizar(cfg.P, cfg.PI0, 8, cfg.ESTADOS)
    fig = fig_evolucion(
        res["traj"], res["pi"], res["estados"], t_marca=8, pi_t=res["pi_t"]
    )
    assert fig is not None
    # título indica dinámica
    assert "dinámica" in fig.axes[0].get_title().lower() or "π" in fig.axes[0].get_title()


def test_fig_iniciales_respeta_horizonte_y_marca():
    res = svc.analizar(cfg.P, cfg.PI0, 12, cfg.ESTADOS)
    # horizonte = max(12, 40) = 40
    assert len(next(iter(res["iniciales"].values()))) == 41  # 0..40 inclusive
    fig = fig_iniciales(res["iniciales"], res["pi"], res["estados"], t_marca=12)
    assert "t=12" in fig._suptitle.get_text()


def test_fig_error_y_campana_marcas():
    mc = np.array([[100, 0.2], [400, 0.1], [1600, 0.05]], float)
    fig_e = fig_error_loglog(mc, n_actual=400)
    assert fig_e is not None
    hs = np.arange(1, 13)
    gs = np.linspace(-1, 2, 12)
    fig_c = fig_campana(hs, gs, h_marca=12)
    assert fig_c is not None


def test_debouncer_cancela_y_dispara(monkeypatch):
    llamadas = []

    class FakeWidget:
        def __init__(self):
            self._id = 0
            self.scheduled = []

        def after(self, delay, cb):
            self._id += 1
            self.scheduled.append((self._id, delay, cb))
            return self._id

        def after_cancel(self, aid):
            self.scheduled = [s for s in self.scheduled if s[0] != aid]

    w = FakeWidget()
    d = Debouncer(w, lambda: llamadas.append(1), delay_ms=10)
    d.trigger()
    d.trigger()
    assert len(w.scheduled) == 1
    # ejecuta el callback pendiente
    _aid, _delay, cb = w.scheduled[0]
    cb()
    assert llamadas == [1]
