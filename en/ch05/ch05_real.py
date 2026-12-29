"""Chapter 5, real data: call q1a.c04_describe and core9.phi_hat/desmooth
read-only, rebuild Table 5-1 on the frozen panel kr_m and compare with the
stored descriptive.json (main run of bundle 1a). Then measure the sampling
uncertainty of phi-hat by stationary block bootstrap (B=499, own seed) and
check how phi-hat and the window count differ between the two panels
(kr_m 307 months, kr_1bii 306 months).
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch05_real.py"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1a as Q

R9 = ROOT / "book9_realestate"
kr = pd.read_csv(R9 / "data9" / "frozen" / "kr_m.csv", index_col=0, parse_dates=True)
saved = json.loads((R9 / "results9_gcp" / "1a" / "results9" / "main_1a" / "descriptive.json").read_text(encoding="utf-8"))["C04"]
print(f"kr_m: {len(kr)} months {kr.index[0]:%Y-%m} to {kr.index[-1]:%Y-%m}")
NAME = {"H_CAP_APT": "capital apts", "H_NONCAP_APT": "non-capital apts",
        "H_DETACHED": "detached"}

worst = 0.0
for c in NAME:
    o = Q.c04_describe(kr[c], kr["KR_EQ"], 12); s = saved[f"kr_{c}"]
    print(f"\n{NAME[c]}: phi-hat {o['phi_hat']:.4f} (stored {s['phi_hat']:.4f}),"
          f" std error {o['phi_se']:.4f}, n {o['n']}")
    print("  level   phi used  vol/yr  KOSPI corr  AC1 after   max DD  at floor")
    for lab in ("phi0", "half", "hat", "upper95"):
        a = o[lab]
        print(f"  {lab:8s} {a['phi_used']:.3f}   {100 * a['vol_ann']:6.2f}%   {a['corr_eq']:+.3f}      {a['ac1_after']:+.3f}         "
              f"{100 * a['maxdd']:+6.1f}%   {a['n_floor']}")
        for k in ("vol_ann", "corr_eq", "maxdd"):
            worst = max(worst, abs(a[k] - s[lab][k]))
    print(f"  volatility multiple (phi-hat / phi=0) {o['vol_ratio_hat']:.3f},"
          f" 95% upper / phi-hat {o['upper95']['vol_ann'] / o['hat']['vol_ann']:.3f}")
print(f"\nmax gap from stored values (vol, corr, drawdown) {worst:.1e}")

# one hand check: unsmooth the first months of the real capital index
r = kr["H_CAP_APT"].values; ph = K.phi_hat(r)
ds, _ = K.desmooth(r[:4], ph)
print("\ncapital index 2001-01..04, monthly return (%):", np.round(100 * r[:4], 3).tolist())
print("unsmoothed with phi-hat (%, 2001-02..04):     ", np.round(100 * ds, 3).tolist())
print(f"by hand 2001-02: ({100 * r[1]:.3f} - {ph:.3f}x{100 * r[0]:.3f})"
      f" / {1 - ph:.3f} = {100 * (r[1] - ph * r[0]) / (1 - ph):.3f}")

# sampling uncertainty of phi-hat: stationary block bootstrap (mean block
# 12 months). Own seed, unrelated to the runs of the book.
g = K.rng_for(905, 0)
idx = K.sb_index(len(r), 499, 12.0, g)
for c in NAME:
    x = kr[c].values
    pb = np.array([K.phi_hat(x[i]) for i in idx])
    q = np.quantile(pb, [0.025, 0.5, 0.975])
    print(f"phi-hat bootstrap {NAME[c]:16s}: 2.5% {q[0]:.3f}  median {q[1]:.3f}"
          f"  97.5% {q[2]:.3f}  (analytic 95% upper"
          f" {K.phi_hat(x) + 1.96 * np.sqrt((1 - K.phi_hat(x) ** 2) / len(x)):.3f})")

# two panels, one month apart at the start: phi-hat and window counts
b2 = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
for c in NAME:
    print(f"{NAME[c]:7s} φ̂: kr_m {K.phi_hat(kr[c].values):.4f} / kr_1bii {K.phi_hat(b2['P_' + c].values):.4f}")
print(f"10-year windows: kr_m raw index rolling {len(kr) - 120 + 1} (ch. 2)"
      f" / kr_1bii {len(b2) - 1} months after unsmoothing"
      f" -> range(0, n-H) {len(b2) - 1 - 120} (ch. 4)")
