"""Evidencia complementaria y trazable de los 20 ejes temáticos.

Este módulo NO modifica las cifras de analisis.py: cada eje usa su propio
generador, derivado de la semilla 2026 con SeedSequence ([2026, eje]), así que
las cifras de la presentación siguen siendo las mismas.
"""
import numpy as np

from . import config as cfg
from .algebra import matmul, matpow, es_estocastica, es_vector_probabilidad
from .markov import estacionaria_sistema, estacionaria_espectral, distribucion, trayectoria_distribucion, simular_cadena
from .variables import esperanza, varianza, fda_exponencial, ks_estadistico, conjunta_transicion, covarianza, son_independientes


def rng_eje(eje):
    """Generador PCG64 propio de cada eje: misma semilla raíz 2026, flujos independientes (Eje 13)."""
    return np.random.default_rng([cfg.SEMILLA, eje])


# ---------------- Bloque I · Ejes 1-4 ----------------
def espacio_muestral_dos_meses(pi, P):
    """Ω = S × S (plan este mes, plan el próximo). Cada ω tiene probabilidad π_i P_ij.
    X1(ω), X2(ω) son variables aleatorias (funciones de ω) y R1 = g(X1) es otra (Eje 1)."""
    filas = []
    for i, ci in enumerate(cfg.CODIGOS):
        for j, cj in enumerate(cfg.CODIGOS):
            filas.append({"ω": f"({ci},{cj})", "P(ω)": float(pi[i] * P[i, j]),
                          "X1(ω)": cfg.ESTADOS[i], "X2(ω)": cfg.ESTADOS[j],
                          "R1(ω)": float(cfg.INGRESO[i]), "R2(ω)": float(cfg.INGRESO[j])})
    return filas


def pmf_valida(pmf, tol=1e-9):
    """Una PMF finita es válida si p(x) >= 0 y suma 1 (Eje 2)."""
    pmf = np.asarray(pmf, float)
    return bool(np.all(pmf >= -tol) and abs(pmf.sum() - 1) < tol)


def media_empirica_vs_teorica(valores, pmf, tamanos=(10, 100, 1000, 10000, 100000)):
    """Media muestral de n clientes al azar frente a E[X] (Ejes 3 y 3b)."""
    r = rng_eje(3)
    mu = esperanza(valores, pmf)
    out = []
    for n in tamanos:
        m = float(r.choice(valores, size=n, p=pmf).mean())
        out.append((n, m, m - mu))
    return mu, out


def varianza_dos_formas(valores, pmf):
    """Var(X) por definición E[(X-μ)^2] y por atajo E[X^2]-E[X]^2 (Eje 4)."""
    valores = np.asarray(valores, float)
    mu = esperanza(valores, pmf)
    defin = float(np.dot((valores - mu) ** 2, pmf))
    atajo = esperanza(valores ** 2, pmf) - mu ** 2
    return {"E[X]": mu, "E[X^2]": esperanza(valores ** 2, pmf), "Var (definición)": defin,
            "Var (atajo)": atajo, "σ": defin ** 0.5}


# ---------------- Bloque II · Ejes 5-10 ----------------
def independientes_dos_clientes(pi, N=200000):
    """Dos clientes distintos son independientes: p(i,j) = π_i π_j. Se comprueba con la
    fórmula y con una simulación (Eje 6: independencia ⇒ factorización ⇒ Cov = 0)."""
    r = rng_eje(6)
    J = np.outer(pi, pi)
    a = r.choice(4, size=N, p=pi); b = r.choice(4, size=N, p=pi)
    J_emp = np.zeros((4, 4)); np.add.at(J_emp, (a, b), 1); J_emp /= N
    R = cfg.INGRESO
    return {"J": J, "J_emp": J_emp, "indep": son_independientes(J)[0],
            "cov": covarianza(J, R, R), "cov_emp": float(np.cov(R[a], R[b])[0, 1]),
            "max_dif_emp": float(np.abs(J_emp - J).max())}


