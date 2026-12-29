"""Chapter 5: how far the assumption about phi seeps into the ledgers of
chapters 4 and 6. Call q1b_ii (C03 family) and q1b_ii2.breakeven2 read-only
and redo the estimates only, with phi at 0, half, phi-hat and the 95% upper
bound, on the frozen panel kr_1bii (no bootstrap, no verdict).
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch05_phi_ledger.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L
import q1b_ii2 as L2

df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
r = df["P_H_CAP_APT"].values; n = len(r)
ph = K.phi_hat(r); se = np.sqrt((1 - ph ** 2) / n)
levels = (("phi=0", 0.0), ("half", ph / 2), ("phi-hat", ph),
          ("upper95", ph + 1.96 * se))
print(f"capital apts kr_1bii: n {n}, phi-hat {ph:.4f},"
      f" 95% upper {ph + 1.96 * se:.4f}")

f = L.make_c03(df)
print("\n[C03] real MIRR mean over 10-year windows (% a year) and"
      " difference d in return per risk (cell - no loan)")
print("level    no-loan mean  70%-fixed mean  d: " + "  ".join(c for c in f.cells))
for lab, p in levels:
    f.phi = p
    cols, _ = L._cols(f.X, f.phi)
    m0 = L.windows(cols, 120, **f.base)[0].mean()
    m7 = L.windows(cols, 120, **f.cases[5][1])[0].mean()
    d = f.stat(f.X)
    print(f"{lab:6s}  {100 * m0:+7.2f}      {100 * m7:+7.2f}     " + "  ".join(f"{v:+.3f}" for v in d))

print("\n[C05 v2] capital apts, rented all along (adj 1, residence 0):"
      "\nshare p(h) of windows beating deposits, and h*")
Z = np.column_stack([df["P_H_CAP_APT"], df["RY_H_CAP_APT"], df["CASH"], df["CPI"], df["RATE"], np.zeros(n), np.zeros(n), np.zeros(n)])
for lab, p in levels:
    cols, _ = L._cols(Z, p)
    hs, ps = L2.breakeven2(cols, 1, 0)
    hs_txt = "none within 20 y" if hs > L2.HMAX else f"{hs} y"
    print(f"{lab:6s} h* {hs_txt:10s} p(1,3,5,10,15,20) = " + " ".join(f"{ps[h - 1]:.2f}" for h in (1, 3, 5, 10, 15, 20)))
cols, _ = L._cols(Z, None)
print(f"(no phi given = re-estimated as in the main run:"
      f" h* {L2.breakeven2(cols, 1, 0)[0]}, 21 = none within 20 years)")
