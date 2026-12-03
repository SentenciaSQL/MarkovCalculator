"""Servicio campaña de upgrade — Eje 3a."""

from __future__ import annotations

from typing import Any, Dict, Optional

import numpy as np

from markov_streaming.algebra import matmul
from markov_streaming.markov import distribucion
from markov_streaming.variables import esperanza, juego_justo


def ventaja_horizonte(
    P: np.ndarray,
    ingresos: np.ndarray,
    fila_campana: np.ndarray,
    costo: float,
    T: int,
    estado_inicial: int = 1,
) -> float:
    """One-shot: 1ª transición con P_c, luego P (igual que el Colab)."""
    n = P.shape[0]
    P_c = P.copy()
    P_c[estado_inicial] = np.asarray(fila_campana, float)

    def acum_base(M):
        return sum(
            esperanza(ingresos, distribucion(np.eye(n)[estado_inicial], M, t))
            for t in range(1, T + 1)
        )

    tot, d = 0.0, np.eye(n)[estado_inicial]
    d = matmul(np.atleast_2d(d), P_c).ravel()
    tot += esperanza(ingresos, d)
    for _ in range(T - 1):
        d = matmul(np.atleast_2d(d), P).ravel()
        tot += esperanza(ingresos, d)
    return tot - acum_base(P) - costo


def analizar(
    P: np.ndarray,
    ingresos: np.ndarray,
    fila: np.ndarray,
    costo: float,
    hmax: int,
) -> Dict[str, Any]:
    fila = np.asarray(fila, float)
    if abs(fila.sum() - 1) > 1e-6 or np.any(fila < 0):
        raise ValueError("fila de campaña no es vector de probabilidad")
    if not 1 <= hmax <= 24:
        raise ValueError("horizonte 1–24")

    hs = np.arange(1, hmax + 1)
    gs = np.array([ventaja_horizonte(P, ingresos, fila, costo, int(h)) for h in hs])
    g1 = ventaja_horizonte(P, ingresos, fila, costo, 1)
    g12 = ventaja_horizonte(P, ingresos, fila, costo, min(12, hmax))
    ventaja_jf = juego_justo(ingresos, fila, costo + esperanza(ingresos, P[1]))
    be: Optional[int] = next((int(h) for h, g in zip(hs, gs) if g >= 0), None)
    be_txt = f"mes {be}" if be else "no alcanzado"
    paso = "\n".join(
        [
            "Eje 3a · Esperanza y juego justo",
            f"E[R|fila base]={esperanza(ingresos, P[1]):.2f}  E[R|campaña]={esperanza(ingresos, fila):.2f}",
            f"Ventaja 1 mes (juego justo) = {ventaja_jf:.2f} USD",
            "Campaña one-shot: 1ª transición con fila modificada, luego P.",
            f"G(1)={g1:.2f} · G(12)={g12:.2f} · equilibrio={be_txt}",
        ]
    )
    return {
        "hs": hs,
        "gs": gs,
        "g1": g1,
        "g12": g12,
        "fila": fila,
        "costo": costo,
        "etiqueta": f"G(1)={g1:.2f} USD  |  G(12)={g12:.2f} USD  |  Break-even: {be_txt}",
        "paso": paso,
        "csv": [[int(h), float(g)] for h, g in zip(hs, gs)],
    }
