"""Visualizaciones del proyecto (matplotlib). Paleta categórica validada (CVD-safe)."""
import numpy as np
import matplotlib.pyplot as plt

COL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]   # I, B, E, P (orden fijo)
TINTA, TINTA2, GRID = "#1f2430", "#5b6170", "#e6e8ec"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c9cdd4",
                     "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.8, "axes.titleweight": "bold",
                     "axes.titlesize": 11, "axes.titlecolor": TINTA, "legend.frameon": False})


def _guardar(fig, ruta):
    fig.tight_layout(); fig.savefig(ruta, dpi=200); plt.close(fig)


def evolucion(res, ruta):
    fig, ax = plt.subplots(figsize=(7, 3.6))
    traj = res["traj"]; t = np.arange(len(traj))
    for k, nombre in enumerate(res["estados"]):
        ax.plot(t, traj[:, k], color=COL[k], lw=2, label=f"{nombre} (π={res['pi'][k]:.3f})")
        ax.axhline(res["pi"][k], color=COL[k], lw=1, ls=":")
    ax.set_xlabel("Mes t"); ax.set_ylabel(r"$\pi_i^{(t)}$")
    ax.set_title(r"Evolución de $\pi^{(t)}=\pi^{(0)}P^t$ (inicio: 100% Básico)")
    ax.set_xlim(0, len(traj)); ax.legend(ncol=2, loc="upper right", fontsize=8)
    _guardar(fig, ruta)


def iniciales(res, ruta):
    """Cuatro paneles: cada punto de partida y los cuatro estados; todos llegan a la misma pi."""
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.0), sharey=True)
    for ax, (nombre, tr) in zip(axs, res["iniciales"].items()):
        for k in range(tr.shape[1]):
            ax.plot(tr[:, k], color=COL[k], lw=2)
        ax.set_title(nombre, loc="left", fontsize=10)
        ax.set_xlabel("Mes t")
    axs[0].set_ylabel("Probabilidad")
    orden = np.argsort(res["pi"])
    ys = np.array(res["pi"], dtype=float)
    for a, b in zip(orden[:-1], orden[1:]):
        if ys[b] - ys[a] < 0.06:
            ys[b] = ys[a] + 0.06
    for k, nombre in enumerate(res["estados"]):
        axs[-1].text(25, ys[k], nombre, va="center", fontsize=8)
    axs[-1].set_xlim(0, 34)
    fig.suptitle("Distinto punto de partida, mismo destino π (cadena regular)", x=0.01, ha="left", fontweight="bold")
    _guardar(fig, ruta)


def lgn(res, ruta):
    fig, ax = plt.subplots(figsize=(7, 3.2))
    p = res["lgn_prom"]; n = np.arange(1, len(p) + 1)
    ax.semilogx(n, p, color=COL[0], lw=1.6, label="Promedio acumulado (una trayectoria)")
    ax.axhline(res["ER"], color=TINTA, lw=1.2, ls="--", label=f"E_π[R] = {res['ER']:.3f}")
    ax.set_xlabel("Meses simulados n (escala log)"); ax.set_ylabel("USD/mes")
    ax.set_title("Ley de los Grandes Números (teorema ergódico)"); ax.legend(fontsize=8)
    _guardar(fig, ruta)


def tlc(res, ruta):
    fig, axs = plt.subplots(1, 3, figsize=(8.5, 2.9), sharey=False)
    mu, sd = res["ER"], res["sdR"]
    for ax, (m, medias) in zip(axs, res["tlc"].items()):
        ax.hist(medias, bins=(14 if m == 5 else 30) if m > 1 else np.arange(-1, 18, 1), density=True,
                color=COL[2], edgecolor="white", lw=0.5)
        if m > 1:
            x = np.linspace(medias.min(), medias.max(), 200); s = sd / np.sqrt(m)
            ax.plot(x, np.exp(-(x - mu) ** 2 / (2 * s * s)) / (s * np.sqrt(2 * np.pi)), color=TINTA, lw=1.6)
        ax.set_title(f"n = {m}"); ax.set_xlabel(r"$\bar R_n$")
    fig.suptitle("Teorema del Límite Central: medias de n clientes vs N(μ, σ²/n)", fontweight="bold", fontsize=11, color=TINTA)
    _guardar(fig, ruta)


def monte_carlo(res, ruta):
    fig, ax = plt.subplots(figsize=(6, 3.2))
    mc = res["mc"]
    ax.loglog(mc[:, 0], mc[:, 1], "o-", color=COL[0], lw=2, ms=6, label="Error L1 medio")
    ref = mc[0, 1] * np.sqrt(mc[0, 0] / mc[:, 0])
    ax.loglog(mc[:, 0], ref, "--", color=TINTA2, lw=1.2, label=r"Referencia $\propto N^{-1/2}$")
    ax.set_xlabel("Clientes simulados N"); ax.set_ylabel(r"$\|\hat\pi-\pi^{(24)}\|_1$")
    ax.set_title(f"Convergencia Monte Carlo (pendiente = {res['mc_pendiente']:.2f})"); ax.legend(fontsize=8)
    _guardar(fig, ruta)


def fda(res, ruta):
    fig, axs = plt.subplots(1, 2, figsize=(8.5, 3.0))
    x, F = res["FDA_R"]
    xs = np.concatenate([[-2], x, [18]]); Fs = np.concatenate([[0], F, [1]])
    axs[0].step(xs, Fs, where="post", color=COL[0], lw=2)
    axs[0].plot(x, F, "o", color=COL[0], ms=6)
    axs[0].set_title("FDA discreta del ingreso R"); axs[0].set_xlabel("USD/mes"); axs[0].set_ylabel(r"$F_R(r)$")
    H = res["H_muestra"]; g = np.linspace(0, 10, 300)
    from .variables import fda_empirica
    axs[1].plot(g, fda_empirica(H, g), color=COL[2], lw=2.4, label="Empírica (simulación)")
    axs[1].plot(g, res["Fmix"](g), "--", color=TINTA, lw=1.4, label="Teórica (mezcla exponencial)")
    axs[1].set_title(f"FDA continua de horas diarias H (KS = {res['H_ks']:.3f})"); axs[1].set_xlabel("horas/día")
    axs[1].legend(fontsize=8)
    _guardar(fig, ruta)


def sensibilidad(res, ruta):
    fig, ax = plt.subplots(figsize=(6, 3.0))
    s = res["sens_churn"]
    ax.plot(s[:, 0] * 100, s[:, 2], "o-", color=COL[1], lw=2, ms=6)
    for c, _, e in s:
        ax.annotate(f"{e:.2f}", (c * 100, e), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xlabel("Probabilidad mensual Premium → Inactivo (%)"); ax.set_ylabel(r"$E_\pi[R]$ USD/mes")
    ax.set_title("Sensibilidad del ingreso esperado a la baja de Premium")
    _guardar(fig, ruta)


def generar_todos(res, carpeta):
    import os
    os.makedirs(carpeta, exist_ok=True)
    for nombre, f in [("01_evolucion", evolucion), ("02_iniciales", iniciales), ("03_lgn", lgn),
                      ("04_tlc", tlc), ("05_montecarlo", monte_carlo), ("06_fda", fda),
                      ("07_sensibilidad", sensibilidad)]:
        f(res, os.path.join(carpeta, nombre + ".png"))
