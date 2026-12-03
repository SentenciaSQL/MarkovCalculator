"""
config.py — Parámetros del caso base de streaming.
Eje temático 13 (cadenas de Markov) y 20 (aplicación de negocio).
"""

from __future__ import annotations

import numpy as np

# Eje 13: espacio de estados de la cadena de Markov del suscriptor
ESTADOS: tuple[str, ...] = ("Inactivo", "Básico", "Estándar", "Premium")

# Eje 5–7: variable aleatoria discreta R = ingreso mensual (USD) por estado
INGRESOS: np.ndarray = np.array([0.0, 6.0, 11.0, 16.0], dtype=float)

# Matriz de transición P (filas = origen, columnas = destino)
P_BASE: np.ndarray = np.array(
    [
        [0.70, 0.20, 0.08, 0.02],
        [0.10, 0.65, 0.20, 0.05],
        [0.06, 0.10, 0.70, 0.14],
        [0.04, 0.03, 0.13, 0.80],
    ],
    dtype=float,
)

# Distribución inicial: cliente en plan Básico
PI0_BASE: np.ndarray = np.array([0.0, 1.0, 0.0, 0.0], dtype=float)

SEMILLA: int = 2026
N_BASE: int = 5000
EPSILON_MEZCLA: float = 0.01

# Campaña de upgrade (one-shot sobre la fila Básico)
COSTOS_CAMPANA: float = 1.50
FILA_CAMPANA: np.ndarray = np.array([0.08, 0.55, 0.29, 0.08], dtype=float)

# Eje 12: horas diarias H | plan ~ Exponencial(media)
# Medias (horas/día) para Inactivo, Básico, Estándar, Premium
MEDIAS_HORAS: np.ndarray = np.array([1.0, 2.0, 3.0, 4.0], dtype=float)

# Tamaño muestral por defecto para la prueba KS de la mezcla exponencial
# Con semilla 2026 produce KS ≈ 0.0087
N_HORAS: int = 7800
