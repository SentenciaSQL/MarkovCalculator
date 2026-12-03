"""Interfaz de línea de comandos.

Uso:
    python -m markov_streaming resumen            # resultados analíticos y de simulación
    python -m markov_streaming graficos -o resultados/figuras
    python -m markov_streaming todo --semilla 2026
    python -m markov_streaming distribucion --t 12 --pi0 0 1 0 0
    python -m markov_streaming ejes               # evidencia complementaria de los 20 ejes
"""
import argparse
import json
import os

import numpy as np

from . import config as cfg
from .analisis import ejecutar
from .markov import distribucion


def _fmt(v):
    return "[" + ", ".join(f"{x:.4f}" for x in v) + "]"


def resumen(res):
    e = res["estados"]
    print("=" * 66)
    print(" Modelo de Markov: clientes entre planes de streaming (mensual)")
    print("=" * 66)
    print("Estados:", ", ".join(e))
    print("P estocástica por filas:", res["P_estocastica"], "| |matmul - numpy| =", f"{res['matmul_vs_numpy']:.1e}")
    print(f"Regular: {res['regular']} (P^{res['k_regular']} > 0)  | λ2 = {res['lambda2']:.4f}  | t_mezcla(1%) = {res['t_mezcla']} meses")
    print(f"Escalera de planes (con ceros): regular con k = {res['escalera_k']}; π = {_fmt(res['escalera_pi'])}")
    print("π estacionaria (sistema):  ", _fmt(res["pi"]))
    print("π estacionaria (espectral):", _fmt(res["pi_espectral"]))
    print("Tiempo medio de retorno 1/π:", _fmt(res["retorno_medio"]))
    for t, v in res["pi_t"].items():
        print(f"  π({t:>2}) = {_fmt(v)}")
    print(f"E[R] = {res['ER']:.4f}  Var(R) = {res['VarR']:.4f}  σ = {res['sdR']:.4f}  | media empírica = {res['media_empirica']:.4f}")
    c = res["campana"]
    print(f"Campaña upgrade (costo {cfg.COSTO_CAMPANA}): ventaja 1 mes = {c['ventaja_1m']:+.3f}; 12 meses = {c['ventaja_12m']:+.3f} USD")
    print(f"Cov(R_t, R_t+1) = {res['cov_Rt_Rt1']:.3f} (ρ = {res['corr_Rt_Rt1']:.3f}); independientes: {res['indep'][0]}")
    print(f"Ejemplo Cov=0: Cov(D, D²) = {res['cov_cero']['cov']:.3f}, independientes: {res['cov_cero']['indep'][0]}")
    print(f"Y = g(R) utilidad neta: E[Y] = {res['EY']:.4f}")
    print(f"Horas diarias H: media teórica {res['H_media_teo']:.3f} vs empírica {res['H_media_emp']:.3f}; KS = {res['H_ks']:.4f}; P(H>3) = {res['H_P_mas_3h']:.3f}")
    print(f"LGN: promedio final = {res['lgn_prom'][-1]:.4f}; frecuencias = {_fmt(res['lgn_frec'])}")
    for m, v in res["tlc"].items():
        print(f"TLC n={m:>2}: media {v.mean():.3f}, de {v.std():.3f} (teórica {res['sdR']/np.sqrt(m):.3f})")
    print(f"Monte Carlo: pendiente log-log del error = {res['mc_pendiente']:.3f} (teórica -0.5)")
    print(f"MLE de P: error máximo = {res['P_hat_err']:.4f}")
    o = res["orden2"]
    print(f"Prueba de Markov: P(permanecer | estable) = {o['perm_si_estable']:.3f} vs | recién cambió = {o['perm_si_cambio']:.3f}")


def a_json(res):
    claves = ["semilla", "estados", "P", "pi", "pi_espectral", "autovalores", "lambda2", "t_mezcla", "k_regular",
              "retorno_medio", "ER", "VarR", "sdR", "media_empirica", "campana", "cov_Rt_Rt1", "corr_Rt_Rt1",
              "EY", "H_media_teo", "H_media_emp", "H_ks", "H_P_mas_3h", "lgn_frec", "mc", "mc_pendiente",
              "P_hat", "P_hat_err", "sens_churn", "orden2", "traj", "ER_t", "ingreso"]
    out = {}
    for k in claves:
        v = res[k]
        out[k] = v.tolist() if isinstance(v, np.ndarray) else v
    out["pi_t"] = {str(t): v.tolist() for t, v in res["pi_t"].items()}
    out["iniciales"] = {k: v.tolist() for k, v in res["iniciales"].items()}
    out["lgn_prom_muestra"] = {str(n): float(res["lgn_prom"][n - 1]) for n in (10, 30, 100, 300, 1000, 3000, 10000, len(res["lgn_prom"])) if n <= len(res["lgn_prom"])}
    out["tlc"] = {str(m): {"media": float(v.mean()), "de": float(v.std()),
                            "hist": np.histogram(v, bins=30)[0].tolist(),
                            "bordes": np.histogram(v, bins=30)[1].tolist()} for m, v in res["tlc"].items()}
    out["tlc_markov12"] = {"media": float(res["tlc_markov12"].mean()), "de": float(res["tlc_markov12"].std())}
    out["cov_cero"] = {"cov": res["cov_cero"]["cov"], "independientes": res["cov_cero"]["indep"][0]}
    out["contra"] = {"absorbente_pi50": res["contra"]["absorbente_pi50"].tolist()}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="markov_streaming", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["resumen", "graficos", "todo", "distribucion", "ejes"])
    ap.add_argument("--semilla", type=int, default=cfg.SEMILLA)
    ap.add_argument("--rapido", action="store_true", help="menos réplicas (para pruebas)")
    ap.add_argument("-o", "--salida", default="resultados")
    ap.add_argument("--t", type=int, default=12)
    ap.add_argument("--pi0", type=float, nargs=4, default=list(cfg.PI0))
    a = ap.parse_args(argv)

    if a.comando == "distribucion":
        print(f"π({a.t}) =", _fmt(distribucion(np.array(a.pi0), cfg.P, a.t)))
        return
    if a.comando == "ejes":
        from .ejes import resumen_ejes
        resumen_ejes()
        return
    res = ejecutar(a.semilla, a.rapido)
    if a.comando in ("resumen", "todo"):
        resumen(res)
    if a.comando in ("graficos", "todo"):
        os.environ.setdefault("MPLBACKEND", "Agg")
        from .graficos import generar_todos
        generar_todos(res, os.path.join(a.salida, "figuras"))
        with open(os.path.join(a.salida, "resultados.json"), "w", encoding="utf-8") as f:
            json.dump(a_json(res), f, ensure_ascii=False, indent=1)
        print(f"Figuras y resultados.json guardados en {a.salida}/")


if __name__ == "__main__":
    main()
