# Laboratorio Markov Streaming

Aplicación de escritorio (**Tkinter/ttk + matplotlib**) sobre el paquete
`markov_streaming` del cuaderno **Colab_Markov_Streaming_v7_menu**.

Caso: *Variables Aleatorias y Procesos de Markov* — plataforma de streaming  
Maestría en Ciencia de Datos e IA, UASD.

> No usa Streamlit: la UI es de escritorio. Si en el mismo `.venv` tienes
> Streamlit de otro proyecto, `requirements.txt` fija Pillow `<13` para
> evitar el conflicto con `reportlab`.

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
markov_streaming/          # Núcleo de cálculo del Colab
app/                       # Interfaz de escritorio (MVC)
  modelo/
    servicios/             # markov, variables, montecarlo, megastat,
                           # simulaciones, exportacion, informe (PDF)…
  vista/
    pestanas/              # Solo presentación
    figuras.py             # Gráficas matplotlib (grafo P, animación…)
  controlador/             # Eventos → modelo → vista (hilos si hace falta)
tests/                     # Propiedades, ejes, GUI, megastat, informe, grafo…
docs/                      # Cuaderno, guía didáctica y enunciado PDF
scripts/                   # run_windows.bat / run_unix.sh / build_windows.bat
```

### Capas MVC

| Capa | Responsabilidad |
|---|---|
| **Modelo** | Parámetros compartidos (`EstadoApp`) y servicios sobre `markov_streaming` |
| **Vista** | Widgets Tkinter, paneles «Paso a paso» y figuras embebidas |
| **Controlador** | Lee la vista, invoca el modelo, actualiza la vista; hilos para sims largas |

### Material académico en `docs/`

| Archivo | Contenido |
|---|---|
| `Colab_Markov_Streaming_v7_menu.ipynb` | Cuaderno fuente del paquete |
| `Guia_Didactica_Streaming.docx` | Guía paso a paso para la exposición |
| `PROYECTO_1_FINAL_PARA_PRESENTAR.pdf` | Enunciado del Proyecto Final 1 |
| `README_paquete.md` | README original del repositorio modular |

## Instalación

### Windows (recomendado)

1. Instale [Python 3.10+](https://www.python.org/downloads/) y marque  
   **Add python.exe to PATH** y **tcl/tk and IDLE**.
2. En la carpeta del repo, doble clic en `scripts\run_windows.bat`  
   (instala dependencias si faltan y abre la GUI).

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
(incluye `openpyxl`, `reportlab` y el pin de `pillow`). La app **arranca** aunque
falte `reportlab`; solo fallará al pulsar «Informe ejecutivo (PDF)».

## Ejecutar

```bash
python -m app.main
# o
python -m app
```

- **Windows:** `scripts\run_windows.bat` (usa `py -3` si está disponible)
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

Incluye caso base, ejes, MegaStat, simulaciones/informe PDF, grafo P y
marcadores de gráficas.

## Empaquetar .exe (PyInstaller)

Un solo ejecutable (`--onefile`): no genera la carpeta `_internal` junto al
`.exe`. En Windows:

```bat
scripts\build_windows.bat
```

O a mano desde la raíz del repo:

```bat
pip install pyinstaller
pyinstaller --noconfirm --windowed --onefile --name MarkovStreaming ^
  --add-data "markov_streaming;markov_streaming" ^
  --hidden-import=app ^
  --collect-submodules=app ^
  app\main.py
```

El resultado queda en `dist\MarkovStreaming.exe`. En Linux/macOS el
separador de `--add-data` es `:` en lugar de `;`.

## Pestañas de la app

1. **Configuración** — P 4×4, ingresos, π(0), semilla, N; Validar / Normalizar /
   Restaurar / **Aplicar y recalcular**; exports MegaStat, datos e informe  
2. **Calculadora Markov** — P^t, π(t), regularidad, π, \|λ₂\|, mezcla, retornos;
   pestañas Evolución, Indep. del inicio y **Grafo P** (digrafo ponderado;
   nodos ∝ π(t), aristas ∝ P_ij; **Animar paseo** con token suave)  
3. **Variables discretas** — PMF, E/Var, Y=aR+b, conjunta, ρ; **Eje 8 · Geométrica**  
4. **Variable continua** — H ~ Exp por plan (activos), FDA, KS  
5. **Monte Carlo** — cohorte N×T, error ∝ 1/√N; exports datos / informe  
6. **LGN y TLC** — trayectoria eriódica + histograma de medias  
7. **Campaña upgrade** — one-shot, ganancia vs horizonte, break-even  

Cada pestaña tiene panel **Paso a paso**, export **PNG** y **CSV**.  
Las simulaciones largas usan `threading` para no congelar la ventana.

**Cuándo se redibujan las gráficas:** solo al pulsar el botón de la pestaña
(**Calcular**, **Simular**, **Animar paseo**) o **Aplicar y recalcular** en
Configuración — no al tipeo en vivo. Tras Calcular, los marcadores (línea en
`t`, tamaños de nodo, etc.) reflejan ese resultado.

## Exportaciones

En **1. Configuración** y **5. Monte Carlo**:

| Botón | Formato | Contenido |
|---|---|---|
| MegaStat (Excel) | `.xlsx` | Descriptiva, PMF, muestra, correlación, Markov, campaña |
| Datos simulación (Excel) | `.xlsx` | KPIs, frecuencias MC, error vs N, PMF/FDA, muestra R, trayectoria, campaña |
| Informe ejecutivo (PDF) | `.pdf` | Resumen estilizado, tablas, gráficas y recomendación de campaña |

### MegaStat (Excel)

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
