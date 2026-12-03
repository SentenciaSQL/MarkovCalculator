"""
variables.py — Variable aleatoria discreta R (ingreso) y conjunción temporal.
Ejes 5–11 (PMF, esperanza, varianza, FDA, transformaciones, covarianza).
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import numpy as np

from .markov import distribucion_estacionaria


def pmf_ingreso(
    pi: np.ndarray, ingresos: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """
    PMF de R bajo la distribución π: P(R=r_i)=π_i (eje 5–6).
    Devuelve (valores, probabilidades) agregando si hay ingresos repetidos.
    """
    ingresos = np.asarray(ingresos, dtype=float).ravel()
    pi = np.asarray(pi, dtype=float).ravel()
    # Agrupar por valor de ingreso
    vals = {}
    for r, p in zip(ingresos, pi):
        vals[float(r)] = vals.get(float(r), 0.0) + float(p)
    orden = sorted(vals)
    return np.array(orden), np.array([vals[v] for v in orden])


def esperanza_R(pi: np.ndarray, ingresos: np.ndarray) -> float:
    """E[R] = ∑ r_i π_i (eje 7)."""
    return float(np.asarray(pi, dtype=float) @ np.asarray(ingresos, dtype=float))


def varianza_R(
    pi: np.ndarray, ingresos: np.ndarray, por_atajo: bool = False
) -> float:
    """
    Var(R) por definición E[(R−μ)²] o por atajo E[R²]−μ² (eje 8).
    """
    pi = np.asarray(pi, dtype=float).ravel()
    r = np.asarray(ingresos, dtype=float).ravel()
    mu = float(pi @ r)
    if por_atajo:
        return float(pi @ (r ** 2) - mu ** 2)
    return float(pi @ ((r - mu) ** 2))


def desviacion_R(pi: np.ndarray, ingresos: np.ndarray) -> float:
    """σ = √Var(R) (eje 8)."""
    return float(np.sqrt(max(varianza_R(pi, ingresos, por_atajo=True), 0.0)))


def fda_discreta(
    valores: np.ndarray, probs: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """
    FDA en escalera F(x)=P(R≤x) (eje 10).
    Devuelve los puntos de salto (valores) y F en esos puntos.
    """
    valores = np.asarray(valores, dtype=float)
    probs = np.asarray(probs, dtype=float)
    orden = np.argsort(valores)
    v = valores[orden]
    F = np.cumsum(probs[orden])
    return v, F


def transformar_lineal(
    a: float, b: float, mu: float, var: float
) -> Tuple[float, float]:
    """
    Si Y = aR + b: E[Y]=aμ+b, Var(Y)=a²Var(R) (eje 9).
    """
    return float(a * mu + b), float((a ** 2) * var)


def conjunta_consecutiva(
    P: np.ndarray, pi: Optional[np.ndarray] = None
) -> np.ndarray:
    """
    Distribución conjunta P(X_t=i, X_{t+1}=j) = π_i P_ij en régimen (eje 11).
    """
    P = np.asarray(P, dtype=float)
    if pi is None:
        pi = distribucion_estacionaria(P)
    pi = np.asarray(pi, dtype=float).ravel()
    return np.outer(pi, np.ones(P.shape[1])) * P


def covarianza_consecutiva(
    P: np.ndarray,
    ingresos: np.ndarray,
    pi: Optional[np.ndarray] = None,
) -> float:
    """
    Cov(R_t, R_{t+1}) = ∑_{i,j} r_i r_j π_i P_ij − μ² (eje 11).
    """
    P = np.asarray(P, dtype=float)
    r = np.asarray(ingresos, dtype=float).ravel()
    if pi is None:
        pi = distribucion_estacionaria(P)
    pi = np.asarray(pi, dtype=float).ravel()
    mu = float(pi @ r)
    joint = conjunta_consecutiva(P, pi)
    e_prod = float(np.sum(np.outer(r, r) * joint))
    return e_prod - mu ** 2


def correlacion_consecutiva(
    P: np.ndarray,
    ingresos: np.ndarray,
    pi: Optional[np.ndarray] = None,
) -> float:
    """ρ(R_t, R_{t+1}) = Cov / σ² (eje 11)."""
    if pi is None:
        pi = distribucion_estacionaria(P)
    cov = covarianza_consecutiva(P, ingresos, pi)
    var = varianza_R(pi, ingresos, por_atajo=True)
    if var <= 0:
        return 0.0
    return float(cov / var)


def prueba_independencia_conjunta(
    joint: np.ndarray, tol: float = 1e-9
) -> Dict[str, float | bool]:
    """
    Compara la conjunta empírica/teórica con el producto de marginales (eje 4 y 11).
    """
    joint = np.asarray(joint, dtype=float)
    row = joint.sum(axis=1)
    col = joint.sum(axis=0)
    indep = np.outer(row, col)
    diff = float(np.max(np.abs(joint - indep)))
    return {
        "max_diff": diff,
        "independientes": bool(diff <= tol),
        "producto_marginales": indep,
    }


def ejemplo_cov_cero_dependientes() -> Dict[str, object]:
    """
    Ejemplo clásico: X ∈ {-1,0,1} con P(-1)=P(1)=1/4, P(0)=1/2 y Y=X².
    Cov(X,Y)=0 pero Y=g(X) (eje 4 y 11: covarianza cero ≠ independencia).
    """
    xs = np.array([-1.0, 0.0, 1.0])
    ps = np.array([0.25, 0.5, 0.25])
    ys = xs ** 2
    ex = float(np.sum(xs * ps))
    ey = float(np.sum(ys * ps))
    exy = float(np.sum(xs * ys * ps))
    cov = exy - ex * ey
    # No son independientes: P(X=0,Y=1)=0 ≠ P(X=0)P(Y=1)
    p_x0 = 0.5
    p_y1 = float(np.sum(ps[ys == 1]))
    return {
        "mensaje": (
            "Sea X∈{-1,0,1} con P(-1)=P(1)=1/4, P(0)=1/2 y Y=X². "
            f"Entonces Cov(X,Y)={cov:.4f}=0, pero P(X=0,Y=1)=0 ≠ "
            f"P(X=0)P(Y=1)={p_x0 * p_y1:.4f}: hay dependencia funcional."
        ),
        "covarianza": cov,
        "E_X": ex,
        "E_Y": ey,
        "dependientes": True,
    }
