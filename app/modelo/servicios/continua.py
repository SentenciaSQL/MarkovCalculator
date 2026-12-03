"""Servicio variable continua H — Ejes 9–10."""

from __future__ import annotations

from typing import Any, Callable, Dict

import numpy as np

from markov_streaming.markov import estacionaria_sistema
from markov_streaming.variables import fda_exponencial, ks_estadistico


def simular(
    P: np.ndarray, medias: np.ndarray, n: int, semilla: int
) -> Dict[str, Any]:
    if n < 100:
        raise ValueError("n≥100")
    if np.any(medias[1:] <= 0):
        raise ValueError("medias de planes activos > 0 (Inactivo puede ser 0)")

    rng = np.random.default_rng(semilla)
    pi = estacionaria_sistema(P)
    planes = rng.choice(len(medias), size=n, p=pi)
    activos = planes > 0
    H = rng.exponential(medias[planes[activos]])
    pa = pi[1:] / pi[1:].sum()
    Fmix: Callable = lambda x: sum(p * fda_exponencial(x, m) for p, m in zip(pa, medias[1:]))
    ks = ks_estadistico(H, Fmix)
    paso = "\n".join(
        [
            "Ejes 9–10: H | plan ~ Exp(media); solo clientes activos (plan>Inactivo).",
            f"Medias = {medias.tolist()}",
            f"Mezcla con pesos π condicionados = {np.round(pa, 3).tolist()}",
            f"KS = sup|F_n−F| = {ks:.4f}  (semilla {semilla})",
        ]
    )
    return {
        "H": H,
        "Fmix": Fmix,
        "ks": ks,
        "n": n,
        "medias": medias,
        "etiqueta": f"n={n} activos={len(H)}  media={H.mean():.3f}h  KS={ks:.4f}",
        "paso": paso,
        "csv": [["KS", ks], ["media_emp", float(H.mean())], ["n", n]],
    }
