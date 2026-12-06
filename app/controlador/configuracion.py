"""Controlador de la pestaña Configuración."""

from __future__ import annotations

import threading
from tkinter import filedialog, messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios.megastat import generar_megastat
from app.modelo.validacion import normalizar_filas, validar_matriz_transicion, validar_vector_probabilidad
from app.vista.pestanas.configuracion import VistaConfiguracion


def _deps_informe():
    """Import diferido: reportlab solo se exige al exportar el PDF."""
    try:
        from app.modelo.servicios.informe import generar_informe_ejecutivo
        from app.modelo.servicios.simulaciones import ejecutar_simulaciones
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "Falta una dependencia para el informe PDF. "
            "Instale con: pip install -r requirements.txt\n"
            f"Detalle: {exc}"
        ) from exc
    return ejecutar_simulaciones, generar_informe_ejecutivo


def _deps_datos():
    """Import diferido de la suite de simulación / Excel."""
    try:
        from app.modelo.servicios.exportacion import exportar_datos_simulacion
        from app.modelo.servicios.simulaciones import ejecutar_simulaciones
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "Falta una dependencia para exportar datos. "
            "Instale con: pip install -r requirements.txt\n"
            f"Detalle: {exc}"
        ) from exc
    return ejecutar_simulaciones, exportar_datos_simulacion


