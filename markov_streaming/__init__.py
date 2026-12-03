"""
Paquete markov_streaming
========================
Núcleo de cálculo para el caso «Variables Aleatorias y Procesos de Markov»
aplicado a una plataforma de streaming (UASD).

Reutilizable desde el cuaderno de Colab y desde la aplicación de escritorio.
"""

from .config import (
    ESTADOS,
    INGRESOS,
    P_BASE,
    PI0_BASE,
    SEMILLA,
    N_BASE,
    N_HORAS,
    EPSILON_MEZCLA,
    COSTOS_CAMPANA,
    FILA_CAMPANA,
    MEDIAS_HORAS,
)
from .algebra import (
    potencia_matriz,
    validar_matriz_transicion,
    validar_vector_probabilidad,
    normalizar_filas,
)
from .markov import (
    evolucionar,
    es_regular,
    distribucion_estacionaria,
    estacionaria_autovector,
    autovalores_P,
    tiempo_mezcla,
    tiempos_retorno_medios,
)
from .variables import (
    pmf_ingreso,
    esperanza_R,
    varianza_R,
    desviacion_R,
    fda_discreta,
    transformar_lineal,
    conjunta_consecutiva,
    covarianza_consecutiva,
    correlacion_consecutiva,
    prueba_independencia_conjunta,
    ejemplo_cov_cero_dependientes,
)
from .asintotica import (
    simular_trayectorias,
    error_montecarlo_vs_N,
    promedio_acumulado,
    medias_muestrales_tlc,
)
from .analisis import (
    mezclar_horas_exponenciales,
    estadistico_ks_mezcla,
    ganancia_campana,
    horizonte_equilibrio,
)
from .ejes import describir_eje, EJES

__all__ = [
    "ESTADOS",
    "INGRESOS",
    "P_BASE",
    "PI0_BASE",
    "SEMILLA",
    "N_BASE",
    "N_HORAS",
    "EPSILON_MEZCLA",
    "COSTOS_CAMPANA",
    "FILA_CAMPANA",
    "MEDIAS_HORAS",
    "potencia_matriz",
    "validar_matriz_transicion",
    "validar_vector_probabilidad",
    "normalizar_filas",
    "evolucionar",
    "es_regular",
    "distribucion_estacionaria",
    "estacionaria_autovector",
    "autovalores_P",
    "tiempo_mezcla",
    "tiempos_retorno_medios",
    "pmf_ingreso",
    "esperanza_R",
    "varianza_R",
    "desviacion_R",
    "fda_discreta",
    "transformar_lineal",
    "conjunta_consecutiva",
    "covarianza_consecutiva",
    "correlacion_consecutiva",
    "prueba_independencia_conjunta",
    "ejemplo_cov_cero_dependientes",
    "simular_trayectorias",
    "error_montecarlo_vs_N",
    "promedio_acumulado",
    "medias_muestrales_tlc",
    "mezclar_horas_exponenciales",
    "estadistico_ks_mezcla",
    "ganancia_campana",
    "horizonte_equilibrio",
    "describir_eje",
    "EJES",
]

__version__ = "1.0.0"