def permanencia_geometrica(P, estado=3, T=200000):
    """Meses seguidos en un plan: T ∈ {1, 2, 3, ...} (soporte infinito numerable).
    T ~ Geométrica(p = 1 - P_ii): P(T=k) = P_ii^(k-1)(1-P_ii), E[T] = 1/p, Var = P_ii/p^2 (Eje 8)."""
    x = simular_cadena(P, estado, T, rng_eje(8))
    rachas, k = [], 0
    for s in x:
        if s == estado:
            k += 1
        elif k:
            rachas.append(k); k = 0
    rachas = np.array(rachas[1:])                 # descarta la primera racha (burn-in); la última incompleta al final de T ya queda excluida
    q = P[estado, estado]; p = 1 - q
    ks = np.arange(1, 11)
    return {"rachas": rachas, "p": p, "E_teo": 1 / p, "Var_teo": q / p ** 2,
            "E_emp": float(rachas.mean()), "Var_emp": float(rachas.var()),
            "k": ks, "pmf_teo": q ** (ks - 1) * p,
            "pmf_emp": np.array([(rachas == k).mean() for k in ks])}


def contraste_discreta_continua(pi, Fmix):
    """Discreta (ingreso R) frente a continua (horas H) (Ejes 8-10)."""
    R = cfg.INGRESO
    pa = pi[1:] / pi[1:].sum(); m = cfg.MEDIA_HORAS[1:]
    f = lambda h: float(sum(w * np.exp(-h / mk) / mk for w, mk in zip(pa, m)))
    return [
        ("Valores posibles", "{0, 6, 11, 16} (finito)", "[0, ∞) (intervalo)"),
        ("Se describe con", "PMF p(r) = P(R = r)", "densidad f(h) (no es probabilidad)"),
        ("Probabilidad de un punto", f"P(R = 11) = {pi[2]:.3f} > 0", "P(H = 2) = 0"),
        ("Probabilidad de un tramo", "suma de p(r)", f"P(1 < H ≤ 2) = F(2) − F(1) = {float(Fmix(2.0) - Fmix(1.0)):.3f}"),
        ("FDA F(x) = P(X ≤ x)", f"escalera con saltos: F(10) = {pi[:2].sum():.3f}", f"curva continua: F(2) = {float(Fmix(2.0)):.3f}"),
        ("Esperanza", "E[R] = Σ r p(r)", "E[H] = ∫ h f(h) dh"),
        ("Densidad en un punto", "—", f"f(2) = {f(2.0):.3f} por hora"),
    ]


# ---------------- Bloque III · Ejes 11-13 ----------------
def cobertura_tlc(medias, mu, sigma, n):
    """Z = (media - μ)/(σ/√n). Si el TLC vale, P(|Z| ≤ 1.96) ≈ 0.95 (Eje 11)."""
    z = (np.asarray(medias) - mu) / (sigma / np.sqrt(n))
    return float(np.mean(np.abs(z) <= 1.96)), float(z.mean()), float(z.std())


def lgn_sin_compensacion(valores, pmf, n=200000, racha=3):
    """LGN: el promedio converge, pero las rachas NO se compensan (Eje 12).
    Clientes al azar e independientes: tras `racha` inactivos seguidos, el siguiente
    sigue siendo inactivo con probabilidad π_I; y la suma de desvíos Σ(R - μ) no vuelve
    a cero, solo crece más despacio que n (∝ √n)."""
    r = rng_eje(12)
    x = r.choice(len(valores), size=n, p=pmf)
    R = np.asarray(valores)[x]
    mu = esperanza(valores, pmf)
    inact = (x == 0).astype(int)
    # posiciones precedidas por `racha` inactivos seguidos
    s = np.convolve(inact, np.ones(racha, int), "valid")[:-1]
    tras = inact[racha:][s == racha]
    tabla = []
    for m in (100, 1000, 10000, 100000, n):
        d = R[:m].sum() - m * mu
        tabla.append((m, float(R[:m].mean()), float(R[:m].mean() - mu), float(d)))
    return {"p_inactivo": float(pmf[0]), "p_tras_racha": float(tras.mean()), "casos_racha": int(len(tras)),
            "tabla": tabla}


