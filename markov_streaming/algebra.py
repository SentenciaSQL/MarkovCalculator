"""Álgebra lineal para procesos estocásticos (Ejes 14-17).

Se implementa la multiplicación matricial desde la definición
(C_ij = sum_k A_ik B_kj) y se contrasta con NumPy (operador @).
"""
import numpy as np

TOL = 1e-10


def matmul(A, B):
    """Producto matricial por definición. A: m x n, B: n x p -> m x p."""
    A = np.atleast_2d(np.asarray(A, dtype=float))
    B = np.atleast_2d(np.asarray(B, dtype=float))
    m, n = A.shape
    n2, p = B.shape
    if n != n2:
        raise ValueError(f"Dimensiones incompatibles: {A.shape} x {B.shape}")
    C = np.zeros((m, p))
    for i in range(m):
        for j in range(p):
            s = 0.0
            for k in range(n):
                s += A[i, k] * B[k, j]
            C[i, j] = s
    return C


def matpow(P, t):
    """P^t por exponenciación binaria usando matmul (O(n^3 log t))."""
    P = np.asarray(P, dtype=float)
    if P.shape[0] != P.shape[1]:
        raise ValueError("La matriz debe ser cuadrada (Eje 15)")
    R = np.eye(P.shape[0])
    base = P.copy()
    while t > 0:
        if t & 1:
            R = matmul(R, base)
        base = matmul(base, base)
        t >>= 1
    return R


def es_vector_probabilidad(v, tol=1e-9):
    """pi_i >= 0 y sum pi_i = 1 (Eje 17)."""
    v = np.asarray(v, dtype=float)
    return bool(v.ndim == 1 and np.all(v >= -tol) and abs(v.sum() - 1) < tol)


def es_estocastica(P, tol=1e-9):
    """Matriz cuadrada con P_ij >= 0 y cada fila sumando 1 (Eje 17)."""
    P = np.asarray(P, dtype=float)
    return bool(P.ndim == 2 and P.shape[0] == P.shape[1]
                and np.all(P >= -tol) and np.allclose(P.sum(axis=1), 1, atol=tol))
