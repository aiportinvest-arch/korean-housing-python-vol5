"""Capítulo 2, probar el método de veredicto: repite las pruebas de
familia T2a (columnas alineadas) y T2n (casi nula) de C01 con el
tamaño registrado (R=500, B=999).

Mismo orden que las ramas T2a/T2n de run9.run_task (buscar la raíz
-> revisar la población -> null_run). Se compara con lo guardado
(52/500 y 23/500). Toma unos minutos.
"""
import json
import os
import sys
import time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina antes AIPORT_ROOT (raíz de la app)."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np                 # noqa: E402
import pandas as pd                # noqa: E402
from scipy.optimize import brentq  # noqa: E402
import core9 as K                  # noqa: E402
import q1a as Q                    # noqa: E402

RES = B9 / "results9_gcp/1a/results9/main_1a/C01_kr"
R = int(os.environ.get("CH02_R", K.R_NULL))
B = int(os.environ.get("CH02_B", K.B_NULL))
kr = pd.read_csv(B9 / "data9/frozen/kr_m.csv", index_col=0,
                 parse_dates=True)
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI",
        "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
print(f"mundos R = {R}, historias por mundo B = {B} "
      "(registrado R=500, B=999)")


def stored(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


# T2a: igualar las medias log reales y sumar delta a las casas para
# que las nueve diferencias poblacionales sean +vara (0.005)
t0 = time.time()
th = brentq(lambda t: f.pop_d({"a": t})[0] - f.yard[0], -0.2, 0.2,
            xtol=1e-14, rtol=1e-13, maxiter=500)
pop = f.pop_d({"a": th})
sv = stored("T2a.json")
print(f"\n[T2a columnas alineadas] theta_a = {th:.6e} "
      f"(guardado {sv['theta']['a']:.6e})")
print(f"  d poblacional, rango en nueve celdas [{pop.min():.12f}, "
      f"{pop.max():.12f}]")
out = f.null_run({"a": th}, pop, R, B, tag=900)
print(f"  mundos con etiqueta falsa en la familia {out['events']}/{R} "
      f"= {out['rate']:.3f}, CP95 [{out['cp95'][0]:.3f}, "
      f"{out['cp95'][1]:.3f}]")
print(f"  signo equivocado {out['wrong_direction']}, anomalía "
      f"{out['flag_anomaly']}  ({time.time() - t0:.0f} s)")
print(f"  guardado: {sv['events']}/{sv['R']} = {sv['rate']}, signo "
      f"equivocado {sv['wrong_direction']}, anomalía "
      f"{sv['flag_anomaly']}")

# T2n: casas = casa0 + ruido, comparadores = casa0 + delta + ruido;
# hallar delta con máx. |d poblacional| de la familia = vara
t0 = time.time()
grid = np.linspace(-0.05, 0.05, 121)
mx = np.array([np.max(np.abs(f.pop_d({"n": t}))) for t in grid])
i0 = int(np.argmin(mx))
j = next(k for k in range(i0, len(grid)) if mx[k] > f.yard.min())
thn = brentq(
    lambda t: np.max(np.abs(f.pop_d({"n": t}))) - f.yard.min(),
    grid[i0], grid[j], xtol=1e-14, rtol=1e-13, maxiter=500)
popn = f.pop_d({"n": thn})
print(f"\n[T2n casi nula] mínimo en la rejilla de máx|d|/vara = "
      f"{mx[i0] / f.yard.max():.4f}, theta_n = {thn:.6e}")
print("  d poblacional (pp):", np.round(popn * 100, 3).tolist())
outn = f.null_run({"n": thn}, popn, R, B, tag=950)
svn = stored("T2n.json")
print(f"  mundos con etiqueta falsa en la familia {outn['events']}/{R} "
      f"= {outn['rate']:.3f}, signo equivocado "
      f"{outn['wrong_direction']}  ({time.time() - t0:.0f} s)")
print(f"  guardado: {svn['events']}/{svn['R']} = {svn['rate']}, signo "
      f"equivocado {svn['wrong_direction']}")
print("\nRegla de anomalía: más de 33 de 500 (core9.null_summary). "
      f"T2a tiene {out['events']} > 33 -> señal,\nse mantiene el "
      "veredicto (regla del paquete 1a)")
