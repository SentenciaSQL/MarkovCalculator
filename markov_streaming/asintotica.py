"""LGN, TLC y convergencia Monte Carlo (Ejes 11-13)."""
import numpy as np

from .markov import simular_cadena, simular_cohorte


def lgn_cadena(P, ingreso, T, rng, x0=1):
    """Promedio acumulado del ingreso a lo largo de UNA trayectoria (teorema ergódico)."""
    x = simular_cadena(P, x0, T, rng)
    r = ingreso[x]
    return x, np.cumsum(r) / np.arange(1, T + 2)


def tlc_promedios(valores, pmf, n, reps, rng):
    """Medias de n observaciones i.i.d. de R ~ pmf, repetidas `reps` veces."""
    muestras = rng.choice(valores, size=(reps, n), p=pmf)
    return muestras.mean(axis=1)


def tlc_suma_markov(P, pi, ingreso, meses, reps, rng):
    """Ingreso acumulado en `meses` por cliente que arranca en régimen estacionario."""
    X = simular_cohorte(P, pi, reps, meses - 1, rng)
    return ingreso[X].sum(axis=1)


def error_monte_carlo(P, tamanos, rng, pi0, T=24, corridas=30):
    """Error L1 entre pi(T) exacta y la frecuencia empírica con N clientes."""
    from .markov import distribucion
    objetivo = distribucion(pi0, P, T)
    n = P.shape[0]
    res = []
    for N in tamanos:
        errs = []
        for _ in range(corridas):
            X = simular_cohorte(P, pi0, N, T, rng)
            frec = np.bincount(X[:, -1], minlength=n) / N
            errs.append(np.abs(frec - objetivo).sum())
        res.append((N, float(np.mean(errs)), float(np.std(errs))))
    return np.array(res)
