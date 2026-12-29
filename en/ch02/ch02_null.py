"""Chapter 2, testing the verdict method: re-run the T2a (column
aligned) and T2n (near null) family tests of C01 at the registered
size (R=500, B=999).

Same order as the T2a/T2n branches of run9.run_task (root finding ->
population check -> null_run). Compared with the stored results
(52/500 and 23/500). Takes a few minutes.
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
import q1a as Q                    # noqa: E402

RES = B9 / "results9_gcp/1a/results9/main_1a/C01_kr"
R = int(os.environ.get("CH02_R", K.R_NULL))
B = int(os.environ.get("CH02_B", K.B_NULL))
kr = pd.read_csv(B9 / "data9/frozen/kr_m.csv", index_col=0,
                 parse_dates=True)
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI",
        "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
print(f"worlds R = {R}, histories per world B = {B} "
      "(registered R=500, B=999)")


def stored(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


# T2a: equalise real log means, add delta to houses so that all nine
# population gaps equal +yardstick (0.005)
t0 = time.time()
th = brentq(lambda t: f.pop_d({"a": t})[0] - f.yard[0], -0.2, 0.2,
            xtol=1e-14, rtol=1e-13, maxiter=500)
pop = f.pop_d({"a": th})
sv = stored("T2a.json")
print(f"\n[T2a column aligned] theta_a = {th:.6e} "
      f"(stored {sv['theta']['a']:.6e})")
print(f"  population d, range over nine cells [{pop.min():.12f}, "
      f"{pop.max():.12f}]")
out = f.null_run({"a": th}, pop, R, B, tag=900)
print(f"  worlds with a false family label {out['events']}/{R} = "
      f"{out['rate']:.3f}, CP95 [{out['cp95'][0]:.3f}, "
      f"{out['cp95'][1]:.3f}]")
print(f"  wrong direction {out['wrong_direction']}, anomaly "
      f"{out['flag_anomaly']}  ({time.time() - t0:.0f} s)")
print(f"  stored: {sv['events']}/{sv['R']} = {sv['rate']}, wrong "
      f"direction {sv['wrong_direction']}, anomaly "
      f"{sv['flag_anomaly']}")

# T2n: houses = house0 + noise, comparators = house0 + delta + noise;
# find delta so that the family max |population d| = yardstick
t0 = time.time()
grid = np.linspace(-0.05, 0.05, 121)
mx = np.array([np.max(np.abs(f.pop_d({"n": t}))) for t in grid])
i0 = int(np.argmin(mx))
j = next(k for k in range(i0, len(grid)) if mx[k] > f.yard.min())
thn = brentq(
    lambda t: np.max(np.abs(f.pop_d({"n": t}))) - f.yard.min(),
    grid[i0], grid[j], xtol=1e-14, rtol=1e-13, maxiter=500)
popn = f.pop_d({"n": thn})
print(f"\n[T2n near null] grid minimum of max|d|/yardstick = "
      f"{mx[i0] / f.yard.max():.4f}, theta_n = {thn:.6e}")
print("  population d (pp):", np.round(popn * 100, 3).tolist())
outn = f.null_run({"n": thn}, popn, R, B, tag=950)
svn = stored("T2n.json")
print(f"  worlds with a false family label {outn['events']}/{R} = "
      f"{outn['rate']:.3f}, wrong direction "
      f"{outn['wrong_direction']}  ({time.time() - t0:.0f} s)")
print(f"  stored: {svn['events']}/{svn['R']} = {svn['rate']}, wrong "
      f"direction {svn['wrong_direction']}")
print("\nAnomaly rule: more than 33 of 500 (core9.null_summary). "
      f"T2a has {out['events']} > 33 -> flagged,\nverdict kept "
      "(rule of bundle 1a)")
