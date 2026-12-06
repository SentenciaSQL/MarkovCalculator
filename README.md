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

### Windows (recomendado)

1. Instale [Python 3.10+](https://www.python.org/downloads/) y marque  
   **Add python.exe to PATH** y **tcl/tk and IDLE**.
2. En la carpeta del repo, doble clic en `scripts\run_windows.bat`  
   (instala dependencias si faltan y abre la GUI).

Desde CMD / PowerShell:

```bat
cd ruta\a\MarkovCalculator
py -3 -m pip install -r requirements.txt
py -3 -m app.main
```

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Linux (obligatorio para la GUI): sudo apt-get install python3-tk
python -m app.main
```

Tras actualizar el repo, vuelva a ejecutar `pip install -r requirements.txt`
(incluye `reportlab` para el informe ejecutivo PDF). La app arranca aunque
falte `reportlab`; solo fallará al pulsar «Informe ejecutivo (PDF)».

## Ejecutar

```bash
python -m app.main
# o
python -m app
```

Accesos directos:

- **Windows:** doble clic en `scripts\run_windows.bat` (usa `py -3` si está disponible)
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
2. Calculadora Markov — P^t, π(t), regularidad, π, \|λ₂\|, mezcla, retornos; pestaña **Grafo P** (digrafo: aristas ∝ P_ij, nodos ∝ π(t), animación de paseo)  
3. Variables discretas — PMF, E/Var, Y=aR+b, conjunta, ρ; pestaña **Eje 8 · Geométrica** (meses seguidos en un plan, T~Geom)  
4. Variable continua — H ~ Exp por plan (activos), FDA, KS  
5. Monte Carlo — cohorte N×T y error ∝ 1/√N  
6. LGN y TLC — trayectoria eriódica + histograma de medias  
7. Campaña upgrade — one-shot, ganancia vs horizonte, break-even  

Cada pestaña tiene panel **Paso a paso**, export **PNG** y **CSV**.  
Las simulaciones largas usan `threading` para no congelar la ventana.

**Gráficas dinámicas:** al cambiar `t`, `T`, `N`, sliders (`n`, horizonte), `a`/`b` o
la matriz (vía **Aplicar**), las figuras se recalculan solos (debounce). Los
marcadores visuales (línea en `t`, tamaño de nodos ∝ π(t), grosor ∝ P_ij, N
actual, horizonte de campaña) reflejan el parámetro vigente.

## Exportaciones

En **1. Configuración** (y también en **5. Monte Carlo**) hay tres salidas:

| Botón | Formato | Contenido |
|---|---|---|
| MegaStat (Excel) | `.xlsx` | Reporte estilo MegaStat (descriptiva, PMF, muestra, correlación, Markov, campaña) |
| Datos simulación (Excel) | `.xlsx` | Suite MC: KPIs, frecuencias, error vs N, PMF/FDA, muestra R, trayectoria, campaña |
| Informe ejecutivo (PDF) | `.pdf` | Documento estilizado con resumen, tablas, gráficas y recomendación de campaña |

### MegaStat (Excel)

Hojas: Portada, Descriptive Statistics, Frequency Distribution, Sample Data,
Correlation, Markov Summary, Campaign Analysis.

```python
from app.modelo.servicios.megastat import generar_megastat
from markov_streaming import config as cfg

generar_megastat(
    "MegaStat_Markov_Streaming.xlsx",
    P=cfg.P, ingresos=cfg.INGRESO, pi0=cfg.PI0,
    estados=cfg.ESTADOS, semilla=2026,
)
```

### Datos de simulación + informe ejecutivo

```python
from app.modelo.servicios.simulaciones import ejecutar_simulaciones
from app.modelo.servicios.exportacion import exportar_datos_simulacion
from app.modelo.servicios.informe import generar_informe_ejecutivo
from markov_streaming import config as cfg

res = ejecutar_simulaciones(
    P=cfg.P, ingresos=cfg.INGRESO, pi0=cfg.PI0,
    estados=cfg.ESTADOS, semilla=2026, N=2000, T=24,
)
exportar_datos_simulacion("Datos_Simulacion_Markov.xlsx", resultado=res)
generar_informe_ejecutivo("Informe_Ejecutivo_Markov_Streaming.pdf", resultado=res)
```
