"""
markov.py — Evolución, estacionariedad, espectro y mezcla.
Ejes 13–17 (cadenas de Markov, regularidad, autovalores, mezcla).
"""

from __future__ import annotations

from typing import Optional, Tuple

import numpy as np

from .algebra import potencia_matriz


def evolucionar(pi0: np.ndarray, P: np.ndarray, t: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Devuelve (P^t, π(t) = π(0) P^t). Eje 14.
    """
    Pt = potencia_matriz(P, t)
    pi_t = np.asarray(pi0, dtype=float).ravel() @ Pt
    return Pt, pi_t


def distancia_tv(a: np.ndarray, b: np.ndarray) -> float:
    """Distancia de variación total ‖a−b‖_TV = (1/2)∑|a_i−b_i| (eje 17)."""
    return 0.5 * float(np.sum(np.abs(np.asarray(a) - np.asarray(b))))


def es_regular(P: np.ndarray, max_k: int = 50) -> Tuple[bool, Optional[int], np.ndarray]:
    """
    Busca el menor k ≥ 1 tal que P^k > 0 entrada a entrada (eje 16).

    Returns
    -------
    regular, k_min, P^k (o la última potencia intentada)
    """
    P = np.asarray(P, dtype=float)
    Pk = P.copy()
    for k in range(1, max_k + 1):
        if np.all(Pk > 0):
            return True, k, Pk
        Pk = Pk @ P
    return False, None, Pk


def distribucion_estacionaria(P: np.ndarray) -> np.ndarray:
    """
    Resuelve π(P−I)=0 con ∑π_i=1 mediante sistema lineal (eje 15).
    """
    P = np.asarray(P, dtype=float)
    n = P.shape[0]
    A = (P - np.eye(n)).T
    A[-1, :] = 1.0
    b = np.zeros(n)
    b[-1] = 1.0
    pi = np.linalg.solve(A, b)
    pi = np.real(pi)
    pi = np.maximum(pi, 0.0)
    return pi / pi.sum()


def estacionaria_autovector(P: np.ndarray) -> np.ndarray:
    """
    Obtiene π como autovector izquierdo de P asociado a λ=1 (eje 15 y 17).
    """
    P = np.asarray(P, dtype=float)
    w, V = np.linalg.eig(P.T)
    idx = int(np.argmin(np.abs(w - 1.0)))
    pi = np.real(V[:, idx])
    if np.sum(pi) < 0:
        pi = -pi
    pi = np.maximum(pi, 0.0)
    return pi / pi.sum()


def autovalores_P(P: np.ndarray) -> Tuple[np.ndarray, float]:
    """
    Autovalores de P y módulo del segundo autovalor |λ₂| (eje 17).
    """
    w = np.linalg.eigvals(np.asarray(P, dtype=float))
    # Ordenar por módulo descendente
    orden = np.argsort(-np.abs(w))
    w_ord = w[orden]
    mods = np.abs(w_ord)
    lam2 = float(mods[1]) if len(mods) > 1 else 0.0
    return w_ord, lam2


def tiempo_mezcla(
    P: np.ndarray,
    epsilon: float = 0.01,
    pi: Optional[np.ndarray] = None,
    max_t: int = 500,
) -> int:
    """
    Menor t tal que max_i ‖e_i P^t − π‖_TV < ε (mezcla en el peor caso, eje 17).
    """
    P = np.asarray(P, dtype=float)
    n = P.shape[0]
    if pi is None:
        pi = distribucion_estacionaria(P)
    # Potencias sucesivas de cada fila
    Pk = np.eye(n)
    for t in range(1, max_t + 1):
        Pk = Pk @ P
        if all(distancia_tv(Pk[i], pi) < epsilon for i in range(n)):
            return t
    return max_t


def trayectoria_distribuciones(
    pi0: np.ndarray, P: np.ndarray, T: int
) -> np.ndarray:
    """
    Matriz (T+1)×n con π(0),…,π(T). Eje 14.
    """
    pi = np.asarray(pi0, dtype=float).ravel().copy()
    P = np.asarray(P, dtype=float)
    out = np.zeros((T + 1, len(pi)))
    out[0] = pi
    for t in range(1, T + 1):
        pi = pi @ P
        out[t] = pi
    return out


def tiempos_retorno_medios(pi: Optional[np.ndarray] = None, P: Optional[np.ndarray] = None) -> np.ndarray:
    """
    Tiempo medio de retorno m_i = 1/π_i (eje 16, ergodicidad).
    """
    if pi is None:
        if P is None:
            raise ValueError("Se requiere π o P.")
        pi = distribucion_estacionaria(P)
    pi = np.asarray(pi, dtype=float).ravel()
    return 1.0 / np.maximum(pi, 1e-15)
