"""Chapter 11, real data: run the K1 family of q1b_ii (jeonse purchase
minus renting with no loan) on kr_1bii and compare.
Registered B = 999. With no argument B = 399 (intervals differ a
little). Argument 999 must reproduce the stored values.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch11_real.py [B]"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L

B = int(sys.argv[1]) if len(sys.argv) > 1 else 399
SAVED = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_ii"
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"kr_1bii: {len(df)} months {df.index[0]:%Y-%m} to "
      f"{df.index[-1]:%Y-%m}")

for h, nm in (("H_CAP_APT", "Capital-region apartments"),
              ("H_NONCAP_APT", "Non-capital apartments")):
    f = L.make_k1(df, h)
    sv = json.loads((SAVED / f"K1_{h}" / "main.json").read_text(encoding="utf-8"))
    print(f"\n=== {nm} ({f.name}, q={f.q}, yardstick {f.yard[0]})")
    # 1) both ledgers: return per unit of risk (mean / std)
    cols, sp = L._cols(f.X, None)
    xb, _ = L.windows(cols, 120, **f.base)
    xg, _ = L.windows(cols, 120, **f.cases[0][1])
    jr0 = cols["jr"]
    print(f"  {len(xb)} windows (first {df.index[1]:%Y-%m}, last "
          f"{df.index[len(xb)]:%Y-%m}), jeonse ratio "
          f"{jr0.min():.3f}~{jr0.max():.3f}")
    for lab, x in (("rent out, no loan", xb), ("jeonse purchase", xg)):
        print(f"  {lab}: 10-year real MIRR\n"
              f"    mean {x.mean() * 100:+.2f}%  std "
              f"{x.std(ddof=1) * 100:.2f}%  ratio {L._ratio(x):+.3f}"
              f"\n    bottom 10% {np.quantile(x, .1) * 100:+.2f}%  "
              f"lowest {x.min() * 100:+.2f}%")
    # price of 'interest-free': net rent given up (after vacancy and
    # management) / deposit = implied annual rate of the deposit
    imp = cols["ry"] * (1 - L.VAC[1]) * (1 - L.MGMT[1]) / cols["jr"]
    dep = (1 + cols["cash"]) ** 12 - 1
    print(f"  net rent given up / deposit (a year): mean "
          f"{imp.mean() * 100:.2f}%\n    (range {imp.min() * 100:.2f}~"
          f"{imp.max() * 100:.2f}%); deposits "
          f"{dep.mean() * 100:.2f}%,"
          f" mortgage rate {cols['rate'].mean():.2f}%")
    d = f.stat(f.X)
    print(f"  d = ratio gap {d[0]:+.4f} (stored {sv['d'][0]:+.4f})")
    # 2) bootstrap interval (one cell: bootstrap critical value)
    g = K.rng_for(f.q, 0)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    J = K.judge9(d, D, f.yard)
    print(f"  B={B}: c={J['c']:.3f} [{J['lo'][0]:+.3f}, "
          f"{J['hi'][0]:+.3f}] -> {J['code'][0]}")
    print(f"  stored (B={sv['B']}): c={sv['c']:.3f} "
          f"[{sv['lo'][0]:+.3f}, {sv['hi'][0]:+.3f}] -> {sv['code'][0]}")
    # 3) events counted without a verdict (flags)
    rep = f.flags()
    for k, v in rep.items():
        q50, q90, mx = v["deposit_drop_over_equity_q50_q90_max"]
        print(f"  [{k}] windows {v['windows']}, loss paths "
              f"{v['loss_paths']}, deposit fell {v['deposit_down']}\n"
              f"    repaid/own cash: median {q50:.3f}, 90% {q90:.3f}, "
              f"max {mx:.3f}\n    above 10/25/50% of reserve "
              f"{'/'.join(str(v['shortfall_vs_reserve'][r]) for r in ('0.1', '0.25', '0.5'))}, "
              f"MIRR bottom 10% {v['mirr_q10'] * 100:+.2f}%")
    same = rep == sv["ledger_report"]
    print(f"  flags equal the stored ledger_report: {same}")
