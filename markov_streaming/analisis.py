"""
analisis.py — Variable continua (horas), KS y campaña de upgrade.
Ejes 12, 17 (KS/ajuste) y 20 (decisión de negocio).
"""

from __future__ import annotations

from typing import Optional, Sequence, Tuple

import numpy as np

from .markov import distribucion_estacionaria


def densidad_mezcla_exponencial(
    x: np.ndarray, medias: np.ndarray, pi: np.ndarray
) -> np.ndarray:
    """
    Densidad de la mezcla ∑ π_i Exp(media=m_i) (eje 12).
    Parametrización por media: f(x)= (1/m) e^{-x/m}.
    """
    x = np.asarray(x, dtype=float)
    medias = np.asarray(medias, dtype=float).ravel()
    pi = np.asarray(pi, dtype=float).ravel()
    f = np.zeros_like(x, dtype=float)
    for m, p in zip(medias, pi):
        m = max(float(m), 1e-12)
        f += p * (1.0 / m) * np.exp(-x / m)
    return f


def fda_mezcla_exponencial(
    x: np.ndarray, medias: np.ndarray, pi: np.ndarray
) -> np.ndarray:
    """FDA teórica de la mezcla exponencial (eje 12)."""
    x = np.asarray(x, dtype=float)
    medias = np.asarray(medias, dtype=float).ravel()
    pi = np.asarray(pi, dtype=float).ravel()
    F = np.zeros_like(x, dtype=float)
    for m, p in zip(medias, pi):
        m = max(float(m), 1e-12)
        F += p * (1.0 - np.exp(-np.maximum(x, 0.0) / m))
    return F


def mezclar_horas_exponenciales(
    medias: np.ndarray,
    pi: np.ndarray,
    n: int,
    semilla: int = 2026,
) -> np.ndarray:
    """
    Muestra i.i.d. de H: primero el plan ~ π, luego H|plan ~ Exp(media) (eje 12).
    """
    medias = np.asarray(medias, dtype=float).ravel()
    pi = np.asarray(pi, dtype=float).ravel()
    rng = np.random.default_rng(semilla)
    estados = rng.choice(len(medias), size=n, p=pi)
    return rng.exponential(medias[estados])


def estadistico_ks_mezcla(
    muestra: np.ndarray, medias: np.ndarray, pi: np.ndarray
) -> float:
    """
    Estadístico KS = sup |F_n − F| frente a la FDA de la mezcla (eje 12/ajuste).
    """
    muestra = np.sort(np.asarray(muestra, dtype=float))
    n = len(muestra)
    if n == 0:
        return 0.0
    F = fda_mezcla_exponencial(muestra, medias, pi)
    i = np.arange(1, n + 1)
    d_plus = np.max(i / n - F)
    d_minus = np.max(F - (i - 1) / n)
    return float(max(d_plus, d_minus))


def _matriz_campana(P: np.ndarray, fila_basico: np.ndarray, idx_basico: int = 1) -> np.ndarray:
    P2 = np.asarray(P, dtype=float).copy()
    P2[idx_basico] = np.asarray(fila_basico, dtype=float).ravel()
    return P2


def ganancia_campana(
    P: np.ndarray,
    ingresos: np.ndarray,
    fila_campana: np.ndarray,
    costo: float,
    horizonte: int,
    estado_inicial: int = 1,
    idx_basico: int = 1,
) -> float:
    """
    Ganancia neta de una campaña one-shot (eje 20).

    Se aplica la fila modificada solo en la primera transición; después se
    vuelve a P. El ingreso se cobra *después* de cada transición:

        G(T) = ∑_{t=1}^T (E_camp[R_t] − E_base[R_t]) − costo.
    """
    if horizonte < 1:
        raise ValueError("El horizonte debe ser ≥ 1.")
    P = np.asarray(P, dtype=float)
    r = np.asarray(ingresos, dtype=float).ravel()
    P2 = _matriz_campana(P, fila_campana, idx_basico=idx_basico)

    pb = np.zeros(P.shape[0])
    pc = np.zeros(P.shape[0])
    pb[estado_inicial] = 1.0
    pc[estado_inicial] = 1.0
    total_b = 0.0
    total_c = 0.0
    for t in range(horizonte):
        pb = pb @ P
        if t == 0:
            pc = pc @ P2
        else:
            pc = pc @ P
        total_b += float(pb @ r)
        total_c += float(pc @ r)
    return total_c - total_b - float(costo)


def curva_ganancia_campana(
    P: np.ndarray,
    ingresos: np.ndarray,
    fila_campana: np.ndarray,
    costo: float,
    horizontes: Sequence[int],
    estado_inicial: int = 1,
) -> Tuple[np.ndarray, np.ndarray]:
    """G(T) para varios horizontes (eje 20)."""
    hs = np.asarray(list(horizontes), dtype=int)
    gs = np.array(
        [
            ganancia_campana(
                P, ingresos, fila_campana, costo, int(h), estado_inicial=estado_inicial
            )
            for h in hs
        ],
        dtype=float,
    )
    return hs, gs


def horizonte_equilibrio(
    P: np.ndarray,
    ingresos: np.ndarray,
    fila_campana: np.ndarray,
    costo: float,
    max_h: int = 24,
    estado_inicial: int = 1,
) -> Optional[int]:
    """
    Menor T ∈ {1,…,max_h} con G(T) ≥ 0 (break-even, eje 20).
    """
    for h in range(1, max_h + 1):
        if ganancia_campana(P, ingresos, fila_campana, costo, h, estado_inicial) >= 0:
            return h
    return None
