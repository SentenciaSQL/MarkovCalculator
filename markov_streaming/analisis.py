"""Orquesta el análisis completo y devuelve un diccionario de resultados reproducible."""
import numpy as np

from . import config as cfg
from .algebra import matmul, matpow, es_estocastica, es_vector_probabilidad
from .markov import (distribucion, trayectoria_distribucion, es_regular, estacionaria_sistema,
                     estacionaria_espectral, simular_cohorte, estimar_P, tiempo_mezcla)
from .variables import (esperanza, varianza, fda_discreta, juego_justo, conjunta_transicion,
                        marginales, covarianza, son_independientes, ejemplo_cov_cero_dependientes,
                        pmf_de_funcion, fda_exponencial, ks_estadistico)
from .asintotica import lgn_cadena, tlc_promedios, tlc_suma_markov, error_monte_carlo


def ejecutar(semilla=cfg.SEMILLA, rapido=False):
    rng = np.random.default_rng(semilla)          # PCG64, semilla fija (Eje 13)
    P, R, pi0 = cfg.P, cfg.INGRESO, cfg.PI0
    n = len(cfg.ESTADOS)
    res = {"semilla": semilla, "estados": cfg.ESTADOS, "P": P, "ingreso": R}

    # --- Bloque IV: álgebra lineal ---
    res["P_estocastica"] = es_estocastica(P)
    res["pi0_valido"] = es_vector_probabilidad(pi0)
    res["matmul_vs_numpy"] = float(np.abs(matmul(P, P) - P @ P).max())
    res["P2"] = matpow(P, 2)

    # --- Bloque V: Markov ---
    T = 24
    res["traj"] = trayectoria_distribucion(pi0, P, T)
    res["pi_t"] = {t: distribucion(pi0, P, t) for t in (1, 3, 6, 12, 24)}
    res["regular"], res["k_regular"] = es_regular(P)
    pi_s = estacionaria_sistema(P)
    pi_e, autovalores = estacionaria_espectral(P)
    res["pi"] = pi_s
    res["pi_espectral"] = pi_e
    res["autovalores"] = autovalores
    res["lambda2"] = float(autovalores[1])
    res["P_alta"] = matpow(P, 50)
    res["t_mezcla"] = tiempo_mezcla(P, pi_s, 0.01)
    # independencia del estado inicial: 4 distribuciones iniciales distintas
    iniciales = {"Todo Inactivo": [1, 0, 0, 0], "Todo Básico": [0, 1, 0, 0],
                 "Todo Premium": [0, 0, 0, 1], "Uniforme": [.25, .25, .25, .25]}
    res["iniciales"] = {k: trayectoria_distribucion(np.array(v, float), P, T) for k, v in iniciales.items()}
    res["retorno_medio"] = 1 / pi_s                     # tiempo medio de recurrencia (Kac)

    # --- Bloque I: V.A. finita R = ingreso en régimen estacionario ---
    res["ER"] = esperanza(R, pi_s)
    res["VarR"] = varianza(R, pi_s)
    res["sdR"] = res["VarR"] ** 0.5
    res["FDA_R"] = fda_discreta(R, pi_s)
    res["ER_t"] = [esperanza(R, res["traj"][t]) for t in range(T + 1)]
    # Juego justo: campaña de upgrade sobre clientes Básico (horizonte 1 mes)
    fila_base, fila_camp = P[1], cfg.P_FILA_B_CAMPANA
    ganancia_inc = esperanza(R, fila_camp) - esperanza(R, fila_base)
    res["campana"] = {"E_base": esperanza(R, fila_base), "E_camp": esperanza(R, fila_camp),
                      "ganancia_1m": ganancia_inc,
                      "ventaja_1m": juego_justo(R, fila_camp, cfg.COSTO_CAMPANA + esperanza(R, fila_base))}
    # Horizonte 12 meses: diferencia de ingreso acumulado esperado
    P_c = P.copy(); P_c[1] = fila_camp
    def e_b(M):
        return sum(esperanza(R, distribucion(np.eye(n)[1], M, t)) for t in range(1, 13))
    # la campaña sólo actúa en el primer mes: mes 1 con P_c, luego P
    def acumulado_campana():
        tot, d = 0.0, np.eye(n)[1]
        d = matmul(np.atleast_2d(d), P_c).ravel(); tot += esperanza(R, d)
        for _ in range(11):
            d = matmul(np.atleast_2d(d), P).ravel(); tot += esperanza(R, d)
        return tot
    res["campana"]["ganancia_12m"] = acumulado_campana() - e_b(P)
    res["campana"]["ventaja_12m"] = res["campana"]["ganancia_12m"] - cfg.COSTO_CAMPANA
    # Media empírica vs teórica
    Xs = simular_cohorte(P, pi_s, 20000, 0, rng)[:, 0]
    res["media_empirica"] = float(R[Xs].mean())

    # --- Bloque II: conjunta, independencia, funciones ---
    J = conjunta_transicion(pi_s, P)
    res["J"] = J
    res["cov_Rt_Rt1"] = covarianza(J, R, R)
    res["corr_Rt_Rt1"] = res["cov_Rt_Rt1"] / res["VarR"]
    res["indep"] = son_independientes(J)
    Jd, d, z = ejemplo_cov_cero_dependientes()
    res["cov_cero"] = {"cov": covarianza(Jd, d, z), "indep": son_independientes(Jd)}
    # Y = g(R): utilidad neta = 0.7 R - 1 (costo fijo de servir $1 a clientes activos)
    g = lambda r: 0.0 if r == 0 else 0.7 * r - 1.0
    res["Y_soporte"], res["Y_pmf"] = pmf_de_funcion(R, pi_s, g)
    res["EY"] = esperanza(res["Y_soporte"], res["Y_pmf"])
    # Continua: horas diarias H | plan ~ Exp(media); mezcla bajo pi
    N_h = 5000 if rapido else 20000
    planes = rng.choice(n, size=N_h, p=pi_s)
    activos = planes > 0
    H = rng.exponential(cfg.MEDIA_HORAS[planes[activos]])
    res["H_muestra"] = H
    pa = pi_s[1:] / pi_s[1:].sum()
    res["H_media_teo"] = float(np.dot(pa, cfg.MEDIA_HORAS[1:]))
    res["H_media_emp"] = float(H.mean())
    Fmix = lambda x: sum(p * fda_exponencial(x, m) for p, m in zip(pa, cfg.MEDIA_HORAS[1:]))
    res["H_ks"] = ks_estadistico(H, Fmix)
    res["H_P_mas_3h"] = float(1 - Fmix(3.0))
    res["Fmix"] = Fmix

    # --- Bloque III: LGN, TLC, Monte Carlo ---
    T_lgn = 5000 if rapido else 20000
    x, prom = lgn_cadena(P, R, T_lgn, rng)
    res["lgn_prom"] = prom
    res["lgn_frec"] = np.bincount(x, minlength=n) / len(x)
    res["tlc"] = {}
    for m in (1, 5, 30):
        res["tlc"][m] = tlc_promedios(R, pi_s, m, 10000, rng)
    res["tlc_markov12"] = tlc_suma_markov(P, pi_s, R, 12, 10000 if rapido else 20000, rng)
    tam = [100, 400, 1600, 6400, 25600] if not rapido else [100, 400, 1600]
    res["mc"] = error_monte_carlo(P, tam, rng, pi0, T=24, corridas=10 if rapido else 30)
    # pendiente log-log del error
    lx, ly = np.log(res["mc"][:, 0]), np.log(res["mc"][:, 1])
    res["mc_pendiente"] = float(np.polyfit(lx, ly, 1)[0])
    # Estimación de P desde datos simulados (validación del estimador MLE)
    sec = simular_cohorte(P, pi0, 2000, 24, rng)
    res["P_hat"] = estimar_P(sec, n)
    res["P_hat_err"] = float(np.abs(res["P_hat"] - P).max())

    # --- Sensibilidad y límites del modelo ---
    sens = []
    for churn_p in np.linspace(0.02, 0.12, 6):
        Q = P.copy(); Q[3, 0] = churn_p            # baja desde Premium
        Q[3, 3] = 1 - Q[3, :3].sum()               # la permanencia absorbe el ajuste
        ps = estacionaria_sistema(Q)
        sens.append((churn_p, ps[3], esperanza(R, ps)))
    res["sens_churn"] = np.array(sens)
    # Contraejemplos de regularidad
    absorbente = P.copy(); absorbente[0] = [1, 0, 0, 0]
    periodica = np.array([[0., 1.], [1., 0.]])
    # Regularidad no trivial: escalera de planes (solo se sube/baja un nivel por mes)
    escalera = np.array([[0.8, 0.2, 0, 0], [0.1, 0.6, 0.3, 0], [0, 0.1, 0.7, 0.2], [0, 0, 0.2, 0.8]])
    res["escalera_k"] = es_regular(escalera)[1]
    res["escalera_pi"] = estacionaria_sistema(escalera)
    res["contra"] = {"absorbente_regular": es_regular(absorbente)[0],
                     "absorbente_pi50": distribucion(pi0, absorbente, 50),
                     "periodica_regular": es_regular(periodica)[0],
                     "periodica_pi": [distribucion(np.array([1., 0.]), periodica, t) for t in (1, 2, 3)]}
    # Falla del supuesto de Markov: proceso de 2º orden (inercia) ajustado como 1er orden
    res["orden2"] = prueba_orden2(rng, P)
    return res


def prueba_orden2(rng, P, N=3000, T=24):
    """Genera datos donde quien acaba de cambiar de plan tiene más probabilidad de
    volver a cambiar (memoria de 2 pasos). Compara P(X_{t+1}|X_t) vs P(X_{t+1}|X_t, X_{t-1})."""
    n = P.shape[0]
    X = np.empty((N, T + 1), dtype=int)
    X[:, 0] = rng.integers(0, n, N)
    X[:, 1] = [rng.choice(n, p=P[i]) for i in X[:, 0]]
    for t in range(1, T):
        for c in range(N):
            i, prev = X[c, t], X[c, t - 1]
            fila = P[i].copy()
            if i != prev:            # recién cambió: la permanencia cae a la mitad
                extra = fila[i] / 2; fila[i] -= extra
                otros = [j for j in range(n) if j != i]
                fila[otros] += extra / len(otros)
            X[c, t + 1] = rng.choice(n, p=fila)
    # permanencia condicionada
    est, cambio = [], []
    for c in range(N):
        for t in range(1, T):
            (est if X[c, t] == X[c, t - 1] else cambio).append(X[c, t + 1] == X[c, t])
    return {"perm_si_estable": float(np.mean(est)), "perm_si_cambio": float(np.mean(cambio))}
