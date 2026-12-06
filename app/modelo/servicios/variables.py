"""Servicio de variables aleatorias discretas — Ejes 1–8."""

from __future__ import annotations

from typing import Any, Dict, Sequence

import numpy as np

from markov_streaming.ejes import permanencia_geometrica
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


def eje8_geometrica(
    P: np.ndarray,
    estados: Sequence[str],
    estado: int = 3,
    T: int = 80000,
) -> Dict[str, Any]:
    """
    Eje 8: V.A. discreta con soporte infinito (meses seguidos en un plan).

    T ~ Geométrica(p = 1 − P_ii): puede valer 1, 2, 3, … sin tope.
    """
    g = permanencia_geometrica(P, estado=estado, T=T)
    nombre = estados[estado] if estado < len(estados) else f"estado {estado}"
    texto = "\n".join(
        [
            f"Eje 8 · Meses seguidos en «{nombre}» (soporte infinito)",
            f"P(quedarse) = P_{nombre[0]},{nombre[0]} = {1 - g['p']:.3f}",
            f"p = Prob(salir) = {g['p']:.3f}",
            f"E[T] teórico = 1/p = {g['E_teo']:.3f} meses",
            f"E[T] simulado = {g['E_emp']:.3f} meses",
            f"Var teórica = {g['Var_teo']:.3f} · Var empírica = {g['Var_emp']:.3f}",
            "Interpretación: una V.A. discreta no tiene por qué ser finita;",
            "aquí T ∈ {1, 2, 3, …} (geométrica).",
        ]
    )
    paso = "\n".join(
        [
            "Eje 8: variable discreta en general (soporte infinito)",
            f"Meses seguidos en {nombre}: T = 1, 2, 3, …",
            f"T ~ Geométrica(p={g['p']:.3f})",
            f"(se lee: ‘te geométrica con pe igual a {g['p']:.3f}’)",
            f"E[T] = 1/p = {g['E_teo']:.2f}  (promedio teórico de meses)",
            f"Simulación ≈ {g['E_emp']:.2f}  → coincide con la teoría",
        ]
    )
    return {
        "nombre_estado": nombre,
        "estado": estado,
        "g": g,
        "texto": texto,
        "paso": paso,
        "csv": [
            ["plan", nombre],
            ["p_salida", g["p"]],
            ["E_teo", g["E_teo"]],
            ["E_emp", g["E_emp"]],
            ["Var_teo", g["Var_teo"]],
            ["Var_emp", g["Var_emp"]],
        ],
    }
