"""Chapter 4, real data: call the q1b_ii ledger kernel (_win) read-only and
recompute C03 (six loan cells) on the frozen panel kr_1bii.
(1) windows, mean, std, return per risk (Table 4-2)  (2) estimate d
(3) rerun the verdict with the same seed at B=399 (first run) and B=999
    (bfix correction) and compare c, intervals and labels with both stored
    main.json files  (4) fixed-phi sensitivity with the main family's
    critical value as a floor.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch04_real.py"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import core9b as KB
import q1b_ii as L

R9 = ROOT / "book9_realestate"
ORIG = R9 / "results9_gcp" / "1b_ib_ii" / "results9" / "main_1b_ii"
BFIX = R9 / "results9_gcp" / "bfix" / "results9" / "bfixr_1b_ii"
df = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"kr_1bii: {len(df)} months {df.index[0]:%Y-%m} to {df.index[-1]:%Y-%m}")

f = L.make_c03(df)       # capital-region apts, mid cost, phi per world
cols, sp = L._cols(f.X, f.phi)
print(f"after unsmoothing {len(cols['p'])} months, spread column = {sp},"
      f" 10-year windows = {len(range(0, len(cols['p']) - 120))}")

# (1) Table 4-2: mean and std of real MIRR (% a year), return per risk
print("\ncell            mean     std     mean/std     bottom10%  underwater")
rows = [("no loan", f.base)] + f.cases
ratio = {}
for nm, kw in rows:
    x, fl = L.windows(cols, 120, **kw)
    ratio[nm] = L._ratio(x)
    print(f"{nm:12s} {100 * x.mean():+6.2f}   {100 * x.std(ddof=1):5.2f}     {ratio[nm]:+6.3f}      {100 * np.quantile(x, .1):+5.2f}   {int((fl & 1).sum())}")

# (2) estimate d = return per risk of the cell minus that of no loan
d = f.stat(f.X)
saved_o = json.loads((ORIG / "C03_H_CAP_APT" / "main.json").read_text(encoding="utf-8"))
saved_b = json.loads((BFIX / "C03_H_CAP_APT" / "main.json").read_text(encoding="utf-8"))
c_cal = saved_b["c_cal"]
print("\nestimate d:", np.round(d, 4).tolist())
print("stored d  :", np.round(saved_b["d"], 4).tolist(), " max diff",
      float(np.max(np.abs(d - np.array(saved_b["d"])))))
print(f"calibrated c_cal (stored, 500 worst-case worlds) = {c_cal:.4f}")

# (3) verdict with the same seed (rng_for(43, 0)) and another B
short = {"uncertain_below_yard": "below", "uncertain_zero_in": "zero",
         "worsen": "worse", "improve": "better"}
for B, saved, tag in ((399, saved_o, "first run (B_MAIN 1999 // 5)"),
                      (999, saved_b, "bfix (B9_BMAIN=4999 -> 4999 // 5)")):
    t0 = time.time()
    g = K.rng_for(f.q, 0)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    J = KB.judge_c(d, D, f.yard, c_cal)
    print(f"\nB = {B}  [{tag}]  {time.time() - t0:.1f} s")
    print(f"  c_boot = {J['c_boot']:.4f} (stored {saved['c_boot']:.4f}),"
          f"  c_used = {J['c_used']:.4f}")
    for i, nm in enumerate(f.cells):
        print(f"  {nm:10s} d {d[i]:+.3f}  s {J['s'][i]:.3f}  [{J['lo'][i]:+.3f},"
              f" {J['hi'][i]:+.3f}]  {short[J['code'][i]]:6s}"
              f" (stored {short[saved['code'][i]]})")

# (4) fixed phi: same d, phi not re-estimated in the artificial histories
fs = L.make_c03(df); fs.phi = K.phi_hat(df["P_H_CAP_APT"].values)
ds = fs.stat(fs.X)
Ds = fs.stat(fs.X[K.sb_index(len(fs.X), 999, fs.L, K.rng_for(fs.q, 0))])
Js = KB.judge_c(ds, Ds, fs.yard, 0.0)
c_main = float(saved_b["c_used"])
lab_floor = ["worse" if abs(ds[i]) - c_main * Js["s"][i] >= fs.yard[i]
             else "uncertain" for i in range(6)]
print(f"\nfixed phi (phi = {fs.phi:.4f}): max diff of d from main family"
      f" {float(np.max(np.abs(ds - d))):.1e}")
print(f"  own c_boot = {Js['c_boot']:.4f}: labels", [short[c] for c in Js["code"]])
print(f"  main c = {c_main:.4f} as floor: labels", lab_floor)
print("  cell order:", fs.cells)
