"""
asintotica.py — Monte Carlo, ley de los grandes números y TLC.
Ejes 18–19 (simulación, LGN/ergódico, teorema del límite central).
"""

from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Tuple

import numpy as np

from .markov import distribucion_estacionaria, evolucionar
from .variables import desviacion_R, esperanza_R


def _rng(semilla: Optional[int]):
    return np.random.default_rng(semilla)


def simular_trayectorias(
    P: np.ndarray,
    pi0: np.ndarray,
    n_clientes: int,
    n_meses: int,
    semilla: Optional[int] = 2026,
) -> np.ndarray:
    """
    Simula N clientes durante T meses. Devuelve matriz (N×T) de estados (eje 18).
    El estado en la columna t es X_t tras t transiciones desde X_0 ~ π(0).
    """
    P = np.asarray(P, dtype=float)
    pi0 = np.asarray(pi0, dtype=float).ravel()
    n = P.shape[0]
    rng = _rng(semilla)
    # Estado inicial
    estados0 = rng.choice(n, size=n_clientes, p=pi0)
    out = np.zeros((n_clientes, n_meses), dtype=int)
    actual = estados0.copy()
    for t in range(n_meses):
        # Una transición por mes
        u = rng.random(n_clientes)
        nuevos = np.empty(n_clientes, dtype=int)
        for i in range(n):
            mask = actual == i
            if not np.any(mask):
                continue
            cdf = np.cumsum(P[i])
            nuevos[mask] = np.searchsorted(cdf, u[mask], side="right")
            nuevos[mask] = np.clip(nuevos[mask], 0, n - 1)
        actual = nuevos
        out[:, t] = actual
    return out


def frecuencias_finales(estados: np.ndarray, n_estados: int) -> np.ndarray:
    """Frecuencias empíricas en el último mes (eje 18)."""
    ultima = estados[:, -1]
    counts = np.bincount(ultima, minlength=n_estados).astype(float)
    return counts / max(len(ultima), 1)


def error_montecarlo_vs_N(
    P: np.ndarray,
    pi0: np.ndarray,
    ns: Sequence[int],
    n_meses: int,
    semilla: int = 2026,
    pi_ref: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Error ‖f̂_N − π(T)‖_1 frente a N (eje 18: convergencia 1/√N).
    """
    P = np.asarray(P, dtype=float)
    if pi_ref is None:
        _, pi_ref = evolucionar(pi0, P, n_meses)
    errores = []
    for n in ns:
        traj = simular_trayectorias(P, pi0, int(n), n_meses, semilla=semilla)
        freq = frecuencias_finales(traj, P.shape[0])
        errores.append(float(np.sum(np.abs(freq - pi_ref))))
    return np.asarray(ns, dtype=float), np.asarray(errores, dtype=float)


def promedio_acumulado(
    P: np.ndarray,
    ingresos: np.ndarray,
    T: int,
    estado_inicial: int = 1,
    semilla: int = 2026,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Promedio acumulado (1/t)∑_{k=1}^t R_k a lo largo de una trayectoria (eje 19, LGN/ergódico).
    """
    P = np.asarray(P, dtype=float)
    r = np.asarray(ingresos, dtype=float).ravel()
    rng = _rng(semilla)
    s = int(estado_inicial)
    recompensas = np.empty(T)
    for t in range(T):
        s = int(rng.choice(P.shape[0], p=P[s]))
        recompensas[t] = r[s]
    acum = np.cumsum(recompensas) / np.arange(1, T + 1)
    return recompensas, acum


def medias_muestrales_tlc(
    P: np.ndarray,
    ingresos: np.ndarray,
    n: int,
    n_reps: int = 2000,
    semilla: int = 2026,
    pi: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, float, float]:
    """
    Genera medias muestrales de tamaño n bajo π (aprox. i.i.d. en régimen) (eje 19, TLC).

    Returns
    -------
    medias, mu, sigma/sqrt(n)
    """
    P = np.asarray(P, dtype=float)
    r = np.asarray(ingresos, dtype=float).ravel()
    if pi is None:
        pi = distribucion_estacionaria(P)
    mu = esperanza_R(pi, r)
    sigma = desviacion_R(pi, r)
    rng = _rng(semilla)
    # Muestreo i.i.d. desde la estacionaria (ilustra TLC; la dependencia Markov se ignora a propósito)
    idxs = rng.choice(len(r), size=(n_reps, n), p=pi)
    muestras = r[idxs]
    medias = muestras.mean(axis=1)
    return medias, mu, sigma / np.sqrt(n)
