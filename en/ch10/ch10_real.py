"""Chapter 10, real data: load q1b_ib.IlliqFam (C10) read-only, run it
on the frozen panel kr_1bi and compare with the stored results.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch10_real.py
Registered B = 4,999. With no argument B = 399 (intervals and bounds
differ a little). Argument 4999 reproduces the stored values."""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ib as QB
import q1b_i as Q

FROZ = ROOT / "book9_realestate" / "data9" / "frozen"
SAVED = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_i_b"
B_SMALL = int(sys.argv[1]) if len(sys.argv) > 1 else 399

df = pd.read_csv(FROZ / "kr_1bi.csv", index_col=0, parse_dates=True)
print(f"kr_1bi: {len(df)} months {df.index[0]:%Y-%m} to "
      f"{df.index[-1]:%Y-%m}")
f = QB.make_c10(df, "kr")
print("family", f.name, "q =", f.q, "yardstick", f.yard[0],
      "block L =", f.L)
print("cells", f.cells)
phi = K.phi_hat(f.X[:, 3])
print(f"lag-1 autocorrelation of the index phi = {phi:.3f}")

# 1) estimate: CE(at once) - CE(friction), pp
d = f.stat(f.X)
saved = json.loads((SAVED / "C10_kr" / "main.json").read_text(encoding="utf-8"))
print("\n[1] estimate d (pp a year): recomputed, stored (main.json)")
for c, a, b in zip(f.cells, d, saved["d"]):
    print(f"  {c:8s} {a * 100:+.5f}  {b * 100:+.5f}"
          f"  diff {abs(a - b):.1e}")

# 2) friction events (12 start months, case 1 = delay 6, no cut)
ev_kr = f.friction_events()
dfu = pd.read_csv(FROZ / "us_1bi.csv", index_col=0, parse_dates=True)
ev_us = QB.make_c10(dfu, "us").friction_events()
fin = json.loads((SAVED / "C10_kr" / "c10final.json").read_text(encoding="utf-8"))
print(f"\n[2] friction events: Korea {ev_kr} (stored "
      f"{fin['friction_events_sample']}), U.S. {ev_us}")

# 3) smaller bootstrap: simultaneous interval and one-sided bound
g = K.rng_for(f.q, 0)
D = f.stat(f.X[K.sb_index(len(f.X), B_SMALL, f.L, g)])
J = K.judge9(d, D, f.yard)
_, U, c_up = Q.regret_bound(f, B=B_SMALL)
print(f"\n[3] B={B_SMALL}: c = {J['c']:.3f} "
      f"(stored B=4999: {saved['c']:.3f}), bound c_up = {c_up:.3f} "
      f"(stored {saved['c_up']:.3f})")
print(f"  cell     interval(B={B_SMALL})   interval(stored)"
      f"  bound, stored  code")
for i, c in enumerate(f.cells):
    print(f"  {c:8s} [{J['lo'][i]*100:+.3f}, {J['hi'][i]*100:+.3f}]   [{saved['lo'][i]*100:+.3f}, {saved['hi'][i]*100:+.3f}]"
          f"   {U[i]*100:.4f}     {saved['upper'][i]*100:.4f}    {J['code'][i]}")
print(f"  largest bound / yardstick = "
      f"{max(saved['upper']) / f.yard[0]:.3f} (stored values)")

# 4) 'loss is small' gate: opens only if both coverages >= 95%
c0 = json.loads((SAVED / "C10_kr" / "cov0.json").read_text(encoding="utf-8"))
cs = json.loads((SAVED / "C10_kr" / "covstar.json").read_text(encoding="utf-8"))
gate = ev_kr > 0 and c0["cover_rate"] >= 0.95 and cs["cover_rate"] >= 0.95
print(f"\n[4] coverage theta=0: {c0['cover_rate']:.3f} (R={c0['R']}), "
      f"x*={cs['theta']['x']:.4f}: {cs['cover_rate']:.3f}"
      f"\n    gate {'open' if gate else 'closed'} "
      f"(stored gate_open={fin['gate_open']})")
print(f"  population loss in the x* world (pp): "
      f"{[round(p * 100, 4) for p in cs['pop']]}")
print(f"  x* worlds that would wrongly say 'small': "
      f"{cs['false_small_events']}/{cs['R']}")
