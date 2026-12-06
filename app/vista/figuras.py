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


def fig_evolucion(
    traj: np.ndarray,
    pi: np.ndarray,
    estados: Sequence[str],
    *,
    t_marca: Optional[int] = None,
    pi_t: Optional[np.ndarray] = None,
) -> Figure:
    fig = Figure(figsize=(7, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    xs = np.arange(len(traj))
    for k, nombre in enumerate(estados):
        if pi_t is not None:
            lab = f"{nombre} (π(t)={float(pi_t[k]):.3f})"
        else:
            lab = f"{nombre} (π∞={pi[k]:.3f})"
        ax.plot(xs, traj[:, k], color=COL[k], lw=2, label=lab)
        ax.axhline(pi[k], color=COL[k], lw=1, ls=":")
    if t_marca is not None and 0 <= t_marca < len(traj):
        ax.axvline(t_marca, color=TINTA, lw=1.4, ls="--", alpha=0.85, label=f"t={t_marca}")
        for k in range(len(estados)):
            ax.plot(t_marca, traj[t_marca, k], "o", color=COL[k], ms=5, zorder=5)
    ax.set_xlabel("Mes t")
    ax.set_ylabel(r"$\pi_i^{(t)}$")
    ax.set_title(r"Evolución de $\pi^{(t)}=\pi^{(0)}P^t$ (dinámica)")
    ax.legend(ncol=2, fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def fig_iniciales(
    iniciales: Mapping[str, np.ndarray],
    pi: np.ndarray,
    estados: Sequence[str],
    *,
    t_marca: Optional[int] = None,
) -> Figure:
    fig = Figure(figsize=(10, 3.2), dpi=100)
    axs = fig.subplots(1, len(iniciales), sharey=True)
    if len(iniciales) == 1:
        axs = [axs]
    for ax, (nombre, tr) in zip(axs, iniciales.items()):
        for k in range(tr.shape[1]):
            ax.plot(tr[:, k], color=COL[k], lw=2)
            ax.axhline(pi[k], color=COL[k], lw=0.8, ls=":", alpha=0.7)
        if t_marca is not None and 0 <= t_marca < len(tr):
            ax.axvline(t_marca, color=TINTA, lw=1.2, ls="--", alpha=0.8)
        ax.set_title(nombre, loc="left", fontsize=9)
        ax.set_xlabel("Mes t")
        ax.grid(True, alpha=0.3)
    axs[0].set_ylabel("Probabilidad")
    titulo = "Distinto inicio, mismo destino π"
    if t_marca is not None:
        titulo += f" · marca t={t_marca}"
    fig.suptitle(titulo, fontweight="bold", color=TINTA)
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


def fig_error_loglog(mc: np.ndarray, *, n_actual: Optional[int] = None) -> Figure:
    fig = Figure(figsize=(6, 3.4), dpi=100)
    ax = fig.add_subplot(111)
    ax.loglog(mc[:, 0], mc[:, 1], "o-", color=COL[0], lw=2, label="Error L1 medio")
    ref = mc[0, 1] * np.sqrt(mc[0, 0] / mc[:, 0])
    ax.loglog(mc[:, 0], ref, "--", color=TINTA2, lw=1.2, label=r"∝ 1/√N")
    if n_actual is not None:
        # marca el N actual (interpola error en log-log si no coincide)
        Ns = mc[:, 0]
        idx = int(np.argmin(np.abs(Ns - n_actual)))
        ax.loglog(
            [n_actual],
            [mc[idx, 1] * np.sqrt(Ns[idx] / max(n_actual, 1))],
            "D",
            color=COL[1],
            ms=8,
            label=f"N actual={n_actual}",
        )
    ax.set_xlabel("N clientes")
    ax.set_ylabel(r"$\|\hat\pi-\pi\|_1$")
    ax.set_title("Convergencia Monte Carlo (dinámica)")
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


def fig_campana(
    hs: np.ndarray,
    gs: np.ndarray,
    *,
    h_marca: Optional[int] = None,
) -> Figure:
    fig = Figure(figsize=(6.5, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(hs, gs, "o-", color="#1baf7a", lw=2)
    ax.axhline(0, color="gray", ls="--")
    if h_marca is not None:
        ax.axvline(h_marca, color=COL[1], ls="--", lw=1.3, alpha=0.85, label=f"h={h_marca}")
        # punto en la curva más cercano
        idx = int(np.argmin(np.abs(np.asarray(hs) - h_marca)))
        ax.plot(hs[idx], gs[idx], "D", color=COL[1], ms=7)
        ax.legend(fontsize=8)
    ax.set_xlabel("Horizonte T (meses)")
    ax.set_ylabel("Ganancia neta (USD)")
    ax.set_title("Campaña de upgrade (dinámica)")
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


def _posiciones_nodos(n: int, radio: float = 1.0) -> tuple[dict[int, tuple[float, float]], np.ndarray]:
    angulos = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n, endpoint=False)
    pos = {i: (float(radio * np.cos(a)), float(radio * np.sin(a))) for i, a in enumerate(angulos)}
    return pos, angulos


def fig_grafo_transicion(
    P: np.ndarray,
    estados: Sequence[str],
    *,
    pi_t: Optional[np.ndarray] = None,
    t: Optional[int] = None,
    resaltado: Optional[int] = None,
    umbral: float = 1e-6,
) -> Figure:
    """
    Grafo dirigido ponderado por P_ij (cadena de Markov), dinámico:

    - Grosor de arista ∝ P_ij (cambia al Aplicar una nueva P).
    - Radio / relleno del nodo ∝ π(t) (cambia al variar t y Calcular).
    - ``resaltado`` marca el estado actual en una animación de paseo.
    """
    from matplotlib.patches import Circle, FancyArrowPatch

    P = np.asarray(P, float)
    n = P.shape[0]
    estados = list(estados)
    if P.shape != (n, n) or len(estados) != n:
        raise ValueError("P y estados deben tener la misma dimensión n×n.")

    if pi_t is None:
        pesos = np.full(n, 1.0 / n)
    else:
        pesos = np.asarray(pi_t, float).ravel()
        if pesos.shape != (n,):
            raise ValueError("pi_t debe tener longitud n.")
        s = float(pesos.sum())
        pesos = pesos / s if s > 0 else np.full(n, 1.0 / n)

    fig = Figure(figsize=(6.8, 6.4), dpi=100)
    ax = fig.add_subplot(111)
    ax.set_aspect("equal")
    ax.axis("off")

    pos, angulos = _posiciones_nodos(n)
    r_base = 0.16 if n <= 4 else 0.14
    r_min, r_max = 0.14, 0.32

    def radio_nodo(i: int) -> float:
        return float(r_min + (r_max - r_min) * pesos[i] / max(pesos.max(), 1e-12))

    # Aristas
    for i in range(n):
        for j in range(n):
            pij = float(P[i, j])
            if pij <= umbral:
                continue
            color = COL[i % len(COL)]
            xi, yi = pos[i]
            xj, yj = pos[j]
            etiqueta = f"{pij:.2f}" if abs(pij - round(pij, 2)) < 1e-9 else f"{pij:.3f}"
            lw = 0.8 + 3.2 * pij  # grosor dinámico
            ri, rj = radio_nodo(i), radio_nodo(j)

            if i == j:
                ang = angulos[i]
                cx = xi + 1.45 * ri * np.cos(ang)
                cy = yi + 1.45 * ri * np.sin(ang)
                loop_r = 0.55 * ri
                ax.add_patch(
                    Circle((cx, cy), loop_r, fill=False, ec=color, lw=lw, zorder=1)
                )
                t0 = ang + 0.9
                ax.annotate(
                    "",
                    xy=(cx + loop_r * np.cos(t0), cy + loop_r * np.sin(t0)),
                    xytext=(
                        cx + loop_r * np.cos(t0 - 0.35),
                        cy + loop_r * np.sin(t0 - 0.35),
                    ),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw),
                    zorder=2,
                )
                ax.text(
                    cx + 1.05 * ri * np.cos(ang),
                    cy + 1.05 * ri * np.sin(ang),
                    etiqueta,
                    ha="center",
                    va="center",
                    fontsize=8,
                    color=color,
                    fontweight="bold",
                    zorder=3,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec=color, lw=0.5, alpha=0.92),
                )
                continue

            bidir = float(P[j, i]) > umbral
            rad = (0.35 if i < j else -0.35) if bidir else 0.12
            dx, dy = xj - xi, yj - yi
            dist = max(np.hypot(dx, dy), 1e-9)
            ux, uy = dx / dist, dy / dist
            start = (xi + ri * ux, yi + ri * uy)
            end = (xj - rj * ux, yj - rj * uy)
            ax.add_patch(
                FancyArrowPatch(
                    start,
                    end,
                    connectionstyle=f"arc3,rad={rad}",
                    arrowstyle="-|>",
                    mutation_scale=12 + 8 * pij,
                    lw=lw,
                    color=color,
                    zorder=1,
                )
            )
            tt = 0.28
            bx = (1 - tt) * start[0] + tt * end[0]
            by = (1 - tt) * start[1] + tt * end[1]
            px, py = -(end[1] - start[1]) / dist, (end[0] - start[0]) / dist
            off = 0.22 * (1.0 if rad >= 0 else -1.0)
            ax.text(
                bx + off * px,
                by + off * py,
                etiqueta,
                ha="center",
                va="center",
                fontsize=8,
                color=color,
                fontweight="bold",
                zorder=3,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec=color, lw=0.6, alpha=0.92),
            )

    # Nodos (tamaño / alpha según π(t))
    for i, nombre in enumerate(estados):
        x, y = pos[i]
        r = radio_nodo(i)
        alpha = 0.18 + 0.72 * pesos[i] / max(pesos.max(), 1e-12)
        face = COL[i % len(COL)]
        destacado = resaltado is not None and int(resaltado) == i
        ax.add_patch(
            Circle(
                (x, y),
                r,
                facecolor=face,
                alpha=alpha if not destacado else 0.95,
                edgecolor="#111111" if destacado else face,
                lw=3.2 if destacado else 2.2,
                zorder=4,
            )
        )
        if destacado:
            ax.add_patch(
                Circle((x, y), r + 0.06, fill=False, ec="#111111", lw=1.2, ls="--", zorder=4)
            )
        corto = nombre if len(nombre) <= 9 else (nombre[:7] + "…")
        ax.text(
            x,
            y + 0.02,
            corto,
            ha="center",
            va="center",
            fontsize=8 if len(corto) > 6 else 9,
            fontweight="bold",
            color=TINTA,
            zorder=5,
        )
        ax.text(
            x,
            y - 0.55 * r,
            f"π={pesos[i]:.3f}",
            ha="center",
            va="top",
            fontsize=7,
            color=TINTA2,
            zorder=5,
        )

    ax.set_xlim(-1.85, 1.85)
    ax.set_ylim(-1.85, 1.85)
    t_txt = f"t={t}" if t is not None else "t"
    ax.set_title(
        rf"Grafo $P_{{ij}}$ · nodos ∝ $\pi^{{({t_txt})}}$ · grosor arista ∝ $P_{{ij}}$",
        fontsize=10,
        color=TINTA,
        pad=8,
    )
    ax.text(
        0.5,
        -0.02,
        "Aristas: cambian al Aplicar P en Configuración  ·  Nodos: cambian con t / Calcular",
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=7.5,
        color=TINTA2,
    )
    fig.tight_layout()
    return fig


class GrafoMarkovAnimable:
    """
    Grafo P reutilizable para animación suave del paseo.

    Se dibuja una sola vez; luego solo se mueven token / resaltados
    y se llama ``canvas.draw_idle()`` (sin recrear la figura).
    """

    def __init__(
        self,
        P: np.ndarray,
        estados: Sequence[str],
        *,
        pi_t: Optional[np.ndarray] = None,
        t: Optional[int] = None,
        umbral: float = 1e-6,
    ):
        from matplotlib.patches import Circle, FancyArrowPatch

        self.P = np.asarray(P, float)
        self.estados = list(estados)
        self.n = self.P.shape[0]
        self.umbral = umbral
        if pi_t is None:
            self.pesos = np.full(self.n, 1.0 / self.n)
        else:
            pesos = np.asarray(pi_t, float).ravel()
            s = float(pesos.sum())
            self.pesos = pesos / s if s > 0 else np.full(self.n, 1.0 / self.n)

        self.fig = fig_grafo_transicion(
            self.P, self.estados, pi_t=self.pesos, t=t, resaltado=None, umbral=umbral
        )
        self.ax = self.fig.axes[0]
        self.pos, self.angulos = _posiciones_nodos(self.n)
        r_min, r_max = 0.14, 0.32
        self.radios = {
            i: float(r_min + (r_max - r_min) * self.pesos[i] / max(self.pesos.max(), 1e-12))
            for i in range(self.n)
        }
        # curvaturas de aristas (misma lógica que fig_grafo_transicion)
        self._rad: dict[tuple[int, int], float] = {}
        for i in range(self.n):
            for j in range(self.n):
                if i == j or float(self.P[i, j]) <= umbral:
                    continue
                bidir = float(self.P[j, i]) > umbral
                self._rad[(i, j)] = (0.35 if i < j else -0.35) if bidir else 0.12

        # Artistas de animación (encima del grafo estático)
        self._anillo = Circle((0, 0), 0.01, fill=False, ec="#111111", lw=2.0, ls="--", visible=False, zorder=8)
        self._token = Circle((0, 0), 0.07, facecolor="#111111", edgecolor="white", lw=1.5, visible=False, zorder=9)
        self._edge_glow: Optional[FancyArrowPatch] = None
        self.ax.add_patch(self._anillo)
        self.ax.add_patch(self._token)
        self._estado: Optional[int] = None
        self._status = self.ax.text(
            0.5,
            1.02,
            "",
            transform=self.ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=9,
            color=TINTA,
            fontweight="bold",
        )

    def _punto_arco(self, i: int, j: int, u: float) -> tuple[float, float]:
        """Punto a fracción u∈[0,1] a lo largo de la arista i→j (arco o bucle)."""
        xi, yi = self.pos[i]
        if i == j:
            # órbita alrededor del bucle exterior
            ang = self.angulos[i]
            ri = self.radios[i]
            cx = xi + 1.45 * ri * np.cos(ang)
            cy = yi + 1.45 * ri * np.sin(ang)
            loop_r = 0.55 * ri
            theta = ang - np.pi + 2 * np.pi * u
            return float(cx + loop_r * np.cos(theta)), float(cy + loop_r * np.sin(theta))

        xj, yj = self.pos[j]
        ri, rj = self.radios[i], self.radios[j]
        dx, dy = xj - xi, yj - yi
        dist = max(np.hypot(dx, dy), 1e-9)
        ux, uy = dx / dist, dy / dist
        x0, y0 = xi + ri * ux, yi + ri * uy
        x1, y1 = xj - rj * ux, yj - rj * uy
        rad = self._rad.get((i, j), 0.12)
        # Bezier cuadrática con control perpendicular (aproxima arc3)
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        px, py = -(y1 - y0) / dist, (x1 - x0) / dist
        cx, cy = mx + rad * 0.85 * dist * px, my + rad * 0.85 * dist * py
        # B(u) = (1-u)^2 P0 + 2(1-u)u C + u^2 P1
        omu = 1.0 - u
        x = omu * omu * x0 + 2 * omu * u * cx + u * u * x1
        y = omu * omu * y0 + 2 * omu * u * cy + u * u * y1
        return float(x), float(y)

    def poner_en_estado(self, estado: int, texto: str = "") -> None:
        x, y = self.pos[int(estado)]
        r = self.radios[int(estado)]
        self._token.center = (x, y)
        self._token.set_radius(0.08)
        self._token.set_visible(True)
        self._anillo.center = (x, y)
        self._anillo.set_radius(r + 0.07)
        self._anillo.set_visible(True)
        self._estado = int(estado)
        self._status.set_text(texto)
        self._quitar_edge_glow()

    def mover_token(self, i: int, j: int, u: float, texto: str = "") -> None:
        """u∈[0,1]: token viaja de i a j; resalta origen al inicio y destino al final."""
        from matplotlib.patches import FancyArrowPatch

        x, y = self._punto_arco(int(i), int(j), float(np.clip(u, 0.0, 1.0)))
        self._token.center = (x, y)
        self._token.set_radius(0.075)
        self._token.set_visible(True)
        # anillo en el destino (crece al acercarse)
        xj, yj = self.pos[int(j)]
        rj = self.radios[int(j)]
        self._anillo.center = (xj, yj)
        self._anillo.set_radius(rj + 0.05 + 0.04 * u)
        self._anillo.set_visible(True)
        self._anillo.set_alpha(0.35 + 0.65 * u)
        self._status.set_text(texto)

        # glow de la arista activa (recrear barato; no el grafo entero)
        self._quitar_edge_glow()
        if i != j:
            xi, yi = self.pos[int(i)]
            ri = self.radios[int(i)]
            dx, dy = xj - xi, yj - yi
            dist = max(np.hypot(dx, dy), 1e-9)
            ux, uy = dx / dist, dy / dist
            start = (xi + ri * ux, yi + ri * uy)
            end = (xj - rj * ux, yj - rj * uy)
            rad = self._rad.get((int(i), int(j)), 0.12)
            self._edge_glow = FancyArrowPatch(
                start,
                end,
                connectionstyle=f"arc3,rad={rad}",
                arrowstyle="-|>",
                mutation_scale=16,
                lw=3.2,
                color="#111111",
                alpha=0.35,
                zorder=6,
            )
            self.ax.add_patch(self._edge_glow)

    def _quitar_edge_glow(self) -> None:
        if self._edge_glow is not None:
            try:
                self._edge_glow.remove()
            except Exception:
                pass
            self._edge_glow = None

    def ocultar_token(self) -> None:
        self._token.set_visible(False)
        self._anillo.set_visible(False)
        self._status.set_text("")
        self._quitar_edge_glow()
        self._estado = None
