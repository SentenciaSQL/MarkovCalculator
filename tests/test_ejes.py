"""Pruebas de la evidencia complementaria de los 20 ejes (módulo ejes.py)."""
import numpy as np
import pytest

from markov_streaming import config as cfg
from markov_streaming.markov import estacionaria_sistema
from markov_streaming import ejes

PI = estacionaria_sistema(cfg.P)


def test_espacio_muestral_marginal_es_pi():
    filas = ejes.espacio_muestral_dos_meses(PI, cfg.P)
    assert len(filas) == 16
    assert sum(f["P(ω)"] for f in filas) == pytest.approx(1)
    marg = [sum(f["P(ω)"] for f in filas if f["X1(ω)"] == e) for e in cfg.ESTADOS]
    assert np.allclose(marg, PI)


def test_varianza_dos_formas():
    v = ejes.varianza_dos_formas(cfg.INGRESO, PI)
    assert v["Var (definición)"] == pytest.approx(v["Var (atajo)"])
    assert ejes.pmf_valida(PI) and not ejes.pmf_valida([0.5, 0.6])


def test_independencia_dos_clientes():
    d = ejes.independientes_dos_clientes(PI, N=50000)
    assert d["indep"] and d["cov"] == pytest.approx(0, abs=1e-12)
    assert d["max_dif_emp"] < 0.01


def test_permanencia_geometrica():
    g = ejes.permanencia_geometrica(cfg.P, estado=3, T=100000)
    assert g["E_teo"] == pytest.approx(5.0)
    assert abs(g["E_emp"] - g["E_teo"]) < 0.25
    assert np.abs(g["pmf_emp"] - g["pmf_teo"]).max() < 0.02


def test_transformada_inversa_exponencial():
    m = ejes.generador_y_muestreo(PI)
    assert m["ks_exponencial"] < 0.015
    assert np.abs(m["frec_discreta"] - PI).max() < 0.015


def test_contraste_discreta_continua():
    from markov_streaming.variables import fda_exponencial
    pa = PI[1:] / PI[1:].sum()
    F = lambda x: sum(p * fda_exponencial(x, mk) for p, mk in zip(pa, cfg.MEDIA_HORAS[1:]))
    filas = ejes.contraste_discreta_continua(PI, F)
    assert len(filas) == 7 and float(F(0.0)) == pytest.approx(0) and float(F(100.0)) == pytest.approx(1)


def test_cobertura_tlc():
    r = np.random.default_rng(cfg.SEMILLA)
    mu, sd = float(cfg.INGRESO @ PI), float(np.sqrt(((cfg.INGRESO - cfg.INGRESO @ PI) ** 2) @ PI))
    medias = r.choice(cfg.INGRESO, size=(5000, 30), p=PI).mean(axis=1)
    cob, _, _ = ejes.cobertura_tlc(medias, mu, sd, 30)
    assert abs(cob - 0.95) < 0.015


def test_lgn_sin_compensacion():
    l = ejes.lgn_sin_compensacion(cfg.INGRESO, PI, n=100000)
    assert abs(l["p_tras_racha"] - l["p_inactivo"]) < 0.05
    assert abs(l["tabla"][-1][2]) < abs(l["tabla"][0][2]) + 1


def test_generador_reproducible():
    m = ejes.generador_y_muestreo(PI)
    assert m["generador"] == "PCG64" and m["misma_semilla_iguales"] and m["otra_semilla_distintos"]


def test_fila_igual_columna():
    _, _, d = ejes.fila_vs_columna(PI, cfg.P)
    assert d < 1e-12


def test_cuadrada():
    c = ejes.propiedades_cuadrada(cfg.P)
    assert c["P0_es_I"] and c["rechaza_no_cuadrada"]
    assert c["traza"] == pytest.approx(c["suma_autovalores"])


def test_producto_asociativo_no_conmutativo():
    Q = cfg.P.copy(); Q[1] = cfg.P_FILA_B_CAMPANA
    d = ejes.propiedades_producto(PI, cfg.P, Q)
    assert d["no_conmutativo"] > 1e-3 and d["asociativo"] < 1e-12


def test_validadores_rechazan_invalidos():
    res = [ok for _, _, ok in ejes.validadores_con_ejemplos()]
    assert res == [True, False, False, True, False, False]


def test_olvido_del_inicio():
    o, P50 = ejes.olvido_del_inicio(cfg.P)
    assert o[0][1] == pytest.approx(1.0) and o[-1][1] < 1e-6
    assert np.allclose(P50, np.tile(PI, (4, 1)), atol=1e-6)
    vals = ejes.existencia_unicidad(cfg.P)
    assert abs(vals[0] - 1) < 1e-12 and np.all(np.abs(vals[1:]) < 1)
