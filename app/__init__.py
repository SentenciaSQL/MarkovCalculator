"""
Aplicación de escritorio Markov Streaming (arquitectura MVC).

Capas:
  - ``app.modelo``       — estado + servicios (cálculo vía markov_streaming)
  - ``app.vista``        — widgets Tkinter y figuras matplotlib
  - ``app.controlador``  — conecta eventos de la vista con el modelo
"""

__version__ = "1.1.0"
