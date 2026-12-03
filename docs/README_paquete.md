# markov_streaming · Proyecto Final 1 (caso streaming, datos simulados)

Modelado estocástico de clientes entre los planes Inactivo, Básico, Estándar y Premium con
variables aleatorias y cadenas de Markov. Grupo Overfitting · Maestría en Ciencias de Datos e IA, UASD.

## Estructura
```
markov_streaming/
  config.py      supuestos del caso: P, ingresos, horas, semilla 2026     Ejes 1, 13, 17-18
  algebra.py     producto matricial por definición, P^t, validadores    Ejes 14-17
  markov.py      pi(t), regularidad, estacionaria, simulación, MLE de P  Ejes 18-20
  variables.py   PMF, E, Var, FDA, conjunta, independencia, g(X), continuas  Ejes 1-10
  asintotica.py  LGN, TLC y error Monte Carlo                           Ejes 11-13
  ejes.py        evidencia complementaria y matriz de trazabilidad      Ejes 1-20
  analisis.py    orquesta el experimento completo
  graficos.py    las 7 figuras del artículo y la presentación
  cli.py         línea de comandos
tests/
  test_propiedades.py   17 pruebas de propiedades estocásticas
  test_ejes.py          14 pruebas de la evidencia de los ejes
```

## Uso
```bash
pip install numpy pandas matplotlib pytest
python -m markov_streaming resumen                         # resultados en consola
python -m markov_streaming todo -o resultados              # + figuras y resultados.json
python -m markov_streaming distribucion --t 6 --pi0 0 0 0 1
python -m markov_streaming ejes                            # evidencia de los 20 ejes
python -m pytest -q                                        # 31 pruebas
```
Reproducible: generador PCG64 de NumPy con semilla 2026 (`--semilla` para cambiarla).
