"""Controlador Monte Carlo (con hilo) + exportación de datos/informe."""

from __future__ import annotations

import threading
from tkinter import filedialog, messagebox

from app.modelo.estado import EstadoApp
from app.modelo.servicios import montecarlo as svc
from app.vista.pestanas.montecarlo import VistaMonteCarlo


def _deps_informe():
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


class ControladorMonteCarlo:
    def __init__(self, estado: EstadoApp, vista: VistaMonteCarlo):
        self.estado = estado
        self.vista = vista
        self._busy = False
        self._pending = False
        vista.set_callbacks(
            simular=self.simular,
            datos=self.exportar_datos,
            informe=self.exportar_informe,
        )
        estado.suscribir(self._on_estado)
        vista.after(160, self.simular)

    def _on_estado(self, e: EstadoApp) -> None:
        self.vista.sincronizar_n(e.N)
        self.simular()

    def simular(self) -> None:
        if self._busy:
            self._pending = True
            return
        try:
            T, N = self.vista.leer_params()
        except ValueError:
            messagebox.showerror("Monte Carlo", "T≥1 y N≥50.")
            return
        if T < 1 or N < 50:
            messagebox.showerror("Monte Carlo", "T≥1 y N≥50.")
            return
        self._busy = True
        self._pending = False
        self.vista.set_busy(True)
        P, pi0, semilla = self.estado.P.copy(), self.estado.pi0.copy(), self.estado.semilla
        estados = list(self.estado.estados)

        def trabajo():
            try:
                res = svc.simular(P, pi0, N, T, semilla, estados)
                self.vista.after(0, lambda: self.vista.mostrar(res))
            except Exception as exc:
                self.vista.after(0, lambda: messagebox.showerror("Monte Carlo", str(exc)))
            finally:
                def fin():
                    self._busy = False
                    if self._pending:
                        self.simular()

                self.vista.after(0, fin)

        threading.Thread(target=trabajo, daemon=True).start()

    def _params_export(self) -> dict | None:
        try:
            T, N = self.vista.leer_params()
        except ValueError:
            messagebox.showerror("Exportar", "T≥1 y N≥50.")
            return None
        if T < 1 or N < 50:
            messagebox.showerror("Exportar", "T≥1 y N≥50.")
            return None
        return dict(
            P=self.estado.P.copy(),
            ingresos=self.estado.ingresos.copy(),
            pi0=self.estado.pi0.copy(),
            estados=list(self.estado.estados),
            semilla=self.estado.semilla,
            N=N,
            T=T,
            costo_campana=self.estado.costo_campana,
            fila_campana=self.estado.fila_campana.copy(),
        )

    def exportar_datos(self) -> None:
        if self._busy:
            messagebox.showinfo("Exportar", "Espere a que termine la simulación actual.")
            return
        try:
            ejecutar_simulaciones, exportar_datos_simulacion = _deps_datos()
        except ModuleNotFoundError as exc:
            messagebox.showerror("Datos", str(exc))
            return
        kwargs = self._params_export()
        if kwargs is None:
            return
        ruta = filedialog.asksaveasfilename(
            title="Exportar datos de simulación (Excel)",
            defaultextension=".xlsx",
            initialfile="Datos_Simulacion_Markov.xlsx",
            filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        self._busy = True
        self.vista.set_busy(True)

        def trabajo():
            try:
                res = ejecutar_simulaciones(**kwargs)
                exportar_datos_simulacion(ruta, resultado=res)
                self.vista.after(
                    0,
                    lambda: messagebox.showinfo("Datos", f"Excel guardado en:\n{ruta}"),
                )
            except Exception as exc:
                self.vista.after(
                    0,
                    lambda: messagebox.showerror("Datos", f"No se pudo exportar:\n{exc}"),
                )
            finally:
                self.vista.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()

    def exportar_informe(self) -> None:
        if self._busy:
            messagebox.showinfo("Exportar", "Espere a que termine la simulación actual.")
            return
        try:
            ejecutar_simulaciones, generar_informe_ejecutivo = _deps_informe()
        except ModuleNotFoundError as exc:
            messagebox.showerror("Informe", str(exc))
            return
        kwargs = self._params_export()
        if kwargs is None:
            return
        ruta = filedialog.asksaveasfilename(
            title="Exportar informe ejecutivo (PDF)",
            defaultextension=".pdf",
            initialfile="Informe_Ejecutivo_Markov_Streaming.pdf",
            filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        self._busy = True
        self.vista.set_busy(True)

        def trabajo():
            try:
                res = ejecutar_simulaciones(**kwargs)
                generar_informe_ejecutivo(ruta, resultado=res)
                self.vista.after(
                    0,
                    lambda: messagebox.showinfo("Informe", f"PDF guardado en:\n{ruta}"),
                )
            except Exception as exc:
                self.vista.after(
                    0,
                    lambda: messagebox.showerror("Informe", f"No se pudo generar el PDF:\n{exc}"),
                )
            finally:
                self.vista.after(0, lambda: setattr(self, "_busy", False))

        threading.Thread(target=trabajo, daemon=True).start()