class ControladorConfiguracion:
    def __init__(self, estado: EstadoApp, vista: VistaConfiguracion):
        self.estado = estado
        self.vista = vista
        self._busy_export = False
        vista.set_callbacks(
            validar=self.validar,
            normalizar=self.normalizar,
            restaurar=self.restaurar,
            aplicar=self.aplicar,
            megastat=self.exportar_megastat,
            informe=self.exportar_informe,
            datos=self.exportar_datos,
        )
        vista.cargar(estado.P, estado.ingresos, estado.pi0, estado.semilla, estado.N)
        estado.suscribir(lambda e: vista.cargar(e.P, e.ingresos, e.pi0, e.semilla, e.N))

    def _kwargs_simulacion(self) -> dict:
        return dict(
            P=self.estado.P,
            ingresos=self.estado.ingresos,
            pi0=self.estado.pi0,
            estados=self.estado.estados,
            semilla=self.estado.semilla,
            N=self.estado.N,
            T=24,
            costo_campana=self.estado.costo_campana,
            fila_campana=self.estado.fila_campana,
        )

    def validar(self) -> bool:
        try:
            P = self.vista.leer_matriz()
            pi0 = self.vista.leer_pi0()
        except ValueError:
            messagebox.showerror("Validar", "Hay valores no numéricos.")
            return False
        ok_p, msgs, malas = validar_matriz_transicion(P)
        self.vista.pintar_filas(malas)
        ok_pi, msg_pi = validar_vector_probabilidad(pi0)
        lineas = (msgs if not ok_p else ["P válida."]) + [msg_pi]
        for i, fila in enumerate(P):
            lineas.append(
                f"Fila {self.estado.estados[i]}: "
                + " + ".join(f"{x:.4f}" for x in fila)
                + f" = {fila.sum():.4f}"
            )
        self.vista.mostrar_paso("\n".join(lineas))
        if not ok_p or not ok_pi:
            messagebox.showerror("Validar", "\n".join(msgs + ([] if ok_pi else [msg_pi])))
            return False
        messagebox.showinfo("Validar", "P y π(0) son válidos.")
        return True

    def normalizar(self) -> None:
        try:
            Pn = normalizar_filas(self.vista.leer_matriz())
        except ValueError:
            messagebox.showerror("Normalizar", "Valores no numéricos en P.")
            return
        self.vista.escribir_matriz(Pn)
        self.vista.pintar_filas([])

    def restaurar(self) -> None:
        self.estado.restaurar_caso_base()
        messagebox.showinfo("Caso base", "Parámetros del cuaderno restaurados.")

    def aplicar(self) -> None:
        try:
            P = self.vista.leer_matriz()
            pi0 = self.vista.leer_pi0()
            ingresos = self.vista.leer_ingresos()
            semilla, N = self.vista.leer_semilla_n()
        except ValueError:
            messagebox.showerror("Aplicar", "Revise campos numéricos (N y semilla enteros).")
            return
        ok_p, msgs, malas = validar_matriz_transicion(P)
        self.vista.pintar_filas(malas)
        ok_pi, msg_pi = validar_vector_probabilidad(pi0)
        if not ok_p or not ok_pi:
            messagebox.showerror("Aplicar", "\n".join(msgs + ([] if ok_pi else [msg_pi])))
            return
        if N < 1:
            messagebox.showerror("Aplicar", "N ≥ 1.")
            return
        self.estado.P = P
        self.estado.pi0 = pi0
        self.estado.ingresos = ingresos
        self.estado.semilla = semilla
        self.estado.N = N
        self.estado.notificar()
        messagebox.showinfo("Aplicar", "Parámetros aplicados a todas las pestañas.")

    def exportar_megastat(self) -> None:
        """Genera un libro Excel estilo MegaStat con el estado actual."""
        ruta = filedialog.asksaveasfilename(
            title="Exportar MegaStat (Excel)",
            defaultextension=".xlsx",
            initialfile="MegaStat_Markov_Streaming.xlsx",
            filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        try:
            generar_megastat(
                ruta,
                P=self.estado.P,
                ingresos=self.estado.ingresos,
                pi0=self.estado.pi0,
                estados=self.estado.estados,
                semilla=self.estado.semilla,
                N=self.estado.N,
                costo_campana=self.estado.costo_campana,
                fila_campana=self.estado.fila_campana,
            )
            self.vista.mostrar_paso(
                "Exportación MegaStat\n\n"
                f"Archivo: {ruta}\n"
                "Hojas: Portada, Descriptive Statistics, Frequency Distribution, "
                "Sample Data, Correlation, Markov Summary, Campaign Analysis."
            )
            messagebox.showinfo("MegaStat", f"Excel guardado en:\n{ruta}")
        except Exception as exc:
            messagebox.showerror("MegaStat", f"No se pudo generar el Excel:\n{exc}")

    def exportar_datos(self) -> None:
        """Corre simulaciones y exporta tablas a Excel."""
        if self._busy_export:
            messagebox.showinfo("Exportar", "Ya hay una exportación en curso.")
            return
        try:
            ejecutar_simulaciones, exportar_datos_simulacion = _deps_datos()
        except ModuleNotFoundError as exc:
            messagebox.showerror("Datos", str(exc))
            return
        ruta = filedialog.asksaveasfilename(
            title="Exportar datos de simulación (Excel)",
            defaultextension=".xlsx",
            initialfile="Datos_Simulacion_Markov.xlsx",
            filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        self._busy_export = True
        self.vista.mostrar_paso("Simulando y exportando datos…\nEsto puede tardar unos segundos.")
        kwargs = self._kwargs_simulacion()

        def trabajo():
            try:
                res = ejecutar_simulaciones(**kwargs)
                exportar_datos_simulacion(ruta, resultado=res)
                resumen = "\n".join(res.resumen_ejecutivo())
                self.vista.after(
                    0,
                    lambda: (
                        self.vista.mostrar_paso(
                            "Exportación de datos de simulación\n\n"
                            f"Archivo: {ruta}\n\n{resumen}\n\n"
                            "Hojas: Resumen, KPIs, Frecuencias, Error_vs_N, PMF_FDA, "
                            "Campana, Muestra_R, Trayectoria."
                        ),
                        messagebox.showinfo("Datos", f"Excel de simulación guardado en:\n{ruta}"),
                    ),
                )
            except Exception as exc:
                self.vista.after(
                    0,
                    lambda: messagebox.showerror(
                        "Datos", f"No se pudo exportar la simulación:\n{exc}"
                    ),
                )
            finally:
                self.vista.after(0, lambda: setattr(self, "_busy_export", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def exportar_informe(self) -> None:
        """Corre simulaciones y genera el informe ejecutivo PDF."""
        if self._busy_export:
            messagebox.showinfo("Exportar", "Ya hay una exportación en curso.")
            return
        try:
            ejecutar_simulaciones, generar_informe_ejecutivo = _deps_informe()
        except ModuleNotFoundError as exc:
            messagebox.showerror("Informe", str(exc))
            return
        ruta = filedialog.asksaveasfilename(
            title="Exportar informe ejecutivo (PDF)",
            defaultextension=".pdf",
            initialfile="Informe_Ejecutivo_Markov_Streaming.pdf",
            filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        self._busy_export = True
        self.vista.mostrar_paso(
            "Generando informe ejecutivo (PDF)…\n"
            "Incluye simulaciones Monte Carlo, KPIs y gráficas."
        )
        kwargs = self._kwargs_simulacion()

        def trabajo():
            try:
                res = ejecutar_simulaciones(**kwargs)
                generar_informe_ejecutivo(ruta, resultado=res)
                resumen = "\n".join(res.resumen_ejecutivo())
                self.vista.after(
                    0,
                    lambda: (
                        self.vista.mostrar_paso(
                            "Informe ejecutivo PDF\n\n"
                            f"Archivo: {ruta}\n\n{resumen}\n\n"
                            "Secciones: resumen, parámetros, Monte Carlo, "
                            "visualizaciones, campaña y notas metodológicas."
                        ),
                        messagebox.showinfo("Informe", f"PDF guardado en:\n{ruta}"),
                    ),
                )
            except Exception as exc:
                self.vista.after(
                    0,
                    lambda: messagebox.showerror(
                        "Informe", f"No se pudo generar el PDF:\n{exc}"
                    ),
                )
            finally:
                self.vista.after(0, lambda: setattr(self, "_busy_export", False))

        threading.Thread(target=trabajo, daemon=True).start()
