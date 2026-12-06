"""Servicio Markov — Ejes 18–20. Usa ``markov_streaming`` sin UI."""

from __future__ import annotations

from typing import Any, Dict, Sequence

import numpy as np

from markov_streaming.algebra import matpow
from markov_streaming.markov import (
    distribucion,
    es_regular,
    estacionaria_espectral,
    estacionaria_sistema,
    tiempo_mezcla,
    trayectoria_distribucion,
)


def analizar(P: np.ndarray, pi0: np.ndarray, t: int, estados: Sequence[str]) -> Dict[str, Any]:
    """Calcula P^t, π(t), estacionaria, espectro, mezcla y trayectorias."""
    if t < 0:
        raise ValueError("t debe ser un entero ≥ 0.")
    Pt = matpow(P, t)
    pi_t = distribucion(pi0, P, t)
    pi = estacionaria_sistema(P)
    pi_e, autos = estacionaria_espectral(P)
    lam2 = float(autos[1])
    tmix = tiempo_mezcla(P, pi, 0.01)
    regular, k = es_regular(P)
    retornos = 1.0 / pi
    horizonte = max(t, 40)
    traj = trayectoria_distribucion(pi0, P, horizonte)
    iniciales = {
        "Todo Inactivo": trayectoria_distribucion(np.array([1.0, 0, 0, 0]), P, horizonte),
        "Todo Básico": trayectoria_distribucion(np.array([0, 1.0, 0, 0]), P, horizonte),
        "Todo Premium": trayectoria_distribucion(np.array([0, 0, 0, 1.0]), P, horizonte),
        "Uniforme": trayectoria_distribucion(np.full(4, 0.25), P, horizonte),
    }
    texto = "\n".join(
        [
            f"=== P^{t} ===",
            np.array2string(Pt, precision=4, suppress_small=True),
            "",
            f"π({t}) = [" + ", ".join(f"{x:.4f}" for x in pi_t) + "]",
            f"Regular: {regular}, k={k}",
            "π (sistema): [" + ", ".join(f"{x:.4f}" for x in pi) + "]",
            "π (autovector): [" + ", ".join(f"{x:.4f}" for x in pi_e) + "]",
            f"max |π_s − π_e| = {np.max(np.abs(pi - pi_e)):.2e}",
            f"|λ₂| = {lam2:.3f} · mezcla (ε=0.01) = {tmix} meses",
            "1/π_i = [" + ", ".join(f"{x:.3f}" for x in retornos) + "]",
        ]
    )
    paso = "\n".join(
        [
            "Eje 19: π(t) = π(0) P^t",
            f"π(0)=[{', '.join(f'{x:.3f}' for x in pi0)}]",
            f"π({t})=[{', '.join(f'{x:.4f}' for x in pi_t)}]",
            "Eje 20: π(P−I)=0, ∑π=1  →  π≈[" + ", ".join(f"{x:.3f}" for x in pi) + "]",
            f"|λ₂|={lam2:.3f} ⇒ mezcla≈{tmix} meses (ε=0.01)",
            "m_i=1/π_i = [" + ", ".join(f"{x:.2f}" for x in retornos) + "]",
        ]
    )
    csv = [
        {"concepto": "pi", **{estados[i]: float(pi[i]) for i in range(4)}},
        {"concepto": f"pi_{t}", **{estados[i]: float(pi_t[i]) for i in range(4)}},
        {"concepto": "lambda2", "valor": lam2},
        {"concepto": "tiempo_mezcla", "valor": tmix},
    ]
    return {
        "t": t,
        "pi": pi,
        "pi_t": pi_t,
        "traj": traj,
        "iniciales": iniciales,
        "P": np.asarray(P, float),
        "estados": list(estados),
        "texto": texto,
        "paso": paso
        + "\nGrafo P: aristas ∝ P_ij (Aplicar en Configuración); "
        + f"nodos ∝ π({t}) (cambian con t / Calcular). Use «Animar paseo».",
        "csv": csv,
    }
