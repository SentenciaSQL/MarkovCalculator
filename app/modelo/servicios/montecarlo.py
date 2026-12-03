"""Servicio Monte Carlo — Eje 13."""

from __future__ import annotations

from typing import Any, Dict, Sequence

import numpy as np

from markov_streaming.asintotica import error_monte_carlo
from markov_streaming.markov import distribucion, simular_cohorte


def simular(
    P: np.ndarray,
    pi0: np.ndarray,
    N: int,
    T: int,
    semilla: int,
    estados: Sequence[str],
) -> Dict[str, Any]:
    if T < 1 or N < 50:
        raise ValueError("T≥1 y N≥50.")
    rng = np.random.default_rng(semilla)
    X = simular_cohorte(P, pi0, N, T, rng)
    freq = np.bincount(X[:, -1], minlength=P.shape[0]) / N
    pi_t = distribucion(pi0, P, T)
    err = float(np.abs(freq - pi_t).sum())
    tam = sorted(set([100, 400, 1600, 6400, N]))
    mc = error_monte_carlo(P, tam, rng, pi0, T=T, corridas=8)
    paso = "\n".join(
        [
            "Eje 13: semilla fija (PCG64) ⇒ reproducibilidad.",
            "f̂_i = (# en i al mes T)/N ;  π(T)=π(0)P^T",
            f"‖f̂−π(T)‖₁ = {err:.4f}",
            "El error medio cae como ∝ 1/√N (recta de referencia).",
        ]
    )
    rows: list[list[object]] = [["N", N], ["T", T], ["error_L1", err]]
    for i, nom in enumerate(estados):
        rows += [[f"freq_{nom}", float(freq[i])], [f"piT_{nom}", float(pi_t[i])]]
    for row in mc:
        rows.append([f"err_N_{int(row[0])}", float(row[1])])
    return {
        "freq": freq,
        "pi_t": pi_t,
        "err": err,
        "N": N,
        "T": T,
        "mc": mc,
        "estados": list(estados),
        "etiqueta": f"N={N}, T={T} · error L1={err:.4f}",
        "paso": paso,
        "csv": rows,
    }
