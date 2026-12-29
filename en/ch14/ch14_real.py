"""Chapter 14, real data: call the numba tax functions and K4Fam of
q1b_ii and q1b_ii2 read-only. (1) compare taxes with ch14_try.py,
(2) recompute the nine cells of Table 14-1 from the frozen
kr_1bii.csv and compare with the stored results. Same procedure as
run9c2 'rulecalc' (B 999, seed rng_for(64, 0))."""
import json
import os
import sys
import time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd   # noqa: E402
import core9 as K                  # noqa: E402
import core9b as KB                # noqa: E402
import q1b_ii as L                 # noqa: E402
import q1b_ii2 as L2               # noqa: E402

EOK = L.EOK
PBR, PRT = L.PROP_BR, L.PROP_RT
CBR, CRT = L.CPT_BR, L.CPT_RT
c = L.consts()   # constant vector of the engine

# ---- 1. tax functions called directly
print("[1] taxes from the engine functions (KRW)")
print("  _acq1:", ", ".join(f"{p * 100:g}m {L._acq1(p * EOK):.2%}"
                            for p in (5, 6, 7.5, 9, 12)))
for P in (6, 12, 20):
    h = [L2._hold_tax2(P * EOK, P * EOK, reg, c[0], c[2], c[3],
                       c[4], c[5], PBR, PRT, CBR, CRT)
         for reg in (1, 2)]
    print(f"  _hold_tax2 {P * 100}m: reg1 {h[0]:,.0f}, "
          f"reg2 {h[1]:,.0f}")
for y in (1.8e7, 2.0e7, 2.0001e7, 2.5e7):
    tax = L2._rent_tax(y, c[7], c[8], L2.RENT_DED_V2, c[10],
                       c[11], c[15])
    print(f"  _rent_tax {y:,.0f}: {tax:,.0f}")
print("  _ltd(10,0,F) {:.2f}  _ltd(10,10,T) {:.2f}  "
      "_ltd(10,2,T) {:.2f}".format(L2._ltd(10, 0, False),
                                   L2._ltd(10, 10, True),
                                   L2._ltd(10, 2, True)))
print("  ADJ (adjustment-area assumption):", L2.ADJ)

# ---- 2. Table 14-1: nine K4 v2 cells
df = pd.read_csv(B9 / "data9" / "frozen" / "kr_1bii.csv",
                 index_col=0, parse_dates=True)
print(f"\n[2] kr_1bii {df.index[0]:%Y-%m} to {df.index[-1]:%Y-%m},"
      f" {len(df)} months -> {len(df) - 1 - 120} 10-year windows")
bf = B9 / "results9_gcp" / "bfix" / "results9" / "bfix_1b_ii_v2"
B = 999
NAMES = {"H_CAP_APT": "capital", "H_NONCAP_APT": "non-cap"}
rows = []
t0 = time.time()
for h, adj0 in (("H_CAP_APT", False), ("H_NONCAP_APT", False),
                ("H_CAP_APT", True)):
    for P in (6, 12, 20):
        f = L2.K4Fam(h, P * EOK, df)
        if adj0:
            f.adj = 0          # sensitivity: not designated
        g = K.rng_for(f.q, 0)
        d = f.stat(f.X)
        D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
        J = KB.judge_c(d, D, f.yard, 0.0)
        tag = (f"K4v2{'s' if adj0 else ''}_{h}_{P}"
               f"{'_adj0' if adj0 else ''}")
        S = json.loads((bf / tag / "rulecalc.json")
                       .read_text(encoding="utf-8"))
        nm = ("(sens) " if adj0 else "") + NAMES[h]
        rows.append((nm, P, J, S, f.flags()))
print(f"  computed in {time.time() - t0:.1f} s "
      f"(9 cells x {B} resamples x two ledgers)")
print(f"  {'cell':<20}{'d(pp)':>6}  {'interval':<16}code  | same")
for nm, P, J, S, fl in rows:
    same = (abs(J["d"][0] - S["d"][0]) < 1e-12
            and abs(J["lo"][0] - S["lo"][0]) < 1e-12
            and J["code"] == S["code"])
    print(f"  {nm + ' ' + str(P * 100) + 'm':<20}"
          f"{J['d'][0] * 100:>6.2f}  [{J['lo'][0] * 100:+.2f}, "
          f"{J['hi'][0] * 100:+.2f}]  {J['code'][0]}"
          f"  | {'yes' if same else 'no'}")
print("\n[3] ledger report (median real MIRR, 10-year windows;"
      "\n    p10 = 10th percentile)")
for nm, P, J, S, fl in rows:
    a, b = fl["one_house_rented"], fl["second_house"]
    print(f"  {nm} {P * 100}m: loss paths "
          f"{a['loss_paths']}/{b['loss_paths']}")
    print(f"    only home {a['mirr_q50']:+.2%} "
          f"(p10 {a['mirr_q10']:+.2%})")
    print(f"    second    {b['mirr_q50']:+.2%} "
          f"(p10 {b['mirr_q10']:+.2%})")
