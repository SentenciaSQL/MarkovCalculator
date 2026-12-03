"""
algebra.py — Operaciones matriciales y validaciones.
Ejes 1–2 (probabilidad) y 13 (álgebra de la cadena de Markov).
"""

from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np


def potencia_matriz(P: np.ndarray, t: int) -> np.ndarray:
    """
    Calcula P^t (eje 13–14: evolución de la cadena).

    Parameters
    ----------
    P : matriz de transición
    t : exponente no negativo
    """
    P = np.asarray(P, dtype=float)
    if t < 0:
        raise ValueError("El exponente t debe ser ≥ 0.")
    if t == 0:
        return np.eye(P.shape[0], dtype=float)
    return np.linalg.matrix_power(P, int(t))


def validar_matriz_transicion(
    P: np.ndarray, tol: float = 1e-9
) -> Tuple[bool, List[str], List[int]]:
    """
    Comprueba P_ij ≥ 0 y que cada fila sume 1 (eje 2 y 13).

    Returns
    -------
    ok : bool
    mensajes : lista de errores legibles
    filas_malas : índices de filas que fallan (para marcar en rojo en la UI)
    """
    P = np.asarray(P, dtype=float)
    mensajes: List[str] = []
    filas_malas: List[int] = []

    if P.ndim != 2 or P.shape[0] != P.shape[1]:
        return False, ["P debe ser una matriz cuadrada."], list(range(P.shape[0]))

    if np.any(P < -tol):
        for i in range(P.shape[0]):
            if np.any(P[i] < -tol):
                filas_malas.append(i)
                mensajes.append(f"La fila {i} tiene entradas negativas.")
        filas_malas = sorted(set(filas_malas))

    for i, fila in enumerate(P):
        s = float(np.sum(fila))
        if abs(s - 1.0) > 1e-6:
            if i not in filas_malas:
                filas_malas.append(i)
            mensajes.append(f"La fila {i} suma {s:.6f} ≠ 1.")

    ok = len(mensajes) == 0
    return ok, mensajes, sorted(set(filas_malas))


def validar_vector_probabilidad(
    pi: Sequence[float], tol: float = 1e-9
) -> Tuple[bool, str]:
    """
    Verifica que π sea un vector de probabilidad (eje 2).
    """
    pi = np.asarray(pi, dtype=float).ravel()
    if np.any(pi < -tol):
        return False, "π(0) tiene componentes negativas."
    s = float(np.sum(pi))
    if abs(s - 1.0) > 1e-6:
        return False, f"π(0) suma {s:.6f} ≠ 1."
    return True, "π(0) es un vector de probabilidad válido."


def normalizar_filas(P: np.ndarray) -> np.ndarray:
    """
    Normaliza cada fila para que sume 1 (eje 13).
    Filas con suma ≤ 0 se reemplazan por la uniforme.
    """
    P = np.asarray(P, dtype=float).copy()
    # Recortar negativos a 0 antes de normalizar
    P = np.maximum(P, 0.0)
    for i in range(P.shape[0]):
        s = float(np.sum(P[i]))
        if s <= 0:
            P[i] = np.ones(P.shape[1]) / P.shape[1]
        else:
            P[i] = P[i] / s
    return P
