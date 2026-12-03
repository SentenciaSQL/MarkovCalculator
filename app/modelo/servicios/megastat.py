"""
Generación de un libro Excel estilo MegaStat a partir del caso streaming.

MegaStat (add-in de Excel) produce hojas de estadística descriptiva,
distribuciones de frecuencia, etc. Aquí se replica ese formato de reporte
con los datos del laboratorio Markov (Ejes 1–13 y 18–20).
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence, Union

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from markov_streaming.markov import (
    distribucion,
    estacionaria_sistema,
    simular_cohorte,
    tiempo_mezcla,
    trayectoria_distribucion,
)
from markov_streaming.variables import (
    covarianza,
    conjunta_transicion,
    esperanza,
    fda_discreta,
    varianza,
)
from app.modelo.servicios.campana import ventaja_horizonte


PathLike = Union[str, Path]

_HEADER = Font(name="Calibri", bold=True, size=14, color="1F4E79")
_SUB = Font(name="Calibri", bold=True, size=11)
_BODY = Font(name="Calibri", size=10)
_FILL = PatternFill("solid", fgColor="D6EAF8")
_FILL_ALT = PatternFill("solid", fgColor="F2F3F4")
_THIN = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)


def _autosize(ws) -> None:
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        width = max((len(str(c.value)) if c.value is not None else 0) for c in col)
        ws.column_dimensions[letter].width = min(max(width + 2, 12), 42)


def _title(ws, row: int, text: str) -> None:
    cell = ws.cell(row, 1, text)
    cell.font = _HEADER


def _kv(ws, row: int, key: str, value) -> int:
    a = ws.cell(row, 1, key)
    a.font = _SUB
    a.fill = _FILL
    b = ws.cell(row, 2, value)
    b.font = _BODY
    a.border = b.border = _THIN
    return row + 1


def _table(ws, row: int, headers: Sequence[str], rows: Sequence[Sequence[object]]) -> int:
    for j, h in enumerate(headers, 1):
        c = ws.cell(row, j, h)
        c.font = _SUB
        c.fill = _FILL
        c.border = _THIN
        c.alignment = Alignment(horizontal="center")
    row += 1
    for i, data in enumerate(rows):
        for j, v in enumerate(data, 1):
            c = ws.cell(row, j, v)
            c.font = _BODY
            c.border = _THIN
            if i % 2:
                c.fill = _FILL_ALT
        row += 1
    return row + 1


def generar_megastat(
    ruta: PathLike,
    *,
    P: np.ndarray,
    ingresos: np.ndarray,
    pi0: np.ndarray,
    estados: Sequence[str],
    semilla: int = 2026,
    N: int = 5000,
    costo_campana: float = 1.50,
    fila_campana: np.ndarray | None = None,
) -> Path:
    """
    Escribe un ``.xlsx`` estilo MegaStat y devuelve la ruta.

    Hojas:
      1. Portada
      2. Descriptive Statistics (ingreso R bajo π)
      3. Frequency Distribution (PMF / FDA)
      4. Sample Data (simulación de cohorte)
      5. Correlation (R_t, R_t+1)
      6. Markov Summary
      7. Campaign Analysis
    """
    ruta = Path(ruta)
    P = np.asarray(P, float)
    R = np.asarray(ingresos, float)
    pi0 = np.asarray(pi0, float)
    estados = list(estados)
    if fila_campana is None:
        fila_campana = np.array([0.08, 0.55, 0.29, 0.08], float)
    else:
        fila_campana = np.asarray(fila_campana, float)

    pi = estacionaria_sistema(P)
    mu = esperanza(R, pi)
    var = varianza(R, pi)
    sd = var ** 0.5
    vals, F = fda_discreta(R, pi)
    J = conjunta_transicion(pi, P)
    cov = covarianza(J, R, R)
    rho = cov / var if var > 0 else 0.0
    tmix = tiempo_mezcla(P, pi, 0.01)
    traj = trayectoria_distribucion(pi0, P, 24)

    rng = np.random.default_rng(semilla)
    X = simular_cohorte(P, pi0, N, 24, rng)
    muestra_R = R[X[:, -1]]
    # estadísticos muestrales estilo MegaStat
    n = len(muestra_R)
    media_m = float(muestra_R.mean())
    sd_m = float(muestra_R.std(ddof=1))
    var_m = float(muestra_R.var(ddof=1))
    minimo = float(muestra_R.min())
    maximo = float(muestra_R.max())
    q1, mediana, q3 = [float(x) for x in np.percentile(muestra_R, [25, 50, 75])]
    iqr = q3 - q1
    # sesgo / curtosis muestrales
    z = (muestra_R - media_m) / sd_m if sd_m > 0 else muestra_R * 0
    skew = float(np.mean(z ** 3))
    kurt = float(np.mean(z ** 4) - 3)

    g1 = ventaja_horizonte(P, R, fila_campana, costo_campana, 1)
    g12 = ventaja_horizonte(P, R, fila_campana, costo_campana, 12)

    wb = Workbook()

    # --- 1. Portada ---
    ws = wb.active
    ws.title = "Portada"
    _title(ws, 1, "MegaStat · Laboratorio Markov Streaming")
    ws.cell(2, 1, "Reporte estadístico estilo MegaStat (UASD · Ciencia de Datos e IA)").font = _BODY
    r = 4
    r = _kv(ws, r, "Semilla", semilla)
    r = _kv(ws, r, "N (muestra simulada)", N)
    r = _kv(ws, r, "Estados", ", ".join(estados))
    r = _kv(ws, r, "Ingresos USD/mes", ", ".join(str(int(x)) for x in R))
    r = _kv(ws, r, "π(0)", "[" + ", ".join(f"{x:.3f}" for x in pi0) + "]")
    r = _kv(ws, r, "Nota", "Los cálculos usan markov_streaming (mismo núcleo del Colab).")
    _autosize(ws)

    # --- 2. Descriptive Statistics ---
    ws = wb.create_sheet("Descriptive Statistics")
    _title(ws, 1, "MegaStat — Descriptive Statistics")
    ws.cell(2, 1, "Variable: ingreso mensual R bajo distribución estacionaria π").font = _BODY
    r = 4
    teoricos = [
        ("count (estados)", len(R)),
        ("mean E[R]", round(mu, 6)),
        ("variance", round(var, 6)),
        ("std. dev.", round(sd, 6)),
        ("minimum", float(R.min())),
        ("maximum", float(R.max())),
        ("range", float(R.max() - R.min())),
        ("sum π_i r_i check", round(float(pi @ R), 6)),
    ]
    r = _table(ws, r, ["Statistic (theoretical)", "Value"], teoricos)
    ws.cell(r, 1, "Sample statistics (Monte Carlo, mes T=24)").font = _SUB
    r += 1
    muestrales = [
        ("count", n),
        ("mean", round(media_m, 6)),
        ("sample variance", round(var_m, 6)),
        ("sample std. dev.", round(sd_m, 6)),
        ("minimum", minimo),
        ("1st quartile", q1),
        ("median", mediana),
        ("3rd quartile", q3),
        ("maximum", maximo),
        ("range", maximo - minimo),
        ("interquartile range", round(iqr, 6)),
        ("skewness (m3)", round(skew, 6)),
        ("kurtosis excess (m4-3)", round(kurt, 6)),
        ("std. error mean", round(sd_m / np.sqrt(n), 6)),
    ]
    r = _table(ws, r, ["Statistic (sample)", "Value"], muestrales)
    _autosize(ws)

    # --- 3. Frequency Distribution ---
    ws = wb.create_sheet("Frequency Distribution")
    _title(ws, 1, "MegaStat — Frequency Distribution / PMF")
    ws.cell(2, 1, "Ingreso R (valores posibles) con probabilidades estacionarias").font = _BODY
    filas_freq = []
    # frecuencias empíricas de la muestra
    for v, p, f in zip(R, pi, F):
        conteo = int(np.sum(muestra_R == v))
        filas_freq.append(
            [
                float(v),
                round(float(p), 6),
                round(float(f), 6),
                conteo,
                round(conteo / n, 6),
            ]
        )
    _table(
        ws,
        4,
        ["r (USD)", "p(r)=π", "F(r) teórica", "freq. muestra", "rel. freq."],
        filas_freq,
    )
    _autosize(ws)

    # --- 4. Sample Data ---
    ws = wb.create_sheet("Sample Data")
    _title(ws, 1, "MegaStat — Sample Data (primeros 500 clientes, mes 24)")
    ws.cell(2, 1, f"Semilla={semilla}, N={N}, se listan hasta 500 observaciones de R").font = _BODY
    headers = ["obs", "estado_idx", "estado", "R_USD"]
    rows = []
    limite = min(500, N)
    for i in range(limite):
        idx = int(X[i, -1])
        rows.append([i + 1, idx, estados[idx], float(R[idx])])
    _table(ws, 4, headers, rows)
    _autosize(ws)

    # --- 5. Correlation ---
    ws = wb.create_sheet("Correlation")
    _title(ws, 1, "MegaStat — Correlation / Covariance")
    ws.cell(2, 1, "Ingreso consecutivo bajo régimen estacionario: R_t y R_{t+1}").font = _BODY
    r = 4
    r = _kv(ws, r, "Cov(R_t, R_t+1)", round(cov, 6))
    r = _kv(ws, r, "Var(R)", round(var, 6))
    r = _kv(ws, r, "Pearson ρ", round(rho, 6))
    r += 1
    ws.cell(r, 1, "Matriz conjunta π_i P_ij").font = _SUB
    r += 1
    headers = ["t \\ t+1"] + list(estados)
    joint_rows = [[estados[i]] + [round(float(J[i, j]), 6) for j in range(4)] for i in range(4)]
    r = _table(ws, r, headers, joint_rows)
    _autosize(ws)

    # --- 6. Markov Summary ---
    ws = wb.create_sheet("Markov Summary")
    _title(ws, 1, "MegaStat — Markov Chain Summary")
    r = 3
    r = _kv(ws, r, "π estacionaria", "[" + ", ".join(f"{x:.4f}" for x in pi) + "]")
    r = _kv(ws, r, "E[R]", round(mu, 4))
    r = _kv(ws, r, "σ", round(sd, 4))
    r = _kv(ws, r, "Tiempo de mezcla ε=0.01", tmix)
    r = _kv(ws, r, "π(12)", "[" + ", ".join(f"{x:.4f}" for x in distribucion(pi0, P, 12)) + "]")
    r = _kv(ws, r, "π(24)", "[" + ", ".join(f"{x:.4f}" for x in traj[-1]) + "]")
    r += 1
    ws.cell(r, 1, "Matriz de transición P").font = _SUB
    r += 1
    r = _table(
        ws,
        r,
        ["origen \\ destino"] + estados,
        [[estados[i]] + [round(float(P[i, j]), 4) for j in range(4)] for i in range(4)],
    )
    _autosize(ws)

    # --- 7. Campaign ---
    ws = wb.create_sheet("Campaign Analysis")
    _title(ws, 1, "MegaStat — Campaign / Expected Value Analysis")
    r = 3
    r = _kv(ws, r, "Costo campaña (USD)", costo_campana)
    r = _kv(ws, r, "Fila Básico modificada", "[" + ", ".join(f"{x:.2f}" for x in fila_campana) + "]")
    r = _kv(ws, r, "G(1) ganancia neta", round(g1, 4))
    r = _kv(ws, r, "G(12) ganancia neta", round(g12, 4))
    r += 1
    hs = list(range(1, 13))
    gs = [ventaja_horizonte(P, R, fila_campana, costo_campana, h) for h in hs]
    _table(ws, r, ["Horizonte T (meses)", "Ganancia neta USD"], list(zip(hs, [round(g, 4) for g in gs])))
    _autosize(ws)

    wb.save(ruta)
    return ruta
