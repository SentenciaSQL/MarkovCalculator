# Laboratorio Markov Streaming

Aplicación de escritorio (Tkinter/ttk + matplotlib) sobre el paquete
`markov_streaming` del cuaderno **Colab_Markov_Streaming_v7_menu**.

Caso: *Variables Aleatorias y Procesos de Markov* — plataforma de streaming  
Maestría en Ciencia de Datos e IA, UASD.

## Cifras del caso base (semilla 2026)

| Magnitud | Valor |
|---|---|
| π estacionaria | ≈ [0.174, 0.215, 0.317, 0.293] |
| E[R], σ | 9.47, 5.61 USD/mes |
| Tiempo de mezcla (ε=0.01) | 16 meses |
| \|λ₂\|, ρ | 0.752, 0.749 |
| KS (horas, activos) | ≈ 0.0087 |
| Campaña G(1), G(12) | −0.63, +1.80 USD |

## Estructura

```
markov_streaming/          # Núcleo de cálculo del Colab (sin cambios de API)
app/                       # Interfaz de escritorio en arquitectura MVC
  modelo/                  # Estado + validación + servicios de dominio
    servicios/             # Orquestan markov_streaming (sin UI)
  vista/                   # Widgets Tkinter y figuras matplotlib
    pestanas/              # Solo presentación (leer / mostrar)
  controlador/             # Conecta eventos de la vista con el modelo
tests/                     # test_propiedades + test_ejes + test_app
docs/                      # Cuaderno, guía didáctica y enunciado PDF
scripts/                   # Accesos directos Windows (.bat) y Unix (.sh)
artifacts/                 # Zip listo para entregar / subir a Colab
```

### Capas MVC

| Capa | Responsabilidad |
|---|---|
| **Modelo** | Parámetros compartidos (`EstadoApp`) y servicios que llaman a `markov_streaming` |
| **Vista** | Construcción de widgets, paneles «Paso a paso» y gráficas embebidas |
| **Controlador** | Lee la vista, invoca el modelo, actualiza la vista; hilos para simulaciones largas |

### Material académico en `docs/`

| Archivo | Contenido |
|---|---|
| `Colab_Markov_Streaming_v7_menu.ipynb` | Cuaderno fuente del paquete |
| `Guia_Didactica_Streaming.docx` | Guía paso a paso para la exposición |
| `PROYECTO_1_FINAL_PARA_PRESENTAR.pdf` | Enunciado del Proyecto Final 1 |
| `README_paquete.md` | README original del repositorio modular |

El núcleo reutiliza las funciones del cuaderno (`matmul`/`matpow`,
`distribucion`, `estacionaria_sistema`, `ejecutar`, `ks_estadistico`, etc.).

## Instalación

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
# Linux: sudo apt-get install python3-tk
```

## Ejecutar

```bash
python -m app.main
# o
python -m app
```

Accesos directos:

- Windows: doble clic en `scripts/run_windows.bat`
- macOS/Linux: `bash scripts/run_unix.sh`

CLI del paquete (igual que en el Colab):

```bash
python -m markov_streaming resumen
python -m markov_streaming todo --semilla 2026
python -m markov_streaming ejes
```

## Pruebas

```bash
pytest -q
```

## Empaquetar .exe (PyInstaller)

```bash
pip install pyinstaller
pyinstaller --noconfirm --windowed --name MarkovStreaming \
  --add-data "markov_streaming:markov_streaming" \
  app/main.py
```

En Windows use `;` como separador de `--add-data`.

## Pestañas de la app

1. Configuración — P 4×4, ingresos, π(0), semilla, N; Validar / Normalizar / Restaurar  
2. Calculadora Markov — P^t, π(t), regularidad, π, \|λ₂\|, mezcla, retornos  
3. Variables discretas — PMF, E/Var, Y=aR+b, conjunta, ρ; pestaña **Eje 8 · Geométrica** (meses seguidos en un plan, T~Geom)  
4. Variable continua — H ~ Exp por plan (activos), FDA, KS  
5. Monte Carlo — cohorte N×T y error ∝ 1/√N  
6. LGN y TLC — trayectoria eriódica + histograma de medias  
7. Campaña upgrade — one-shot, ganancia vs horizonte, break-even  

Cada pestaña tiene panel **Paso a paso**, export **PNG** y **CSV**.  
Las simulaciones largas usan `threading` para no congelar la ventana.

## Exportar MegaStat (Excel)

En la pestaña **1. Configuración** pulse **Exportar MegaStat (Excel)**.  
Se genera un `.xlsx` con hojas al estilo MegaStat:

- Portada  
- Descriptive Statistics (E[R], σ, cuartiles de la muestra, etc.)  
- Frequency Distribution (PMF / FDA)  
- Sample Data (simulación)  
- Correlation (ρ entre meses)  
- Markov Summary  
- Campaign Analysis  

También se puede generar por código:

```python
from app.modelo.servicios.megastat import generar_megastat
from markov_streaming import config as cfg

generar_megastat(
    "MegaStat_Markov_Streaming.xlsx",
    P=cfg.P, ingresos=cfg.INGRESO, pi0=cfg.PI0,
    estados=cfg.ESTADOS, semilla=2026,
)
```
