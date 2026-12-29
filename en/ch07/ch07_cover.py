# ch07_cover.py: chapter 7, real data. Rerun the regret upper bound
# (regret_bound) and its coverage check (regret_coverage), cut down.
# Full run: regret_bound B=4,999; regret_coverage R=500 worlds x B=999.
# Here: B=199, and R=40 x B=99.
# Fewer draws make the numbers move. They are printed beside the stored
# values (bfix regret.json) to compare size only.
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_i as Q

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
rs = json.loads((ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_a/C06r_kr/regret.json").read_text(encoding="utf-8"))
fr = Q.make_c06(df, "kr", regret=True)

t0 = time.time()
r, U, c = Q.regret_bound(fr, B=199)
print(f"regret_bound B=199: c_up = {c:.3f} (stored {rs['c_up']:.3f}),"
      f" {time.time() - t0:.1f} s")
print(f"  cells with bound < yardstick {int((U < fr.yard).sum())}/75"
      f" (stored {int((np.array(rs['upper']) < 0.0025).sum())}/75)")
i = fr.cells.index("g6.5-w0.2")
print(f"  lowest-bound cell g6.5, 20%: regret {r[i]*100:.2f}, bound"
      f" {U[i]*100:.2f} pp (stored {rs['upper'][i]*100:.2f})")

t0 = time.time()
p0 = fr.pop_d({}, 0); p1 = fr.pop_d({}, 1)
print(f"population regret (2 long paths of {K.LONG:,} months): max gap /"
      f" yardstick = {np.max(np.abs(p0 - p1)) / 0.0025:.3f} "
      f"(stored {rs['coverage']['two_path_maxdiff_over_yard']:.3f}),"
      f" {time.time() - t0:.1f} s")
pop = (p0 + p1) / 2
for gg in ("1.0", "4.0", "6.5"):
    row = [pop[fr.cells.index(f'g{gg}-w{w}')] * 100 for w in ("0.0", "0.05", "0.1", "0.15", "0.2")]
    print(f"  g {gg}: population regret " + " ".join(f"{x:.2f}" for x in row))

t0 = time.time()
cv = Q.regret_coverage(fr, R=40, B=99)
print(f"regret_coverage R=40, B=99: coverage {cv['cover_rate']:.3f}, CP95 (miss)"
      f" [{cv['cp95_miss'][0]:.3f}, {cv['cp95_miss'][1]:.3f}], "
      f"\n  by risk aversion {cv['cover_rate_by_gamma']}, {time.time() - t0:.1f} s")
print(f"stored (R=500, B=999): coverage {rs['coverage']['cover_rate']:.3f}, rule 0.95"
      f" -> publish 'within allowed loss' {rs['verdict_valid']}")
