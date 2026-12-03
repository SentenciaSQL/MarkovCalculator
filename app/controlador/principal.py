"""Ensambla Modelo + Vista + Controladores y arranca la app."""

from __future__ import annotations

import tkinter as tk

from app.controlador.campana import ControladorCampana
from app.controlador.configuracion import ControladorConfiguracion
from app.controlador.continua import ControladorContinua
from app.controlador.lgn_tlc import ControladorLGNTLC
from app.controlador.markov import ControladorMarkov
from app.controlador.montecarlo import ControladorMonteCarlo
from app.controlador.variables import ControladorVariables
from app.modelo.estado import ESTADO
from app.vista.pestanas import (
    VistaCampana,
    VistaConfiguracion,
    VistaContinua,
    VistaLGNTLC,
    VistaMarkov,
    VistaMonteCarlo,
    VistaVariablesDiscretas,
)
from app.vista.ventana import crear_shell


def arrancar_aplicacion() -> tk.Tk:
    """Crea la ventana, instancia vistas/controladores y los conecta al estado."""
    root, nb = crear_shell()
    estado = ESTADO

    v_cfg = VistaConfiguracion(nb, estado.estados)
    ControladorConfiguracion(estado, v_cfg)
    nb.add(v_cfg, text="1. Configuración")

    v_mk = VistaMarkov(nb)
    ControladorMarkov(estado, v_mk)
    nb.add(v_mk, text="2. Calculadora Markov")

    v_var = VistaVariablesDiscretas(nb)
    ControladorVariables(estado, v_var)
    nb.add(v_var, text="3. Variables discretas")

    v_cont = VistaContinua(nb, estado.estados, estado.medias_horas, estado.n_horas)
    ControladorContinua(estado, v_cont)
    nb.add(v_cont, text="4. Variable continua")

    v_mc = VistaMonteCarlo(nb, n_ini=estado.N)
    ControladorMonteCarlo(estado, v_mc)
    nb.add(v_mc, text="5. Monte Carlo")

    v_lgn = VistaLGNTLC(nb)
    ControladorLGNTLC(estado, v_lgn)
    nb.add(v_lgn, text="6. LGN y TLC")

    v_camp = VistaCampana(nb, estado.costo_campana, estado.fila_campana)
    ControladorCampana(estado, v_camp)
    nb.add(v_camp, text="7. Campaña upgrade")

    return root
