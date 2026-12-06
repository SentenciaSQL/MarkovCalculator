"""
Informe ejecutivo estilizado en PDF (reportlab).

Incluye portada, KPIs, resultados de simulación Monte Carlo, campaña
y figuras matplotlib embebidas. Pensado para entrega / presentación.
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Sequence, Union

import numpy as np
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from matplotlib.figure import Figure

from app.modelo.servicios.simulaciones import ResultadoSimulaciones, ejecutar_simulaciones
from markov_streaming.markov import trayectoria_distribucion


PathLike = Union[str, Path]

_COL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
_TINTA2 = "#5b6170"


def _fig_evolucion(traj: np.ndarray, pi: np.ndarray, estados: Sequence[str]) -> Figure:
    fig = Figure(figsize=(7, 3.4), dpi=120)
    ax = fig.add_subplot(111)
    t = np.arange(len(traj))
    for k, nombre in enumerate(estados):
        ax.plot(t, traj[:, k], color=_COL[k], lw=2, label=f"{nombre} (π={pi[k]:.3f})")
        ax.axhline(pi[k], color=_COL[k], lw=1, ls=":")
    ax.set_xlabel("Mes t")
    ax.set_ylabel(r"$\pi_i^{(t)}$")
    ax.set_title(r"Evolución de $\pi^{(t)}=\pi^{(0)}P^t$")
    ax.legend(ncol=2, fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def _fig_mc_barras(freq: np.ndarray, pi_t: np.ndarray, estados: Sequence[str]) -> Figure:
    fig = Figure(figsize=(6.5, 3.4), dpi=120)
    ax = fig.add_subplot(111)
    x = np.arange(len(estados))
    w = 0.35
    ax.bar(x - w / 2, freq, w, label="Simulado", color=_COL[0])
    ax.bar(x + w / 2, pi_t, w, label="π(T) exacta", color=_COL[1])
    ax.set_xticks(x)
    ax.set_xticklabels(list(estados))
    ax.set_title("Monte Carlo vs π(T)")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def _fig_error_loglog(mc: np.ndarray) -> Figure:
    fig = Figure(figsize=(6, 3.2), dpi=120)
    ax = fig.add_subplot(111)
    ax.loglog(mc[:, 0], mc[:, 1], "o-", color=_COL[0], lw=2, label="Error L1 medio")
    ref = mc[0, 1] * np.sqrt(mc[0, 0] / mc[:, 0])
    ax.loglog(mc[:, 0], ref, "--", color=_TINTA2, lw=1.2, label=r"∝ 1/√N")
    ax.set_xlabel("N clientes")
    ax.set_ylabel(r"$\|\hat\pi-\pi\|_1$")
    ax.set_title("Convergencia Monte Carlo")
    ax.legend(fontsize=8)
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    return fig

# Paleta académica (azul petróleo / coral — evita púrpura genérico)
AZUL = colors.HexColor("#1B3A4B")
AZUL_CLARO = colors.HexColor("#2E6B8A")
ACENTO = colors.HexColor("#C45C26")
FONDO = colors.HexColor("#F4F7F9")
FONDO_KPI = colors.HexColor("#E8F1F5")
LINEA = colors.HexColor("#B8C9D4")
TEXTO = colors.HexColor("#1F2430")
MUTED = colors.HexColor("#5B6170")
BLANCO = colors.white
VERDE = colors.HexColor("#1B7A4E")
ROJO = colors.HexColor("#A33B2B")


def _styles():
    base = getSampleStyleSheet()
    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=BLANCO,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#D6E4EC"),
            alignment=TA_CENTER,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=AZUL,
            spaceBefore=14,
            spaceAfter=8,
            borderPadding=3,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=AZUL_CLARO,
            spaceBefore=10,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=TEXTO,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=TEXTO,
            leftIndent=10,
            spaceAfter=3,
        ),
        "kpi_label": ParagraphStyle(
            "kpi_label",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
        "kpi_value": ParagraphStyle(
            "kpi_value",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=14,
            textColor=AZUL,
            alignment=TA_CENTER,
        ),
        "footer": ParagraphStyle(
            "footer",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=8,
            leading=10,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceBefore=2,
            spaceAfter=8,
        ),
        "reco": ParagraphStyle(
            "reco",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            textColor=AZUL,
            alignment=TA_LEFT,
        ),
    }
    return styles


def _fig_to_image(fig, width_cm: float = 16.0) -> Image:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=140, bbox_inches="tight", facecolor="white")
    buf.seek(0)
    try:
        import matplotlib.pyplot as plt

        plt.close(fig)
    except Exception:
        pass
    img = Image(buf)
    aspect = img.imageHeight / float(img.imageWidth)
    img.drawWidth = width_cm * cm
    img.drawHeight = width_cm * cm * aspect
    return img


def _kpi_cards(pares: Sequence[tuple[str, str]], styles) -> Table:
    celdas = []
    for label, value in pares:
        inner = Table(
            [
                [Paragraph(label, styles["kpi_label"])],
                [Paragraph(value, styles["kpi_value"])],
            ],
            colWidths=[3.6 * cm],
        )
        inner.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), FONDO_KPI),
                    ("BOX", (0, 0), (-1, -1), 0.6, LINEA),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )
        celdas.append(inner)
    # Filas de hasta 4 KPIs
    filas = []
    for i in range(0, len(celdas), 4):
        fila = celdas[i : i + 4]
        while len(fila) < 4:
            fila.append("")
        filas.append(fila)
    t = Table(filas, colWidths=[4.2 * cm] * 4)
    t.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return t


def _tabla_datos(headers: Sequence[str], rows: Sequence[Sequence[object]], col_widths=None) -> Table:
    data = [list(headers)] + [list(r) for r in rows]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, 0), BLANCO),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, LINEA),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BLANCO, FONDO]),
    ]
    t.setStyle(TableStyle(style_cmds))
    return t


def _banner_portada(styles, fecha: str) -> Table:
    contenido = Table(
        [
            [Paragraph("LABORATORIO MARKOV STREAMING", styles["cover_sub"])],
            [Paragraph("Informe Ejecutivo", styles["cover_title"])],
            [
                Paragraph(
                    "Variables Aleatorias y Procesos de Markov · "
                    "Maestría en Ciencia de Datos e IA · UASD",
                    styles["cover_sub"],
                )
            ],
            [Paragraph(fecha, styles["cover_sub"])],
        ],
        colWidths=[17 * cm],
    )
    contenido.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), AZUL),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, 0), 16),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 16),
                ("TOPPADDING", (0, 1), (-1, -2), 4),
                ("BOTTOMPADDING", (0, 1), (-1, -2), 4),
            ]
        )
    )
    # Barra de acento inferior
    wrap = Table([[contenido], [""]], colWidths=[17 * cm], rowHeights=[None, 4 * mm])
    wrap.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 1), (-1, 1), ACENTO),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return wrap


def _caja_recomendacion(texto: str, styles, positivo: bool) -> Table:
    color = VERDE if positivo else ACENTO
    inner = Paragraph(f"<b>Recomendación.</b> {texto}", styles["reco"])
    t = Table([[inner]], colWidths=[17 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), FONDO_KPI),
                ("BOX", (0, 0), (-1, -1), 1.2, color),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return t


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINEA)
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.0 * cm, "Markov Streaming · Informe ejecutivo")
    canvas.drawRightString(A4[0] - 2 * cm, 1.0 * cm, f"Página {doc.page}")
    canvas.restoreState()


def generar_informe_ejecutivo(
    ruta: PathLike,
    resultado: ResultadoSimulaciones | None = None,
    **kwargs,
) -> Path:
    """
    Genera un PDF de informe ejecutivo y devuelve la ruta.

    Si no se pasa ``resultado``, ejecuta ``ejecutar_simulaciones(**kwargs)``.
    """
    ruta = Path(ruta)
    if resultado is None:
        resultado = ejecutar_simulaciones(**kwargs)

    styles = _styles()
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    doc = SimpleDocTemplate(
        str(ruta),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.6 * cm,
        bottomMargin=2.2 * cm,
        title="Informe Ejecutivo — Markov Streaming",
        author="Laboratorio Markov Streaming",
    )

    story = []
    story.append(_banner_portada(styles, fecha))
    story.append(Spacer(1, 10 * mm))

    # --- Resumen ejecutivo ---
    story.append(Paragraph("1. Resumen ejecutivo", styles["h1"]))
    story.append(
        Paragraph(
            "Este informe consolida los resultados del modelo de cadena de Markov "
            "para la plataforma de streaming (estados Inactivo, Básico, Estándar y Premium), "
            "incluyendo KPIs teóricos, una simulación Monte Carlo reproducible y el análisis "
            "de la campaña de upgrade one-shot.",
            styles["body"],
        )
    )
    for linea in resultado.resumen_ejecutivo():
        story.append(Paragraph(f"• {linea}", styles["bullet"]))

    story.append(Spacer(1, 4 * mm))
    story.append(
        _kpi_cards(
            [
                ("E[R] estacionario", f"{resultado.mu:.2f} USD"),
                ("σ(R)", f"{resultado.sigma:.2f}"),
                ("Mezcla ε=0.01", f"{resultado.tmix} meses"),
                ("|λ₂|", f"{resultado.lam2:.3f}"),
                ("Error L1 (MC)", f"{resultado.error_l1:.4f}"),
                ("ρ (R_t, R_t+1)", f"{resultado.rho:.3f}"),
                ("G(1) campaña", f"{resultado.g1:.2f} USD"),
                ("G(12) campaña", f"{resultado.g12:.2f} USD"),
            ],
            styles,
        )
    )

    # --- Parámetros ---
    story.append(Paragraph("2. Parámetros del modelo", styles["h1"]))
    story.append(
        Paragraph(
            f"Semilla = <b>{resultado.semilla}</b> · N = <b>{resultado.N}</b> · "
            f"T = <b>{resultado.T}</b> meses · "
            f"π(0) = [{', '.join(f'{x:.3f}' for x in resultado.pi0)}] · "
            f"Ingresos = [{', '.join(f'{int(x)}' for x in resultado.ingresos)}] USD/mes.",
            styles["body"],
        )
    )
    story.append(Paragraph("Matriz de transición P", styles["h2"]))
    filas_p = [
        [resultado.estados[i]] + [f"{resultado.P[i, j]:.3f}" for j in range(4)]
        for i in range(4)
    ]
    story.append(
        _tabla_datos(
            ["origen \\ destino"] + resultado.estados,
            filas_p,
            col_widths=[3.4 * cm] + [3.2 * cm] * 4,
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Distribución estacionaria π", styles["h2"]))
    story.append(
        _tabla_datos(
            resultado.estados,
            [[f"{x:.4f}" for x in resultado.pi]],
            col_widths=[4.0 * cm] * 4,
        )
    )

    # --- Simulación ---
    story.append(Paragraph("3. Simulación Monte Carlo", styles["h1"]))
    story.append(
        Paragraph(
            f"Se simula una cohorte de <b>{resultado.N}</b> clientes durante "
            f"<b>{resultado.T}</b> meses con el generador PCG64 (semilla {resultado.semilla}). "
            "Se compara la frecuencia empírica al mes T con la distribución exacta π(T)=π(0)P^T. "
            "El error medio cae aproximadamente como ∝ 1/√N.",
            styles["body"],
        )
    )
    filas_freq = [
        [
            resultado.estados[i],
            f"{resultado.freq[i]:.4f}",
            f"{resultado.pi_t[i]:.4f}",
            f"{resultado.pi[i]:.4f}",
        ]
        for i in range(len(resultado.estados))
    ]
    story.append(
        KeepTogether(
            [
                Paragraph("Frecuencias empíricas vs teóricas", styles["h2"]),
                _tabla_datos(
                    ["Estado", "Freq. empírica", "π(T)", "π estacionaria"],
                    filas_freq,
                    col_widths=[4.0 * cm, 3.5 * cm, 3.5 * cm, 3.5 * cm],
                ),
            ]
        )
    )
    story.append(Spacer(1, 3 * mm))
    est = resultado.estadisticos_muestra
    story.append(Paragraph("Estadísticos muestrales de R (mes T)", styles["h2"]))
    story.append(
        _tabla_datos(
            ["n", "media", "desv.", "mín", "Q1", "mediana", "Q3", "máx"],
            [
                [
                    int(est["count"]),
                    f"{est['mean']:.2f}",
                    f"{est['std']:.2f}",
                    f"{est['min']:.0f}",
                    f"{est['q1']:.2f}",
                    f"{est['median']:.2f}",
                    f"{est['q3']:.2f}",
                    f"{est['max']:.0f}",
                ]
            ],
            col_widths=[1.9 * cm] * 8,
        )
    )

    # Figuras
    story.append(PageBreak())
    story.append(Paragraph("4. Visualizaciones", styles["h1"]))
    traj = trayectoria_distribucion(resultado.pi0, resultado.P, max(resultado.T, 40))
    fig1 = _fig_evolucion(traj, resultado.pi, resultado.estados)
    story.append(_fig_to_image(fig1, 15.5))
    story.append(Paragraph("Figura 1. Evolución de π⁽ᵗ⁾ hacia la estacionaria.", styles["caption"]))

    fig2 = _fig_mc_barras(resultado.freq, resultado.pi_t, resultado.estados)
    story.append(_fig_to_image(fig2, 14.5))
    story.append(
        Paragraph(
            f"Figura 2. Frecuencias Monte Carlo vs π({resultado.T}) exacta.",
            styles["caption"],
        )
    )

    fig3 = _fig_error_loglog(resultado.mc_error)
    story.append(_fig_to_image(fig3, 14.0))
    story.append(Paragraph("Figura 3. Error L1 medio frente a N (escala log-log).", styles["caption"]))

    # --- Campaña ---
    story.append(Paragraph("5. Campaña de upgrade", styles["h1"]))
    story.append(
        Paragraph(
            "La campaña one-shot modifica la fila del estado Básico en la primera transición "
            "y luego retoma la dinámica habitual P. Se reporta la ganancia neta G(T) = "
            "ingreso incremental acumulado − costo de contacto.",
            styles["body"],
        )
    )
    campana_rows = resultado.tablas["campana"][1:]
    story.append(
        _tabla_datos(
            ["Horizonte T (meses)", "Ganancia neta (USD)"],
            [[r[0], f"{r[1]:.4f}"] for r in campana_rows],
            col_widths=[6 * cm, 6 * cm],
        )
    )
    story.append(Spacer(1, 4 * mm))
    if resultado.break_even:
        reco = (
            f"La campaña recupera el costo a partir del mes {resultado.break_even}. "
            f"A 12 meses la ganancia neta es {resultado.g12:.2f} USD por cliente contactado; "
            "conviene priorizar horizontes ≥ break-even y monitorear la retención post-upgrade."
        )
        positivo = resultado.g12 >= 0
    else:
        reco = (
            f"En el horizonte de 12 meses la campaña no alcanza break-even "
            f"(G(12) = {resultado.g12:.2f} USD). Revisar costo unitario, targeting "
            "o el efecto supuesto sobre la fila Básico antes de escalar."
        )
        positivo = False
    story.append(_caja_recomendacion(reco, styles, positivo=positivo))

    # --- Cierre ---
    story.append(Paragraph("6. Notas metodológicas", styles["h1"]))
    story.append(
        Paragraph(
            "Los cálculos provienen del núcleo <b>markov_streaming</b> (mismo del cuaderno Colab). "
            "La estacionaria se obtiene resolviendo π(P−I)=0 con ∑π=1; el tiempo de mezcla usa "
            "la distancia total de variación respecto a π con umbral ε=0.01. "
            "La simulación es reproducible fijando la semilla PCG64.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            f"Documento generado automáticamente el {fecha}.",
            styles["caption"],
        )
    )

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return ruta
