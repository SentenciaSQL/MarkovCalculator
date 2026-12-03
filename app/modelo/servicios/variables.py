"""Servicio de variables aleatorias discretas — Ejes 1–7."""

from __future__ import annotations

from typing import Any, Dict, Sequence

import numpy as np

from markov_streaming.markov import estacionaria_sistema
from markov_streaming.variables import (
    covarianza,
    conjunta_transicion,
    esperanza,
    ejemplo_cov_cero_dependientes,
    fda_discreta,
    pmf_de_funcion,
    son_independientes,
    varianza,
)


def analizar(P: np.ndarray, ingresos: np.ndarray, a: float, b: float, estados: Sequence[str]) -> Dict[str, Any]:
    R = np.asarray(ingresos, float)
    pi = estacionaria_sistema(P)
    mu = esperanza(R, pi)
    var = varianza(R, pi)
    sigma = var ** 0.5
    vals, F = fda_discreta(R, pi)
    ys, yp = pmf_de_funcion(R, pi, lambda r: a * r + b)
    ey = esperanza(ys, yp)
    J = conjunta_transicion(pi, P)
    cov = covarianza(J, R, R)
    rho = cov / var
    indep, maxdiff = son_independientes(J)
    Jd, d, z = ejemplo_cov_cero_dependientes()
    cov0 = covarianza(Jd, d, z)
    indep0, _ = son_independientes(Jd)

    texto = "\n".join(
        [
            "PMF de R (= π): " + ", ".join(f"P(R={r:.0f})={p:.4f}" for r, p in zip(R, pi)),
            f"E[R]={mu:.4f}  Var={var:.4f}  σ={sigma:.4f}",
            f"Y=aR+b → soporte={ys}, E[Y]={ey:.4f}",
            f"Cov(R_t,R_t+1)={cov:.4f}  ρ={rho:.3f}",
            f"Independientes={indep} (max_diff={maxdiff:.3e})",
            f"Ejemplo Cov=0 pero dependientes: Cov(D,Z)={cov0:.4f}, indep={indep0}",
            "",
            "Conjunta:",
            np.array2string(J, precision=4),
        ]
    )
    paso = "\n".join(
        [
            "Eje 3: E[R] = " + " + ".join(f"{r:.0f}·{p:.3f}" for r, p in zip(R, pi)) + f" = {mu:.2f}",
            f"Eje 4: Var(R)=E[(R−μ)²]={var:.4f}, σ={sigma:.2f}",
            f"Eje 7: Y=aR+b → E[Y]={ey:.2f}",
            f"Ejes 5–6: Cov={cov:.2f}, ρ={rho:.3f}; independientes={indep}",
            f"Contraejemplo: Cov(D,Z)={cov0:.4f}=0 pero indep={indep0}",
        ]
    )
    return {
        "R": R,
        "pi": pi,
        "vals": vals,
        "F": F,
        "J": J,
        "estados": list(estados),
        "texto": texto,
        "paso": paso,
        "csv": [
            ["E_R", mu],
            ["Var_R", var],
            ["sigma", sigma],
            ["rho", rho],
            ["cov", cov],
            ["E_Y", ey],
        ],
    }
