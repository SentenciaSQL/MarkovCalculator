"""
figuras.py — Construye Figure de matplotlib para embeber en Tkinter.
Reutiliza la paleta y la lógica visual de ``markov_streaming.graficos``.
"""

from __future__ import annotations

from typing import Mapping, Optional, Sequence

import numpy as np
from matplotlib.figure import Figure

COL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
TINTA, TINTA2 = "#1f2430", "#5b6170"


def fig_evolucion(traj: np.ndarray, pi: np.ndarray, estados: Sequence[str]) -> Figure:
    fig = Figure(figsize=(7, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    t = np.arange(len(traj))
    for k, nombre in enumerate(estados):
        ax.plot(t, traj[:, k], color=COL[k], lw=2, label=f"{nombre} (π={pi[k]:.3f})")
        ax.axhline(pi[k], color=COL[k], lw=1, ls=":")
    ax.set_xlabel("Mes t")
    ax.set_ylabel(r"$\pi_i^{(t)}$")
    ax.set_title(r"Evolución de $\pi^{(t)}=\pi^{(0)}P^t$")
    ax.legend(ncol=2, fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_iniciales(iniciales: Mapping[str, np.ndarray], pi: np.ndarray, estados: Sequence[str]) -> Figure:
    fig = Figure(figsize=(10, 3.2), dpi=100)
    axs = fig.subplots(1, len(iniciales), sharey=True)
    if len(iniciales) == 1:
        axs = [axs]
    for ax, (nombre, tr) in zip(axs, iniciales.items()):
        for k in range(tr.shape[1]):
            ax.plot(tr[:, k], color=COL[k], lw=2)
        ax.set_title(nombre, loc="left", fontsize=9)
        ax.set_xlabel("Mes t")
        ax.grid(True, alpha=0.3)
    axs[0].set_ylabel("Probabilidad")
    fig.suptitle("Distinto inicio, mismo destino π", fontweight="bold", color=TINTA)
    fig.tight_layout()
    return fig


def fig_pmf_fda(valores: np.ndarray, probs: np.ndarray, F_vals: np.ndarray, F: np.ndarray) -> Figure:
    fig = Figure(figsize=(7.5, 3.4), dpi=100)
    ax1 = fig.add_subplot(121)
    ax1.vlines(valores, 0, probs, color=COL[0], lw=2)
    ax1.plot(valores, probs, "o", color=COL[0])
    ax1.set_title("PMF del ingreso R")
    ax1.set_xlabel("USD/mes")
    ax1.grid(True, alpha=0.3)

    ax2 = fig.add_subplot(122)
    xs = np.concatenate([[F_vals[0] - 2], F_vals, [F_vals[-1] + 2]])
    Fs = np.concatenate([[0], F, [1]])
    ax2.step(xs, Fs, where="post", color=COL[0], lw=2)
    ax2.plot(F_vals, F, "o", color=COL[0])
    ax2.set_title("FDA discreta de R")
    ax2.set_xlabel("USD/mes")
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_heatmap(joint: np.ndarray, estados: Sequence[str]) -> Figure:
    fig = Figure(figsize=(5.2, 4.4), dpi=100)
    ax = fig.add_subplot(111)
    im = ax.imshow(joint, cmap="YlOrBr")
    ax.set_xticks(range(len(estados)))
    ax.set_yticks(range(len(estados)))
    ax.set_xticklabels(estados, rotation=45, ha="right")
    ax.set_yticklabels(estados)
    ax.set_xlabel("Estado en t+1")
    ax.set_ylabel("Estado en t")
    ax.set_title("Conjunta π_i P_ij")
    for i in range(joint.shape[0]):
        for j in range(joint.shape[1]):
            ax.text(j, i, f"{joint[i, j]:.3f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    return fig


def fig_horas(muestra: np.ndarray, Fmix, ks: float) -> Figure:
    from markov_streaming.variables import fda_empirica

    fig = Figure(figsize=(7.5, 3.4), dpi=100)
    ax1 = fig.add_subplot(121)
    ax1.hist(muestra, bins=40, density=True, color=COL[2], alpha=0.65, edgecolor="white")
    ax1.set_title("Histograma de H (activos)")
    ax1.set_xlabel("horas/día")
    ax1.grid(True, alpha=0.3)

    ax2 = fig.add_subplot(122)
    g = np.linspace(0, max(10, np.quantile(muestra, 0.99)), 300)
    ax2.plot(g, fda_empirica(muestra, g), color=COL[2], lw=2.2, label="Empírica")
    ax2.plot(g, Fmix(g), "--", color=TINTA, lw=1.4, label="Teórica (mezcla)")
    ax2.set_title(f"FDA de H (KS = {ks:.4f})")
    ax2.set_xlabel("horas/día")
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_mc_barras(freq: np.ndarray, pi_t: np.ndarray, estados: Sequence[str]) -> Figure:
    fig = Figure(figsize=(6.5, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    x = np.arange(len(estados))
    w = 0.35
    ax.bar(x - w / 2, freq, w, label="Simulado", color=COL[0])
    ax.bar(x + w / 2, pi_t, w, label="π(T) exacta", color=COL[1])
    ax.set_xticks(x)
    ax.set_xticklabels(estados)
    ax.set_title("Monte Carlo vs π(T)")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_error_loglog(mc: np.ndarray) -> Figure:
    fig = Figure(figsize=(6, 3.4), dpi=100)
    ax = fig.add_subplot(111)
    ax.loglog(mc[:, 0], mc[:, 1], "o-", color=COL[0], lw=2, label="Error L1 medio")
    ref = mc[0, 1] * np.sqrt(mc[0, 0] / mc[:, 0])
    ax.loglog(mc[:, 0], ref, "--", color=TINTA2, lw=1.2, label=r"∝ 1/√N")
    ax.set_xlabel("N clientes")
    ax.set_ylabel(r"$\|\hat\pi-\pi\|_1$")
    ax.set_title("Convergencia Monte Carlo")
    ax.legend(fontsize=8)
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_lgn(prom: np.ndarray, mu: float) -> Figure:
    fig = Figure(figsize=(7, 3.4), dpi=100)
    ax = fig.add_subplot(111)
    n = np.arange(1, len(prom) + 1)
    ax.semilogx(n, prom, color=COL[0], lw=1.6, label="Promedio acumulado")
    ax.axhline(mu, color=TINTA, ls="--", label=f"E[R]={mu:.3f}")
    ax.set_xlabel("Meses (log)")
    ax.set_ylabel("USD/mes")
    ax.set_title("LGN / teorema ergódico")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_tlc(medias: np.ndarray, mu: float, sd: float, n: int) -> Figure:
    fig = Figure(figsize=(6.5, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    ax.hist(medias, bins=30, density=True, color=COL[2], edgecolor="white", alpha=0.7)
    se = sd / np.sqrt(n)
    xs = np.linspace(mu - 4 * se, mu + 4 * se, 250)
    dens = np.exp(-0.5 * ((xs - mu) / se) ** 2) / (se * np.sqrt(2 * np.pi))
    ax.plot(xs, dens, color=TINTA, lw=1.8, label=r"N(μ, σ²/n)")
    ax.set_title(f"TLC · n={n}")
    ax.set_xlabel(r"$\bar R_n$")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_campana(hs: np.ndarray, gs: np.ndarray) -> Figure:
    fig = Figure(figsize=(6.5, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(hs, gs, "o-", color="#1baf7a", lw=2)
    ax.axhline(0, color="gray", ls="--")
    ax.set_xlabel("Horizonte T (meses)")
    ax.set_ylabel("Ganancia neta (USD)")
    ax.set_title("Campaña de upgrade")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_geometrica(k: np.ndarray, pmf_teo: np.ndarray, pmf_emp: np.ndarray, nombre: str) -> Figure:
    """PMF geométrica teórica vs empírica (Eje 8)."""
    k = np.asarray(k, dtype=float)
    fig = Figure(figsize=(6.5, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    w = 0.35
    ax.bar(k - w / 2, pmf_teo, w, label="Teórica Geom(p)", color=COL[0])
    ax.bar(k + w / 2, pmf_emp, w, label="Simulada", color=COL[1])
    ax.set_xlabel("Meses seguidos k")
    ax.set_ylabel("P(T = k)")
    ax.set_title(f"Eje 8 · Permanencia en {nombre} (soporte infinito)")
    ax.set_xticks(list(k.astype(int)))
    ax.legend(fontsize=8)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    return fig
