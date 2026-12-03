"""Cadenas de Markov: distribución de estados, regularidad y estacionariedad (Ejes 18-20)."""
import numpy as np

from .algebra import matmul, matpow, es_estocastica, es_vector_probabilidad


def distribucion(pi0, P, t):
    """pi(t) = pi(0) P^t (vector fila)  (Eje 19)."""
    if not es_vector_probabilidad(pi0) or not es_estocastica(P):
        raise ValueError("pi0 debe ser vector de probabilidad y P estocástica")
    return matmul(np.atleast_2d(pi0), matpow(P, t)).ravel()


def trayectoria_distribucion(pi0, P, T):
    """Matriz (T+1) x n con pi(0), pi(1), ..., pi(T) por recurrencia pi(t+1)=pi(t)P."""
    out = [np.asarray(pi0, dtype=float)]
    for _ in range(T):
        out.append(matmul(np.atleast_2d(out[-1]), P).ravel())
    return np.array(out)


def es_regular(P, max_pot=None):
    """Regular si existe k con P^k > 0 (todas las entradas). Cota de Wielandt: (n-1)^2+1."""
    n = P.shape[0]
    max_pot = max_pot or (n - 1) ** 2 + 1
    Q = np.eye(n)
    for k in range(1, max_pot + 1):
        Q = matmul(Q, P)
        if np.all(Q > 0):
            return True, k
    return False, None


def estacionaria_sistema(P):
    """Resuelve pi(P - I) = 0 con sum pi = 1 (sistema sobredeterminado, mínimos cuadrados)."""
    n = P.shape[0]
    A = np.vstack([(P - np.eye(n)).T, np.ones(n)])
    b = np.zeros(n + 1); b[-1] = 1.0
    pi, *_ = np.linalg.lstsq(A, b, rcond=None)
    return pi


def estacionaria_espectral(P):
    """Autovector izquierdo de P asociado al autovalor 1, normalizado."""
    vals, vecs = np.linalg.eig(P.T)
    k = np.argmin(np.abs(vals - 1))
    v = np.real(vecs[:, k])
    return v / v.sum(), np.sort(np.abs(vals))[::-1]


def simular_cadena(P, x0, T, rng):
    """Simula X_0..X_T por el método de la transformada inversa sobre cada fila."""
    acum = np.cumsum(P, axis=1)
    x = np.empty(T + 1, dtype=int)
    x[0] = x0
    u = rng.random(T)
    for t in range(T):
        x[t + 1] = min(np.searchsorted(acum[x[t]], u[t], side="right"), P.shape[0] - 1)
    return x


def simular_cohorte(P, pi0, N, T, rng):
    """Simula N clientes independientes durante T meses (vectorizado). Devuelve N x (T+1)."""
    n = P.shape[0]
    acum = np.cumsum(P, axis=1)
    X = np.empty((N, T + 1), dtype=int)
    X[:, 0] = rng.choice(n, size=N, p=pi0)
    for t in range(T):
        u = rng.random(N)
        X[:, t + 1] = np.minimum((u[:, None] > acum[X[:, t]]).sum(axis=1), n - 1)
    return X


def estimar_P(secuencias, n):
    """Estimador de máxima verosimilitud: P_ij = n_ij / n_i."""
    C = np.zeros((n, n))
    for s in np.atleast_2d(secuencias):
        np.add.at(C, (s[:-1], s[1:]), 1)
    totales = C.sum(axis=1, keepdims=True)
    if np.any(totales == 0):
        raise ValueError("Al menos un estado no registra transiciones salientes en la muestra.")
    return C / totales


def tiempo_mezcla(P, pi, eps=0.01):
    """Menor t tal que max_i ||P^t(i,.) - pi||_TV <= eps."""
    Q = np.eye(P.shape[0])
    for t in range(1, 1000):
        Q = matmul(Q, P)
        if 0.5 * np.abs(Q - pi).sum(axis=1).max() <= eps:
            return t
    return None
