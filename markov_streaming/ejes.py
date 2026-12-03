"""
ejes.py — Mapa de los 20 ejes temáticos del curso.
Sirve para etiquetar paneles «Paso a paso» en la exposición.
"""

from __future__ import annotations

from typing import Dict

EJES: Dict[int, str] = {
    1: "Espacio muestral y eventos",
    2: "Axiomas de probabilidad y vectores de probabilidad",
    3: "Probabilidad condicional",
    4: "Independencia de eventos/variables",
    5: "Variables aleatorias discretas",
    6: "Función de masa de probabilidad (PMF)",
    7: "Esperanza matemática",
    8: "Varianza y desviación típica",
    9: "Transformaciones lineales Y = aR + b",
    10: "Función de distribución acumulada (FDA)",
    11: "Distribuciones conjuntas, covarianza y correlación",
    12: "Variables continuas (exponencial) y bondad de ajuste",
    13: "Cadenas de Markov y matriz de transición",
    14: "Evolución π(t) = π(0) P^t",
    15: "Distribución estacionaria",
    16: "Regularidad, ergodicidad y tiempos de retorno",
    17: "Espectro, |λ₂| y tiempo de mezcla",
    18: "Simulación Monte Carlo",
    19: "Ley de los grandes números y TLC",
    20: "Aplicación de negocio: campaña de upgrade",
}


def describir_eje(n: int) -> str:
    """Devuelve la etiqueta del eje temático n (1–20)."""
    if n not in EJES:
        raise KeyError(f"Eje {n} no definido (válidos: 1–20).")
    return f"Eje {n}: {EJES[n]}"
