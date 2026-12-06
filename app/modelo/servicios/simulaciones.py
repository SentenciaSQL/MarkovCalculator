"""
Suite de simulaciones del laboratorio Markov Streaming.

Ejecuta la cohorte Monte Carlo, el error vs N, la trayectoria eriódica
y estadísticas muestrales listas para exportar o embeber en el informe.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Sequence

import numpy as np

from markov_streaming.asintotica import error_monte_carlo, lgn_cadena
from markov_streaming.markov import (
    distribucion,
    estacionaria_sistema,
    simular_cohorte,
    tiempo_mezcla,
)
from markov_streaming.variables import (
    covarianza,
    conjunta_transicion,
    esperanza,
    fda_discreta,
    varianza,
)
from app.modelo.servicios.campana import ventaja_horizonte


@dataclass
class ResultadoSimulaciones:
    """Paquete homogéneo de resultados de simulación + KPIs teóricos."""

    estados: List[str]
    semilla: int
    N: int
    T: int
    P: np.ndarray
    ingresos: np.ndarray
    pi0: np.ndarray
    pi: np.ndarray
    pi_t: np.ndarray
    mu: float
    sigma: float
    rho: float
    tmix: int
    lam2: float
    freq: np.ndarray
    error_l1: float
    muestra_R: np.ndarray
    X: np.ndarray
    mc_error: np.ndarray
    media_muestral: float
    sd_muestral: float
    g1: float
    g12: float
    break_even: int | None
    estadisticos_muestra: Dict[str, float] = field(default_factory=dict)
    tablas: Dict[str, List[List[Any]]] = field(default_factory=dict)

    def resumen_ejecutivo(self) -> List[str]:
        be = f"mes {self.break_even}" if self.break_even else "no alcanzado en 12 meses"
        return [
            f"Ingreso esperado estacionario E[R] = {self.mu:.2f} USD/mes (σ = {self.sigma:.2f}).",
            f"Mezcla a ε=0.01 en {self.tmix} meses (|λ₂| = {self.lam2:.3f}).",
            f"Simulación N={self.N}, T={self.T}: error L1 vs π(T) = {self.error_l1:.4f}.",
            f"Media muestral de R al mes T = {self.media_muestral:.2f} "
            f"(teórica π(T)·R ≈ {float(self.pi_t @ self.ingresos):.2f}).",
            f"Campaña upgrade: G(1) = {self.g1:.2f} USD · G(12) = {self.g12:.2f} USD · "
            f"break-even = {be}.",
        ]


def ejecutar_simulaciones(
    *,
    P: np.ndarray,
    ingresos: np.ndarray,
    pi0: np.ndarray,
    estados: Sequence[str],
    semilla: int = 2026,
    N: int = 5000,
    T: int = 24,
    costo_campana: float = 1.50,
    fila_campana: np.ndarray | None = None,
) -> ResultadoSimulaciones:
    """Corre la suite de simulaciones y calcula KPIs teóricos alineados."""
    P = np.asarray(P, float)
    R = np.asarray(ingresos, float)
    pi0 = np.asarray(pi0, float)
    estados = list(estados)
    if fila_campana is None:
        fila_campana = np.array([0.08, 0.55, 0.29, 0.08], float)
    else:
        fila_campana = np.asarray(fila_campana, float)

    pi = estacionaria_sistema(P)
    mu = float(esperanza(R, pi))
    var = float(varianza(R, pi))
    sigma = var ** 0.5
    J = conjunta_transicion(pi, P)
    cov = float(covarianza(J, R, R))
    rho = cov / var if var > 0 else 0.0
    tmix = int(tiempo_mezcla(P, pi, 0.01))
    autos = np.sort(np.abs(np.linalg.eigvals(P)))[::-1]
    lam2 = float(autos[1]) if len(autos) > 1 else 0.0
    pi_t = distribucion(pi0, P, T)

    rng = np.random.default_rng(semilla)
    X = simular_cohorte(P, pi0, N, T, rng)
    freq = np.bincount(X[:, -1], minlength=P.shape[0]).astype(float) / N
    error_l1 = float(np.abs(freq - pi_t).sum())
    muestra_R = R[X[:, -1]]
    media_m = float(muestra_R.mean())
    sd_m = float(muestra_R.std(ddof=1)) if N > 1 else 0.0
    q1, mediana, q3 = [float(x) for x in np.percentile(muestra_R, [25, 50, 75])]

    tam = sorted(set([100, 400, 1600, 6400, max(N, 100)]))
    mc_error = error_monte_carlo(P, tam, np.random.default_rng(semilla + 1), pi0, T=T, corridas=8)

    g1 = float(ventaja_horizonte(P, R, fila_campana, costo_campana, 1))
    g12 = float(ventaja_horizonte(P, R, fila_campana, costo_campana, 12))
    gs = [ventaja_horizonte(P, R, fila_campana, costo_campana, h) for h in range(1, 13)]
    break_even = next((h for h, g in enumerate(gs, 1) if g >= 0), None)

    vals, F = fda_discreta(R, pi)
    filas_freq: List[List[Any]] = []
    for v, p, f in zip(R, pi, F):
        conteo = int(np.sum(muestra_R == v))
        filas_freq.append(
            [float(v), round(float(p), 6), round(float(f), 6), conteo, round(conteo / N, 6)]
        )

    # Trayectoria eriódica (LGN) para export / informe
    x0 = int(np.argmax(pi0))
    eriodica, _prom = lgn_cadena(P, R, min(T, 60), np.random.default_rng(semilla + 2), x0=x0)
    eriodica_R = R[eriodica]

    tablas = {
        "frecuencias": [
            ["estado", "freq_empirica", "pi_T", "pi_estacionaria"],
            *[
                [estados[i], round(float(freq[i]), 6), round(float(pi_t[i]), 6), round(float(pi[i]), 6)]
                for i in range(len(estados))
            ],
        ],
        "error_vs_N": [
            ["N", "error_L1_medio"],
            *[[int(row[0]), round(float(row[1]), 6)] for row in mc_error],
        ],
        "pmf_fda": [
            ["r_USD", "pi", "F", "freq_muestra", "rel_freq"],
            *filas_freq,
        ],
        "campana": [
            ["horizonte_meses", "ganancia_neta_USD"],
            *[[h, round(float(g), 4)] for h, g in enumerate(gs, 1)],
        ],
        "muestra_R": [
            ["obs", "estado_idx", "estado", "R_USD"],
            *[
                [i + 1, int(X[i, -1]), estados[int(X[i, -1])], float(R[int(X[i, -1])])]
                for i in range(min(N, 1000))
            ],
        ],
        "trayectoria_eriodica": [
            ["mes", "estado_idx", "estado", "R_USD"],
            *[
                [t, int(eriodica[t]), estados[int(eriodica[t])], float(eriodica_R[t])]
                for t in range(len(eriodica))
            ],
        ],
        "kpis": [
            ["indicador", "valor"],
            ["E[R]", round(mu, 4)],
            ["sigma", round(sigma, 4)],
            ["rho", round(rho, 4)],
            ["|lambda2|", round(lam2, 4)],
            ["tiempo_mezcla", tmix],
            ["error_L1_MC", round(error_l1, 6)],
            ["media_muestral_T", round(media_m, 4)],
            ["sd_muestral_T", round(sd_m, 4)],
            ["G(1)", round(g1, 4)],
            ["G(12)", round(g12, 4)],
            ["break_even", break_even if break_even is not None else "N/A"],
        ],
    }

    return ResultadoSimulaciones(
        estados=estados,
        semilla=semilla,
        N=N,
        T=T,
        P=P,
        ingresos=R,
        pi0=pi0,
        pi=pi,
        pi_t=pi_t,
        mu=mu,
        sigma=sigma,
        rho=rho,
        tmix=tmix,
        lam2=lam2,
        freq=freq,
        error_l1=error_l1,
        muestra_R=muestra_R,
        X=X,
        mc_error=mc_error,
        media_muestral=media_m,
        sd_muestral=sd_m,
        g1=g1,
        g12=g12,
        break_even=break_even,
        estadisticos_muestra={
            "count": float(N),
            "mean": media_m,
            "std": sd_m,
            "min": float(muestra_R.min()),
            "q1": q1,
            "median": mediana,
            "q3": q3,
            "max": float(muestra_R.max()),
        },
        tablas=tablas,
    )
