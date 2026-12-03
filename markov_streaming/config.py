"""Parámetros del caso de estudio (supuestos calibrados, editables).

Espacio de estados S = {I, B, E, P}:
    I = Inactivo (sin suscripción), B = Básico, E = Estándar, P = Premium.
La unidad de tiempo es un mes. Todos los valores son SUPUESTOS ilustrativos
basados en rangos típicos de la industria; se reemplazan por datos reales
estimando P_ij = n_ij / n_i a partir de un registro de transiciones.
"""
import numpy as np

SEMILLA = 2026                      # reproducibilidad (Eje 13)
ESTADOS = ["Inactivo", "Básico", "Estándar", "Premium"]
CODIGOS = ["I", "B", "E", "P"]

# Matriz de transición mensual P (estocástica por filas)  (Ejes 17-18)
P = np.array([
    [0.70, 0.20, 0.08, 0.02],   # desde Inactivo
    [0.10, 0.65, 0.20, 0.05],   # desde Básico
    [0.06, 0.10, 0.70, 0.14],   # desde Estándar
    [0.04, 0.03, 0.13, 0.80],   # desde Premium
])

# Ingreso mensual por estado, en USD: R = g(X)  (Ejes 1, 7)
INGRESO = np.array([0.0, 6.0, 11.0, 16.0])

# Distribución inicial: cartera nueva, todos los clientes entran en Básico
PI0 = np.array([0.0, 1.0, 0.0, 0.0])

# Horas diarias de visualización ~ Exponencial(media por plan)  (Eje 9)
MEDIA_HORAS = np.array([0.0, 1.2, 1.8, 2.6])

# Campaña de upgrade: costo por cliente Básico contactado (Eje 3a)
COSTO_CAMPANA = 1.50
# Efecto supuesto de la campaña: la fila Básico pasa a ser
P_FILA_B_CAMPANA = np.array([0.08, 0.55, 0.29, 0.08])