def generador_y_muestreo(pi, media=2.6, N=20000):
    """Documenta el generador pseudoaleatorio y los dos métodos de muestreo usados (Eje 13)."""
    a = np.random.default_rng(cfg.SEMILLA).random(3)
    b = np.random.default_rng(cfg.SEMILLA).random(3)
    c = np.random.default_rng(cfg.SEMILLA + 1).random(3)
    r = rng_eje(13)
    # transformada inversa continua: H = -m ln(1 - U)
    U = r.random(N)
    H_inv = -media * np.log(1 - U)
    ks = ks_estadistico(H_inv, lambda x: fda_exponencial(x, media))
    # transformada inversa discreta: X = min{k : F(k) >= U}
    U2 = r.random(N)
    X = np.searchsorted(np.cumsum(pi), U2, side="right")
    frec = np.bincount(np.minimum(X, 3), minlength=4) / N
    return {"generador": type(np.random.default_rng(0).bit_generator).__name__,
            "misma_semilla_iguales": bool(np.array_equal(a, b)), "otra_semilla_distintos": bool(not np.array_equal(a, c)),
            "primeros": a, "ks_exponencial": ks, "media_inv": float(H_inv.mean()), "media_teo": media,
            "frec_discreta": frec}


# ---------------- Bloque IV · Ejes 14-17 ----------------
def fila_vs_columna(pi, P):
    """Mismo paso de Markov con vector fila (π P) y con vector columna (Pᵀ πᵀ) (Eje 14)."""
    fila = matmul(np.atleast_2d(pi), P)                  # 1×n · n×n = 1×n
    columna = matmul(P.T, np.atleast_2d(pi).T)           # n×n · n×1 = n×1
    return fila, columna, float(np.abs(fila.ravel() - columna.ravel()).max())


def propiedades_cuadrada(P):
    """Solo una matriz cuadrada n×n puede elevarse a potencias: P^0 = I, P^1 = P (Eje 15)."""
    try:
        matpow(np.ones((2, 3)) / 3, 2); rechaza = False
    except ValueError:
        rechaza = True
    vals = np.linalg.eigvals(P)
    return {"forma": P.shape, "P0_es_I": bool(np.allclose(matpow(P, 0), np.eye(len(P)))),
            "traza": float(np.trace(P)), "det": float(np.linalg.det(P)),
            "suma_autovalores": float(np.real(vals.sum())), "rechaza_no_cuadrada": rechaza}


def propiedades_producto(pi, P, Q):
    """El producto matricial es asociativo pero NO conmutativo (Eje 16)."""
    AB, BA = matmul(P, Q), matmul(Q, P)
    izq = matmul(matmul(np.atleast_2d(pi), P), P); der = matmul(np.atleast_2d(pi), matmul(P, P))
    return {"no_conmutativo": float(np.abs(AB - BA).max()), "asociativo": float(np.abs(izq - der).max()),
            "operaciones_4x4": len(P) ** 3}


def validadores_con_ejemplos():
    """Los validadores aceptan lo correcto y rechazan lo incorrecto (Eje 17)."""
    casos = [
        ("vector π⁽⁰⁾ = (0, 1, 0, 0)", "vector", cfg.PI0),
        ("vector (0.5, 0.6, −0.1, 0)", "vector", np.array([0.5, 0.6, -0.1, 0])),
        ("vector (0.3, 0.3, 0.3, 0.3)", "vector", np.array([0.3, 0.3, 0.3, 0.3])),
        ("matriz P del caso", "matriz", cfg.P),
        ("P con fila Premium sumando 1.05", "matriz", cfg.P + np.array([[0, 0, 0, 0]] * 3 + [[0.05, 0, 0, 0]])),
        ("matriz 2×3", "matriz", np.ones((2, 3)) / 3),
    ]
    out = []
    for nombre, tipo, v in casos:
        ok = es_vector_probabilidad(v) if tipo == "vector" else es_estocastica(v)
        out.append((nombre, tipo, ok))
    return out


