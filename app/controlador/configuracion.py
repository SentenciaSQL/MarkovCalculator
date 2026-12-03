"""Controlador de la pestaña Configuración."""

from __future__ import annotations

from tkinter import messagebox

from app.modelo.estado import EstadoApp
from app.modelo.validacion import normalizar_filas, validar_matriz_transicion, validar_vector_probabilidad
from app.vista.pestanas.configuracion import VistaConfiguracion


class ControladorConfiguracion:
    def __init__(self, estado: EstadoApp, vista: VistaConfiguracion):
        self.estado = estado
        self.vista = vista
        vista.set_callbacks(
            validar=self.validar,
            normalizar=self.normalizar,
            restaurar=self.restaurar,
            aplicar=self.aplicar,
        )
        vista.cargar(estado.P, estado.ingresos, estado.pi0, estado.semilla, estado.N)
        estado.suscribir(lambda e: vista.cargar(e.P, e.ingresos, e.pi0, e.semilla, e.N))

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
