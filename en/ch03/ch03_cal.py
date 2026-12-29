"""Chapter 3, calibrated critical value: recompute c_cal of the C02
mid/mid family from the column-aligned generator (500 calibration
worlds, seed 2000) and validate it on 500 worlds with another seed
(3000). Same order as the T2cal branch of run9b.run_task.
Compared with the stored values (T2cal.json: c_cal 2.2105, 26/500).
Takes a few minutes. CH03_R lowers the number of worlds.
"""
import json
import os
import sys
import time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) first."); sys.exit(1)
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
print(f"family {f.name}, cells {f.cells}")
print(f"yardstick {f.yard.tolist()}, {R} calibration and {R} "
      f"validation worlds, B = {B} in each")

t0 = time.time()
th = brentq(lambda t: f.pop_d({"a": t})[0] - f.yard[0], -0.2, 0.2,
            xtol=1e-14, rtol=1e-13, maxiter=500)
pop, chk = f.pop_check({"a": th})
print(f"[generator] column aligned, theta_a = {th:.6e} "
      f"(stored {sv['theta']['a']:.6e})")
print(f"  population d = {np.round(pop, 12).tolist()}, "
      f"{chk['method']}")

S, ni = KB.cal_worlds(f, {"a": th}, pop, 0, R, B)
c_cal, info = KB.cal_quantile(S, ni)
S = np.array(S)
print("[calibration] S_r = max_i (|d_i| - yard)/s_i per world: median"
      f" {info['q50']:.4f} (stored {sv['cal_info']['q50']:.4f})")
print(f"  95% quantile (higher) c_cal = {c_cal:.4f} "
      f"(stored {sv['c_cal']:.4f})  ({time.time() - t0:.0f} s)")
print("  worlds with S_r > 0 (the point estimate alone passed the "
      f"yardstick) {np.mean(S > 0):.1%}")
for q in (0.5, 0.8, 0.9, 0.95, 0.99):
    print(f"    quantile {q:.2f}: "
          f"{np.quantile(S, q, method='higher'):.4f}")

t0 = time.time()
ev, wrong = KB.val_worlds(f, {"a": th}, pop, c_cal, 0, R, B)
v = KB.val_summary(ev, wrong, R)
print(f"[validation] {R} worlds, seed 3000: false labels "
      f"{v['events']}/{R} = {v['rate']:.3f}")
print(f"  CP95 [{v['cp95'][0]:.3f}, {v['cp95'][1]:.3f}], wrong "
      f"direction {v['wrong_direction']}, anomaly "
      f"{v['flag_anomaly']}  ({time.time() - t0:.0f} s)")
print(f"  stored: {sv['validation']['events']}/"
      f"{sv['validation']['R']} = {sv['validation']['rate']}, wrong "
      f"direction {sv['validation']['wrong_direction']}")

# same validation worlds without calibration (c = c_boot only)
ev0, w0 = KB.val_worlds(f, {"a": th}, pop, 0.0, 0, R, B)
print("[comparison] same worlds, c_floor = 0 (bootstrap value only): "
      f"false labels {ev0}/{R} = {ev0 / R:.3f}")
