"""Servicio LGN / TLC — Ejes 11–12."""

from __future__ import annotations

from typing import Any, Dict

import numpy as np

from markov_streaming.asintotica import lgn_cadena, tlc_promedios
from markov_streaming.markov import estacionaria_sistema
from markov_streaming.variables import esperanza, varianza


def analizar(P: np.ndarray, ingresos: np.ndarray, T: int, n: int, semilla: int) -> Dict[str, Any]:
    if T < 50 or n < 2:
        raise ValueError("T≥50 y n≥2.")
    rng = np.random.default_rng(semilla)
    R = np.asarray(ingresos, float)
    pi = estacionaria_sistema(P)
    mu = esperanza(R, pi)
    sd = varianza(R, pi) ** 0.5
    _, prom = lgn_cadena(P, R, T, rng, x0=1)
    medias = tlc_promedios(R, pi, n, 10000, rng)
    paso = "\n".join(
        [
            "Eje 12 (LGN / ergódico): (1/t)∑ R_k → E_π[R]",
            f"  E[R]={mu:.2f} · promedio final={prom[-1]:.3f}",
            "Eje 11 (TLC): R̄_n ≈ N(μ, σ²/n)",
            f"  σ={sd:.2f}, n={n}, σ/√n={sd / (n ** 0.5):.4f}",
            f"  media de medias={medias.mean():.3f}",
        ]
    )
    return {
        "prom": prom,
        "mu": mu,
        "sd": sd,
        "n": n,
        "medias": medias,
        "paso": paso,
        "csv": [
            ["E_R", mu],
            ["sigma", sd],
            ["promedio_final", float(prom[-1])],
            ["n", n],
            ["media_de_medias", float(medias.mean())],
        ],
    }
