# ch09_real.py - Chapter 9, real data: the nine households of
# q1b_ib.make_c09 (HHFam) on the frozen panel kr_1bi.
# (1) recompute 15 point estimates d per household, compare with the
#     stored bfix result, count floor windows (floor_count)
# (2) s from B=199 (registered 4,999), intervals at risk aversion 4
#     with the stored calibrated c (Table 9-1)
# (3) cells with a positive estimate (Table 9-2), signs of all 135
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_ib as QB

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
BF = ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_b"
MN = ROOT / "book9_realestate/results9_gcp/1b_ib_ii/results9/main_1b_i_b"
pos, allsign, t0 = [], [], time.time()
print("per household: home equity share, LTV, V/D/F, max |d-stored|,\n"
      "floor windows (stored), c used; then gamma=4 at 5/10/20%\n"
      "[interval: stored c x B=199 s]")
for hs in QB.HS:
    for ltv in QB.LTV:
        f = QB.make_c09(df, "kr", hs, ltv)
        tag = f"C09_kr_h{int(hs*100)}_l{int(ltv*100)}"
        sv = json.loads((BF / tag / "main.json").read_text(encoding="utf-8"))
        fl_saved = json.loads((MN / tag / "main.json").read_text(encoding="utf-8")).get("nw_floor_windows")
        d = np.asarray(f.stat(f.X))
        D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), 199, f.L, K.rng_for(f.q, 0))]))
        s = D.std(0, ddof=1); c = sv["c_used"]
        cells = []
        for w in QB.W3:
            i = f.cells.index(f"g4.0-w{w}")
            cells.append(f"{d[i]*100:+.2f}[{(d[i]-c*s[i])*100:+.2f},{(d[i]+c*s[i])*100:+.2f}]")
        print(f"{hs:.0%} {ltv:>3.0%}  {f.V:.2f}/{f.D:.2f}/{f.F:.2f}   {np.max(np.abs(d-np.array(sv['d']))):.1e}       "
              f"{f.floor_count()}({fl_saved})        {c:.3f}  " + " ".join(cells))
        lab = [("better" if d[i] - c * s[i] >= 0.0025 else
                "worse" if d[i] + c * s[i] <= -0.0025 else "uncertain")
               for i in range(15)]
        assert set(sv["code"]) == {"uncertain_zero_in"}
        assert set(lab) == {"uncertain"}
        for i, cname in enumerate(f.cells):
            allsign.append(np.sign(d[i]))
            if d[i] > 0:
                pos.append((hs, ltv, cname, d[i]))
print(f"\nNine households x 15 cells = {len(allsign)} cells, all "
      f"'uncertain'\n(stored code and recomputed label). "
      f"{time.time()-t0:.1f} s")
print(f"Cells with a positive estimate: {len(pos)} (Table 9-2):")
for hs, ltv, cname, v in pos:
    print(f"  home {hs:.0%}, LTV {ltv:.0%}  {cname}  {v*100:+.3f} pp")
f = QB.make_c09(df, "kr", 0.7, 0.6)
print(f"Home 70%, LTV 60%: home value V = {f.V:.2f}, financial "
      f"F = {f.F:.2f}\n  exposure with 10% property fund "
      f"{f.V + 0.1 * f.F:.3f} (= {(f.V + 0.1 * f.F)*100:.1f}%)")
Hd, phi = K.desmooth(f.X[:, 3])
r6040 = 0.6 * f.X[1:, 0] + 0.4 * f.X[1:, 1]
print(f"Note: correlation of monthly returns, unsmoothed capital-region"
      f"\n  apartments (phi {float(phi):.3f}) and 60/40 = "
      f"{np.corrcoef(Hd, r6040)[0, 1]:+.3f}")
