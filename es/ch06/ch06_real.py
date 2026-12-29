"""Capítulo 6, datos reales: llama a q1b_ii2.breakeven2 (libro v2 _win2)
en solo lectura y recalcula las seis celdas C05v2 con el panel kr_1bii.
Mismas entradas, semillas (rng_for(45, 2, número de celda)), repeticiones
(B=1,999) y Bonferroni (6 celdas) que run9c2.c05_main (líneas 64-76):
p(h), h*, intervalo y etiqueta, comparados con el c05main.json guardado
(corrida principal del paquete 1b-ii v2). El ejecutor no se importa;
solo se copian unas líneas.
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch06_real.py [B]"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L
import q1b_ii2 as L2

B = int(sys.argv[1]) if len(sys.argv) > 1 else 1999
R9 = ROOT / "book9_realestate"
SAVED = R9 / "results9_gcp" / "1b_ii_v2" / "results9" / "main_1b_ii_v2"
df = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
n = len(df)
SERIES = ("H_CAP_APT", "H_NONCAP_APT", "H_DETACHED")
CELLS = [f"C05v2_{h}_{c}" for h in SERIES for c in L2.RES_CASES]  # run9c2.py line 33
NB = len(CELLS)
NAME = {"H_CAP_APT": "Deptos. región capital", "H_NONCAP_APT": "Deptos. resto del país",
        "H_DETACHED": "Casas unifamiliares"}


def c05_cols(h):                              # run9c.py lines 116-119
    return np.column_stack([df[f"P_{h}"], df[f"RY_{h}"], df["CASH"], df["CPI"], df["RATE"], np.zeros(n), np.zeros(n), np.zeros(n)])


def stat(Z, adj, res_m):                      # run9c2.py lines 55-57
    cols, _ = L._cols(Z, None)
    return L2.breakeven2(cols, adj, res_m)


def txt(h):
    return "no en 20 a" if h > L2.HMAX else f"{int(h)} a"


print(f"kr_1bii {n} meses, B = {B}, celdas Bonferroni {NB},"
      f" cuantiles [{0.025 / NB:.5f}, {1 - 0.025 / NB:.5f}]")
lab_es = {"shorter_than_5y": "menos de 5 a",
          "longer_than_5y": "más de 5 a", "uncertain": "incierto"}
for ci, name in enumerate(CELLS):
    t0 = time.time()
    h, case = name.split("_", 1)[1].rsplit("_", 1)
    adj, res_m = L2.ADJ[h], L2.RES_CASES[case]
    Z = c05_cols(h)
    hs, ps = stat(Z, adj, res_m)
    idx = K.sb_index(n, B, 12.0, K.rng_for(45, 2, ci))
    hb = np.array([stat(Z[i], adj, res_m)[0] for i in idx])
    lo, hi = np.quantile(hb, [0.025 / NB, 1 - 0.025 / NB], method="higher")
    lab = "shorter_than_5y" if hi < 5 else ("longer_than_5y" if lo > 5 else "uncertain")
    sv = json.loads((SAVED / name / "c05main.json").read_text(encoding="utf-8"))
    dp = float(np.nanmax(np.abs(ps - np.array(sv["p_by_h"], float))))
    print(f"\n{NAME[h]}, {'siempre alquilada' if res_m == 0 else 'habitar 2 a y alquilar'}"
          f" (zona ajustada {adj})  {time.time() - t0:.1f} s")
    print("  p(h) " + " ".join(f"{h_}:{ps[h_ - 1]:.2f}" for h_ in (1, 2, 3, 4, 5, 7, 10, 15, 20)))
    print(f"  h* {txt(hs)} (guardado {sv['h_star']})")
    print(f"  intervalo [{txt(lo)}, {txt(hi)}] (guardado {sv['interval']})")
    print(f"  etiqueta {lab_es[lab]} (guardada {lab_es[sv['label']]})")
    print(f"  fracción de historias sin cruce en 20 a {np.mean(hb > L2.HMAX):.3f}"
          f" (guardada {sv['boot_share_not_crossing']:.3f}), máx. dif. p(h) {dp:.1e}")
    vals, cnt = np.unique(hb, return_counts=True)
    print("  conteo de h* (6 mayores): " + ", ".join(f"{txt(v)}: {c}" for v, c in sorted(zip(vals, cnt), key=lambda t: -t[1])[:6]))

nw = [len(range(0, n - 1 - 12 * k)) for k in (1, 5, 10, 15, 20)]
print(f"\nventanas por plazo (1, 5, 10, 15, 20 a): {nw}\n"
      f"({n - 1} meses tras quitar el suavizado; {nw[-1]} inicios para"
      f" ventanas de 20 años = {nw[-1] / 12:.1f} años)")
