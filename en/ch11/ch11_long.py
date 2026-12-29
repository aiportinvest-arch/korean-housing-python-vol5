"""Chapter 11, real data: how far apart are the two long-path values
of the population statistic (relative to the yardstick)?
v1 = 1.2M months (make_k1), v2 = 4.8M months (make_k1_x4).
theta (price shift h) is read from the stored boundary-test JSON.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch11_long.py"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L
import q1b_ii2 as L2

BF = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9"
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
TOL = 0.25          # run9b.CE_POP_TOL: gap <= 0.25 x yardstick is ok
print(f"long path: v1 {K.LONG:,} months, v2 {4 * K.LONG:,} months\n"
      f"allowed gap between two paths = yardstick x {TOL}")

for h, nm in (("H_CAP_APT", "Capital-region apartments"),
              ("H_NONCAP_APT", "Non-capital apartments")):
    f1 = L.make_k1(df, h)
    f2 = L2.make_k1_x4(df, h)
    print(f"\n=== {nm}")
    print("  per test and version: theta (monthly price shift),\n"
          "  population d on path 0 and path 1, gap / yardstick")
    for kind in ("T0", "T1p", "T1m"):
        s1 = json.loads((BF / "bfix_1b_ii" / f"K1_{h}" / f"{kind}_0.json").read_text(encoding="utf-8"))
        s2 = json.loads((BF / "bfix_1b_ii_v2" / f"K1v2_{h}" / f"{kind}_0.json").read_text(encoding="utf-8"))
        row = f"  {kind:4s}"
        for f, s in ((f1, s1), (f2, s2)):
            t0 = time.time()
            th = s["theta"]["h"]
            a = f.pop_d({"h": th}, 0)[0]; b = f.pop_d({"h": th}, 1)[0]
            dev = abs(a - b) / f.yard[0]
            row += (f"\n    {'v1' if f is f1 else 'v2'} {th:+.6f}  "
                    f"({a:+.4f}, {b:+.4f})  {dev:.3f}{'*' if dev > TOL else ''}")
        row += (f"\n    stored gap v1 {s1['pop_check']['two_path_maxdiff_over_yard']:.3f},"
                f" v2 {s2['pop_check']['two_path_maxdiff_over_yard']:.3f}")
        print(row)
    print("  (* = above 0.25; v1 marks it imprecise)")
    # targets: T0 d = 0, T1p d = +yardstick, T1m d = -yardstick
print("\nA path 4 times longer should halve Monte Carlo error.")
