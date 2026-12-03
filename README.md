# Laboratorio Markov Streaming

Aplicación de escritorio (Tkinter/ttk + matplotlib) para el caso universitario
**«Variables Aleatorias y Procesos de Markov»** aplicado a una plataforma de
streaming (Maestría en Ciencia de Datos e IA, UASD).

Con los valores por defecto (semilla **2026**) reproduce las cifras del enunciado:

| Magnitud | Valor |
|---|---|
| π estacionaria | ≈ [0.174, 0.215, 0.317, 0.293] |
| E[R], σ | 9.47, 5.61 |
| Tiempo de mezcla (ε=0.01) | 16 meses |
| \|λ₂\|, ρ | 0.752, 0.749 |
| KS (mezcla exponencial) | ≈ 0.0087 |
| Campaña G(1), G(12) | −0.63, +1.80 USD |

## Estructura

```
app/                  # Interfaz Tkinter (7 pestañas)
markov_streaming/     # Núcleo de cálculo (reutilizado del cuaderno)
tests/test_app.py     # Pytest del caso base
requirements.txt
```

## Instalación (Windows / macOS / Linux)

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

En Linux puede hacer falta el binding de Tk:

```bash
# Debian/Ubuntu
sudo apt-get install python3-tk
```

## Ejecutar la aplicación

Desde la raíz del proyecto:

```bash
python -m app.main
```

## Pruebas

```bash
pytest -q
```

## Generar un ejecutable con PyInstaller

```bash
pip install pyinstaller
pyinstaller --noconfirm --windowed --name MarkovStreaming ^
  --add-data "markov_streaming;markov_streaming" ^
  -m app.main
```

En macOS/Linux use `:` como separador de `--add-data` y el módulo de entrada:

```bash
pyinstaller --noconfirm --windowed --name MarkovStreaming \
  --add-data "markov_streaming:markov_streaming" \
  app/main.py
```

El binario queda en `dist/MarkovStreaming/`.

## Pestañas

1. **Configuración** — editar P, ingresos, π(0), semilla y N; validar / normalizar / restaurar.
2. **Calculadora Markov** — P^t, π(t), regularidad, π estacionaria, autovalores, mezcla, retornos.
3. **Variables discretas** — PMF, E[R], Var, FDA, Y=aR+b, conjunta, ρ, independencia.
4. **Variable continua** — horas H ~ mezcla exponencial, histograma/FDA, KS.
5. **Monte Carlo** — N clientes × T meses; error vs N (1/√N).
6. **LGN y TLC** — promedio acumulado → E[R]; histograma de medias con N(μ,σ²/n).
7. **Campaña upgrade** — ganancia neta one-shot vs horizonte y break-even.

Cada pestaña incluye panel **Paso a paso**, exportación **PNG** y **CSV**.
Las simulaciones largas corren en un hilo (`threading`) para no congelar la UI.
