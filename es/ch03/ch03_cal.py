"""Capítulo 3, valor crítico calibrado: recalcula c_cal de la
familia C02 media/medio con el generador de columnas alineadas (500
mundos de calibración, semilla 2000) y lo valida en 500 mundos con
otra semilla (3000). Orden de la rama T2cal de run9b.run_task.
Se compara con lo guardado (T2cal.json: c_cal 2.2105, 26/500).
Toma unos minutos. CH03_R reduce el número de mundos.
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
import core9b as KB                # noqa: E402
import q1b_i as Q                  # noqa: E402

R = int(os.environ.get("CH03_R", KB.R_CAL)); B = K.B_NULL
df = pd.read_csv(B9 / "data9/frozen/kr_1bi.csv", index_col=0,
                 parse_dates=True)
f = Q.make_c02(df, "kr", 1, 1)
sv = json.loads((B9 / "results9_gcp/1b_i_a/results9/main_1b_i_a/"
                 "C02_kr_r1_c1/T2cal.json").read_text(encoding="utf-8"))
print(f"familia {f.name}, celdas {f.cells}")
print(f"vara {f.yard.tolist()}, {R} mundos de calibración y {R} "
      f"de validación, B = {B} en cada uno")

t0 = time.time()
th = brentq(lambda t: f.pop_d({"a": t})[0] - f.yard[0], -0.2, 0.2,
            xtol=1e-14, rtol=1e-13, maxiter=500)
pop, chk = f.pop_check({"a": th})
print(f"[generador] columnas alineadas, theta_a = {th:.6e} "
      f"(guardado {sv['theta']['a']:.6e})")
print(f"  d poblacional = {np.round(pop, 12).tolist()}, "
      f"{chk['method']}")

S, ni = KB.cal_worlds(f, {"a": th}, pop, 0, R, B)
c_cal, info = KB.cal_quantile(S, ni)
S = np.array(S)
print("[calibración] S_r = max_i (|d_i| - vara)/s_i por mundo: "
      f"mediana {info['q50']:.4f} (guardado "
      f"{sv['cal_info']['q50']:.4f})")
print(f"  cuantil 95% (higher) c_cal = {c_cal:.4f} "
      f"(guardado {sv['c_cal']:.4f})  ({time.time() - t0:.0f} s)")
print("  mundos con S_r > 0 (la sola estimación puntual pasó la "
      f"vara) {np.mean(S > 0):.1%}")
for q in (0.5, 0.8, 0.9, 0.95, 0.99):
    print(f"    cuantil {q:.2f}: "
          f"{np.quantile(S, q, method='higher'):.4f}")

t0 = time.time()
ev, wrong = KB.val_worlds(f, {"a": th}, pop, c_cal, 0, R, B)
v = KB.val_summary(ev, wrong, R)
print(f"[validación] {R} mundos, semilla 3000: etiquetas falsas "
      f"{v['events']}/{R} = {v['rate']:.3f}")
print(f"  CP95 [{v['cp95'][0]:.3f}, {v['cp95'][1]:.3f}], signo "
      f"equivocado {v['wrong_direction']}, anomalía "
      f"{v['flag_anomaly']}  ({time.time() - t0:.0f} s)")
print(f"  guardado: {sv['validation']['events']}/"
      f"{sv['validation']['R']} = {sv['validation']['rate']}, signo "
      f"equivocado {sv['validation']['wrong_direction']}")

# mismos mundos sin calibración (c = solo c_boot)
ev0, w0 = KB.val_worlds(f, {"a": th}, pop, 0.0, 0, R, B)
print("[comparación] mismos mundos, c_floor = 0 (solo bootstrap): "
      f"etiquetas falsas {ev0}/{R} = {ev0 / R:.3f}")