# ---------------- Bloque V · Ejes 18-20 ----------------
def existencia_unicidad(P):
    """Perron-Frobenius para P regular: λ1 = 1 es simple y |λk| < 1 para k ≥ 2,
    por eso π existe, es única y es límite de π⁽ᵗ⁾ desde cualquier π⁽⁰⁾ (Eje 20)."""
    vals = np.linalg.eigvals(P)
    orden = np.argsort(-np.abs(vals))
    return vals[orden]


def olvido_del_inicio(P, tiempos=(0, 1, 3, 6, 12, 16, 24, 50)):
    """Distancia de variación total máxima entre las trayectorias de 4 inicios distintos (Eje 20)."""
    inicios = [np.eye(4)[0], np.eye(4)[1], np.eye(4)[3], np.full(4, .25)]
    pi = estacionaria_sistema(P)
    T = max(tiempos)
    trays = [trayectoria_distribucion(v, P, T) for v in inicios]
    out = []
    for t in tiempos:
        filas = np.array([tr[t] for tr in trays])
        dist_entre = max(0.5 * np.abs(filas[a] - filas[b]).sum() for a in range(4) for b in range(4))
        dist_pi = max(0.5 * np.abs(f - pi).sum() for f in filas)
        out.append((t, float(dist_entre), float(dist_pi)))
    return out, matpow(P, 50)


# ---------------- Matriz de trazabilidad ----------------
TRAZABILIDAD = [
    (1, "Variables aleatorias", "X_t: Ω → S; R = g(X_t)", "ejes.espacio_muestral_dos_meses", "Eje 1 · Ω y variables", "test_espacio_muestral_marginal_es_pi"),
    (2, "Distribución de una V.A. finita", "p_R(r) ≥ 0, Σ p_R(r) = 1", "variables.esperanza · ejes.pmf_valida", "Lámina 7 · PMF del ingreso", "test_pmf_de_funcion_suma_uno"),
    (3, "Esperanza (3a juego justo, 3b media)", "E[R] = Σ r p(r); ventaja = E[G] − c", "variables.juego_justo · ejes.media_empirica_vs_teorica", "Láminas 7 y 8", "test_propiedades_esperanza_varianza"),
    (4, "Varianza y desviación", "Var = E[R²] − E[R]²; σ = √Var", "ejes.varianza_dos_formas", "Lámina 7 · Var y σ", "test_varianza_dos_formas"),
    (5, "Distribución conjunta", "p(i,j) = π_i P_ij", "variables.conjunta_transicion", "Lámina 9 · tabla conjunta", "test_conjunta_marginales_y_dependencia"),
    (6, "Independencia", "indep. ⇔ p(i,j) = p_i p_j; Cov = 0 ⇏ indep.", "variables.son_independientes · ejes.independientes_dos_clientes", "Lámina 9 · factorización", "test_independencia_implica_factorizacion_y_cov_cero"),
    (7, "Funciones de una V.A.", "Y = g(R); E[g(R)] = Σ g(r) p(r)", "variables.pmf_de_funcion", "Lámina 7 · PMF de Y", "test_pmf_de_funcion_suma_uno"),
    (8, "V.A. discretas en general", "T ~ Geom(1 − P_ii), soporte {1, 2, …}", "ejes.permanencia_geometrica", "Eje 8 · meses seguidos en Premium", "test_permanencia_geometrica"),
    (9, "V.A. continuas", "H | plan ~ Exp(m); f(h) = Σ w_k e^(−h/m_k)/m_k", "variables.fda_exponencial", "Lámina 9 · horas H", "test_transformada_inversa_exponencial"),
    (10, "FDA", "F(x) = P(X ≤ x); KS D_n = sup|F_n − F|", "variables.fda_discreta · variables.ks_estadistico", "Lámina 9 · Figura FDA", "test_contraste_discreta_continua"),
    (11, "Teorema del Límite Central", "R̄_n ≈ N(μ, σ²/n)", "asintotica.tlc_promedios · ejes.cobertura_tlc", "Lámina 10 · TLC", "test_cobertura_tlc"),
    (12, "Ley de los Grandes Números", "R̄_n → μ, sin compensar rachas", "asintotica.lgn_cadena · ejes.lgn_sin_compensacion", "Lámina 10 · LGN", "test_lgn_frecuencias_convergen_a_pi · test_lgn_sin_compensacion"),
    (13, "Principios y técnicas de aleatoriedad", "PCG64, semilla 2026, transformada inversa", "ejes.generador_y_muestreo · markov.simular_cadena", "Eje 13 · generador y muestreo", "test_simulacion_reproducible_con_semilla · test_generador_reproducible"),
    (14, "Vectores y matrices", "π fila (1×n) · P; columna Pᵀπᵀ", "ejes.fila_vs_columna", "Eje 14 · fila y columna", "test_fila_igual_columna"),
    (15, "Matrices cuadradas", "P ∈ ℝ^(n×n); P⁰ = I; Pᵗ", "algebra.matpow · ejes.propiedades_cuadrada", "Eje 15 · matriz cuadrada", "test_matpow_semigrupo · test_cuadrada"),
    (16, "Multiplicación de matrices", "C_ij = Σ_k A_ik B_kj", "algebra.matmul · ejes.propiedades_producto", "Lámina 4 · producto propio vs NumPy", "test_matmul_coincide_con_numpy · test_producto_asociativo_no_conmutativo"),
    (17, "Vectores de prob. y matrices estocásticas", "π_i ≥ 0, Σπ_i = 1; P_ij ≥ 0, Σ_j P_ij = 1", "algebra.es_vector_probabilidad · algebra.es_estocastica", "Eje 17 · validadores", "test_validadores_rechazan_invalidos"),
    (18, "Matriz de transición", "P_ij = P(X_{t+1} = j | X_t = i)", "config.P · markov.estimar_P", "Lámina 4 · matriz P", "test_estimador_mle_recupera_P"),
    (19, "Distribución de estados", "π⁽ᵗ⁾ = π⁽⁰⁾ Pᵗ", "markov.distribucion", "Lámina 5 · dinámica", "test_pi_t_es_vector_probabilidad"),
    (20, "Regularidad y estacionaria", "Pᵏ > 0; πP = π; |λ₂| < 1", "markov.es_regular · markov.estacionaria_sistema", "Lámina 6 · equilibrio y olvido del inicio", "test_regularidad_y_convergencia_desde_cualquier_inicio · test_olvido_del_inicio"),
]


