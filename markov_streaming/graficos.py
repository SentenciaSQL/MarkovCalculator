"""
graficos.py — Figuras matplotlib reutilizables del paquete (eje 14–20).
La app embebe estas (u otras) con FigureCanvasTkAgg.
"""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from matplotlib.figure import Figure

from .analisis import densidad_mezcla_exponencial, fda_mezcla_exponencial
from .markov import distribucion_estacionaria, trayectoria_distribuciones


def fig_evolucion_pi(
    pi0: np.ndarray,
    P: np.ndarray,
    T: int = 40,
    estados: Optional[Sequence[str]] = None,
    pi: Optional[np.ndarray] = None,
) -> Figure:
    """Evolución de π(t) con líneas horizontales de π (eje 14–15)."""
    traj = trayectoria_distribuciones(pi0, P, T)
    if pi is None:
        pi = distribucion_estacionaria(P)
    if estados is None:
        estados = [f"E{i}" for i in range(P.shape[0])]
    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)
    xs = np.arange(T + 1)
    for i, nombre in enumerate(estados):
        ax.plot(xs, traj[:, i], label=nombre, linewidth=2)
        ax.axhline(pi[i], color=ax.lines[-1].get_color(), linestyle="--", alpha=0.5)
    ax.set_xlabel("Mes t")
    ax.set_ylabel("π_i(t)")
    ax.set_title("Evolución de la distribución y límite estacionario")
    ax.legend(loc="best", fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_independencia_inicial(
    P: np.ndarray,
    T: int = 40,
    estados: Optional[Sequence[str]] = None,
) -> Figure:
    """Convergencia desde 4 condiciones iniciales distintas (eje 15–16)."""
    n = P.shape[0]
    if estados is None:
        estados = [f"E{i}" for i in range(n)]
    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)
    for i in range(n):
        pi0 = np.zeros(n)
        pi0[i] = 1.0
        traj = trayectoria_distribuciones(pi0, P, T)
        # Distancia L1 a la estacionaria
        pi = distribucion_estacionaria(P)
        dist = 0.5 * np.sum(np.abs(traj - pi), axis=1)
        ax.plot(np.arange(T + 1), dist, label=f"Inicio: {estados[i]}", linewidth=2)
    ax.set_xlabel("Mes t")
    ax.set_ylabel("‖π(t)−π‖_TV")
    ax.set_title("Independencia del estado inicial (convergencia)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_pmf_fda(
    valores: np.ndarray, probs: np.ndarray, F_vals: np.ndarray, F: np.ndarray
) -> Figure:
    """PMF y FDA en escalera de R (ejes 6 y 10)."""
    fig = Figure(figsize=(7, 4), dpi=100)
    ax1 = fig.add_subplot(121)
    ax1.vlines(valores, 0, probs, linewidth=2)
    ax1.plot(valores, probs, "o")
    ax1.set_title("PMF de R")
    ax1.set_xlabel("USD/mes")
    ax1.set_ylabel("P(R=r)")
    ax1.grid(True, alpha=0.3)

    ax2 = fig.add_subplot(122)
    # Escalera
    xs = [F_vals[0] - 1]
    ys = [0.0]
    for v, f in zip(F_vals, F):
        xs.extend([v, v])
        ys.extend([ys[-1], f])
    xs.append(F_vals[-1] + 1)
    ys.append(F[-1])
    ax2.plot(xs, ys, drawstyle="steps-post", linewidth=2)
    ax2.set_title("FDA de R")
    ax2.set_xlabel("USD/mes")
    ax2.set_ylabel("F(r)")
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_heatmap_conjunta(joint: np.ndarray, estados: Sequence[str]) -> Figure:
    """Mapa de calor de la conjunta (R_t, R_{t+1}) vía estados (eje 11)."""
    fig = Figure(figsize=(5.5, 4.5), dpi=100)
    ax = fig.add_subplot(111)
    im = ax.imshow(joint, cmap="YlOrBr", origin="upper")
    ax.set_xticks(range(len(estados)))
    ax.set_yticks(range(len(estados)))
    ax.set_xticklabels(estados, rotation=45, ha="right")
    ax.set_yticklabels(estados)
    ax.set_xlabel("Estado en t+1")
    ax.set_ylabel("Estado en t")
    ax.set_title("Conjunta estacionaria π_i P_ij")
    for i in range(joint.shape[0]):
        for j in range(joint.shape[1]):
            ax.text(j, i, f"{joint[i, j]:.3f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    return fig


def fig_horas_exponencial(
    muestra: np.ndarray, medias: np.ndarray, pi: np.ndarray
) -> Figure:
    """Histograma vs densidad y FDA empírica vs teórica (eje 12)."""
    fig = Figure(figsize=(7.5, 4), dpi=100)
    ax1 = fig.add_subplot(121)
    ax1.hist(muestra, bins=40, density=True, alpha=0.55, color="#2f6f8f", label="Histograma")
    xs = np.linspace(0, max(np.quantile(muestra, 0.99), 1e-6), 300)
    ax1.plot(xs, densidad_mezcla_exponencial(xs, medias, pi), "r-", lw=2, label="Densidad mezcla")
    ax1.set_title("Horas diarias H")
    ax1.set_xlabel("Horas")
    ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.3)

    ax2 = fig.add_subplot(122)
    m_sorted = np.sort(muestra)
    emp = np.arange(1, len(m_sorted) + 1) / len(m_sorted)
    ax2.step(m_sorted, emp, where="post", label="FDA empírica")
    ax2.plot(m_sorted, fda_mezcla_exponencial(m_sorted, medias, pi), "r-", lw=2, label="FDA teórica")
    ax2.set_title("FDA empírica vs teórica")
    ax2.set_xlabel("Horas")
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_montecarlo_barras(
    freq: np.ndarray, pi_t: np.ndarray, estados: Sequence[str]
) -> Figure:
    """Barras: frecuencia simulada vs π(T) exacta (eje 18)."""
    fig = Figure(figsize=(6.5, 4), dpi=100)
    ax = fig.add_subplot(111)
    x = np.arange(len(estados))
    w = 0.35
    ax.bar(x - w / 2, freq, w, label="Simulado", color="#3d7ea6")
    ax.bar(x + w / 2, pi_t, w, label="π(T) exacta", color="#c47b2c")
    ax.set_xticks(x)
    ax.set_xticklabels(estados)
    ax.set_ylabel("Probabilidad")
    ax.set_title("Monte Carlo vs distribución exacta")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_error_loglog(ns: np.ndarray, errores: np.ndarray) -> Figure:
    """Error vs N en log-log con referencia 1/√N (eje 18)."""
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.loglog(ns, errores, "o-", label="‖f̂−π(T)‖₁")
    # Recta de referencia proporcional a 1/√N anclada en el primer punto
    ref = errores[0] * np.sqrt(ns[0] / ns)
    ax.loglog(ns, ref, "--", label="Referencia ∝ 1/√N")
    ax.set_xlabel("N clientes")
    ax.set_ylabel("Error")
    ax.set_title("Convergencia Monte Carlo")
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_promedio_ergodico(
    acum: np.ndarray, mu: float
) -> Figure:
    """Promedio acumulado → E[R] (eje 19)."""
    fig = Figure(figsize=(6.5, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(np.arange(1, len(acum) + 1), acum, lw=1.5, label="Promedio acumulado")
    ax.axhline(mu, color="crimson", ls="--", label=f"E[R]={mu:.2f}")
    ax.set_xlabel("Mes t")
    ax.set_ylabel("Promedio de ingresos")
    ax.set_title("Teorema ergódico / LGN en la trayectoria")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_tlc_histograma(
    medias: np.ndarray, mu: float, se: float
) -> Figure:
    """Histograma de medias muestrales + N(μ, σ²/n) (eje 19)."""
    fig = Figure(figsize=(6.5, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.hist(medias, bins=30, density=True, alpha=0.6, color="#2f6f8f", label="Medias muestrales")
    xs = np.linspace(mu - 4 * se, mu + 4 * se, 250)
    dens = (1.0 / (se * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((xs - mu) / se) ** 2)
    ax.plot(xs, dens, "r-", lw=2, label=r"N(μ, σ²/n)")
    ax.set_title("Teorema del límite central")
    ax.set_xlabel("Media muestral")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_campana(horizontes: np.ndarray, ganancias: np.ndarray) -> Figure:
    """Ganancia neta vs horizonte (eje 20)."""
    fig = Figure(figsize=(6.5, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(horizontes, ganancias, "o-", lw=2, color="#1f6f5b")
    ax.axhline(0, color="gray", ls="--")
    ax.set_xlabel("Horizonte T (meses)")
    ax.set_ylabel("Ganancia neta (USD)")
    ax.set_title("Campaña de upgrade: ganancia vs horizonte")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig
