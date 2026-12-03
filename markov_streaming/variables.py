"""Variables aleatorias discretas, conjuntas, funciones y continuas (Ejes 1-10)."""
import numpy as np


# ---------- Ejes 1-4: V.A. finita ----------
def esperanza(valores, pmf):
    return float(np.dot(valores, pmf))


def varianza(valores, pmf):
    mu = esperanza(valores, pmf)
    return float(np.dot((np.asarray(valores) - mu) ** 2, pmf))


def fda_discreta(valores, pmf):
    """F_X(x) = P(X <= x) en los puntos de salto (valores ordenados)."""
    orden = np.argsort(valores)
    return np.asarray(valores)[orden], np.cumsum(np.asarray(pmf)[orden])


def juego_justo(ganancias, pmf, costo):
    """Ventaja esperada E[G] - costo. Justo si = 0."""
    return esperanza(ganancias, pmf) - costo


# ---------- Ejes 5-6: distribución conjunta ----------
def conjunta_transicion(pi, P):
    """p(i,j) = P(X_t=i, X_{t+1}=j) = pi_i P_ij."""
    return np.asarray(pi)[:, None] * P


def marginales(J):
    return J.sum(axis=1), J.sum(axis=0)


def covarianza(J, vx, vy):
    px, py = marginales(J)
    ex, ey = np.dot(vx, px), np.dot(vy, py)
    exy = (np.outer(vx, vy) * J).sum()
    return float(exy - ex * ey)


def son_independientes(J, tol=1e-9):
    """Independencia <=> p(x,y) = p_X(x) p_Y(y) para todo (x,y)."""
    px, py = marginales(J)
    return bool(np.allclose(J, np.outer(px, py), atol=tol)), float(np.abs(J - np.outer(px, py)).max())


def ejemplo_cov_cero_dependientes():
    """D = cambio de nivel en {-1,0,1} equiprobable; Z = D^2 (indicador de cambio).
    Cov(D,Z)=0 pero Z es función de D, por lo que NO son independientes."""
    d = np.array([-1, 0, 1]); z = np.array([0, 1])
    J = np.zeros((3, 2))
    for i, di in enumerate(d):
        J[i, int(di ** 2)] = 1 / 3
    return J, d, z


# ---------- Eje 7: funciones de una V.A. ----------
def pmf_de_funcion(valores, pmf, g):
    """PMF de Y = g(X): agrupa probabilidades con la misma imagen."""
    ys = np.array([g(v) for v in valores])
    soporte = np.unique(ys)
    return soporte, np.array([np.asarray(pmf)[ys == y].sum() for y in soporte])


# ---------- Ejes 9-10: continuas ----------
def fda_exponencial(x, media):
    x = np.asarray(x, dtype=float)
    return np.where(x < 0, 0.0, 1 - np.exp(-x / media))


def fda_empirica(muestra, x):
    s = np.sort(muestra)
    return np.searchsorted(s, x, side="right") / len(s)


def ks_estadistico(muestra, fda_teorica):
    """Estadístico de Kolmogorov-Smirnov D_n = sup |F_n(x) - F(x)|."""
    s = np.sort(muestra); n = len(s)
    F = fda_teorica(s)
    return float(max(np.max(np.arange(1, n + 1) / n - F), np.max(F - np.arange(0, n) / n)))