def resumen_ejes():
    """Resumen en consola (comando `python -m markov_streaming ejes`)."""
    P = cfg.P
    pi = estacionaria_sistema(P)
    print("Evidencia complementaria de los 20 ejes (semillas derivadas de 2026)")
    print("-" * 66)
    fil = espacio_muestral_dos_meses(pi, P)
    print(f"Eje 1   |Ω| = {len(fil)} resultados; Σ P(ω) = {sum(f['P(ω)'] for f in fil):.4f}")
    v = varianza_dos_formas(cfg.INGRESO, pi)
    print(f"Eje 4   Var(R) por definición = {v['Var (definición)']:.2f}; por atajo = {v['Var (atajo)']:.2f}")
    ind = independientes_dos_clientes(pi)
    print(f"Eje 6   dos clientes distintos: independientes = {ind['indep']}, Cov = {ind['cov']:.2e}")
    g = permanencia_geometrica(P)
    print(f"Eje 8   meses seguidos en Premium: E teórico = {g['E_teo']:.2f}, simulado = {g['E_emp']:.2f}")
    l = lgn_sin_compensacion(cfg.INGRESO, pi)
    print(f"Eje 12  P(inactivo) = {l['p_inactivo']:.3f}; tras 3 inactivos seguidos = {l['p_tras_racha']:.3f} (no hay compensación)")
    m = generador_y_muestreo(pi)
    print(f"Eje 13  generador {m['generador']}; reproducible = {m['misma_semilla_iguales']}; KS transformada inversa = {m['ks_exponencial']:.4f}")
    _, _, d = fila_vs_columna(pi, P)
    print(f"Eje 14  |πP − (Pᵀπᵀ)ᵀ| = {d:.1e}")
    o, _ = olvido_del_inicio(P)
    print(f"Eje 20  distancia entre inicios: t=0 → {o[0][1]:.2f}; t=16 → {o[5][1]:.4f}; t=50 → {o[-1][1]:.1e}")
