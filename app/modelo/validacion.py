"""
validacion.py — Validación/normalización para la pestaña Configuración.
Complementa ``es_estocastica`` / ``es_vector_probabilidad`` del paquete Colab
con mensajes por fila (para marcar en rojo).
"""

from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np


def validar_matriz_transicion(
    P: np.ndarray, tol: float = 1e-9
) -> Tuple[bool, List[str], List[int]]:
    P = np.asarray(P, dtype=float)
    msgs: List[str] = []
    malas: List[int] = []
    if P.ndim != 2 or P.shape[0] != P.shape[1]:
        return False, ["P debe ser cuadrada."], list(range(max(P.shape[0], 1)))
    for i, fila in enumerate(P):
        if np.any(fila < -tol):
            malas.append(i)
            msgs.append(f"La fila {i} tiene entradas negativas.")
        s = float(fila.sum())
        if abs(s - 1.0) > 1e-6:
            if i not in malas:
                malas.append(i)
            msgs.append(f"La fila {i} suma {s:.6f} ≠ 1.")
    return len(msgs) == 0, msgs, sorted(set(malas))


def validar_vector_probabilidad(pi: Sequence[float], tol: float = 1e-9) -> Tuple[bool, str]:
    pi = np.asarray(pi, dtype=float).ravel()
    if np.any(pi < -tol):
        return False, "π(0) tiene componentes negativas."
    s = float(pi.sum())
    if abs(s - 1.0) > 1e-6:
        return False, f"π(0) suma {s:.6f} ≠ 1."
    return True, "π(0) es un vector de probabilidad válido."


def normalizar_filas(P: np.ndarray) -> np.ndarray:
    P = np.maximum(np.asarray(P, dtype=float).copy(), 0.0)
    for i in range(P.shape[0]):
        s = float(P[i].sum())
        P[i] = np.ones(P.shape[1]) / P.shape[1] if s <= 0 else P[i] / s
    return P
