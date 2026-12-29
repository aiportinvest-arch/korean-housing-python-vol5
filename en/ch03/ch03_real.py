"""Chapter 3, real data: rent-yield levels, the split of total return
and the main verdicts of the nine C02 families, from the frozen panel
kr_1bi.

The main verdict is the "main" branch of run9b.run_task: rng_for(42,
0), B_MAIN, judge_c(d, D, yardstick, c_cal). c_cal is read from the
stored T2cal.json (ch03_cal.py recomputes it). Runs B = 4,999 (the
registered count, after the correction) and 1,999 (before it).
Environment: AIPORT_ROOT, PYTHONDONTWRITEBYTECODE=1, NUMBA_CACHE_DIR.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) first."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np    # noqa: E402
import pandas as pd   # noqa: E402
import core9 as K     # noqa: E402
import core9b as KB   # noqa: E402
import q1b_i as Q     # noqa: E402

G = B9 / "results9_gcp"
df = pd.read_csv(B9 / "data9/frozen/kr_1bi.csv", index_col=0,
                 parse_dates=True)          # same read as run9b.panels
M = Q.meta()["kr"]
HS = ("H_CAP_APT", "H_NONCAP_APT", "H_DETACHED")
NM = ("Capital-region apt", "Non-capital apt", "Detached house")
print(f"[panel] kr_1bi {df.index[0]:%Y-%m} to {df.index[-1]:%Y-%m}, "
      f"{len(df)} months")


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


# 1) mean rent yield RY x multiplier k (main book: capital 3.0, 3.4,
#    4.6 / non-capital 3.9, 4.3, 5.7 / detached 3.2, 3.7, 4.2)
for h, nm in zip(HS, NM):
    ry = df[f"RY_{h}"]; obs = ry.loc["2012-01":]
    ks = (M[h]["k_low"], 1.0, M[h]["k_high"])
    pre = ry.loc[:"2011-12"]
    print(f"  {nm}")
    print(f"    observed (2012-01 on) mean {obs.mean() * 100:.2f}% -> "
          "low, mid, high "
          + ", ".join(f"{obs.mean() * k * 100:.1f}" for k in ks))
    print(f"    k = p10, p90 / median "
          f"{obs.quantile(.1) / obs.median():.4f}, "
          f"{obs.quantile(.9) / obs.median():.4f} "
          f"(meta {ks[0]:.4f}, {ks[2]:.4f})")
    print(f"    full-period mean {ry.mean() * 100:.2f}% | "
          f"{len(pre)} months before 2012 hold one value "
          f"{pre.iloc[0] * 100:.2f}%")
    print(f"    (2012-2014 mean "
          f"{ry.loc['2012-01':'2014-12'].mean() * 100:.2f}%)")

# 2) split of total return: price only vs price + add-on
cpi = np.log1p(df["CPI"].values)


def geo(x):
    return np.expm1(12 * (np.log1p(x) - cpi).mean())


print("\n[split of total return] geometric real a year (mid cost)")
for h, nm in zip(HS, NM):
    p = df[f"P_{h}"].values
    tots = [geo(p + Q.add_on(df, "kr", h, r, 1)) for r in range(3)]
    print(f"  {nm:<19} price only {geo(p) * 100:+.2f}%")
    print("    total, rent low, mid, high "
          + ", ".join(f"{t * 100:+.2f}" for t in tots)
          + f" | price share at mid {geo(p) / tots[1]:.0%}")
print(f"  KOSPI {geo(df['KR_EQ'].values) * 100:+.2f}%")


# 3) main verdicts of the nine C02 families with the stored c_cal
def main(f, B, cc):
    g = K.rng_for(f.q, 0)
    d = f.stat(f.X)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    return KB.judge_c(d, D, f.yard, cc)


print("\n[C02 main verdicts, B = 4,999] pp a year; "
      "cells = capital / non-capital / detached")
worst = 0.0; allc = []
for r in range(3):
    for c in range(3):
        nm = f"C02_kr_r{r}_c{c}"
        f = Q.make_c02(df, "kr", r, c)
        base = G / f"bfix/results9/bfixr_1b_i_a/{nm}"
        cc = load(base / "T2cal.json")["c_cal"]
        J = main(f, 4999, cc)
        sv = load(base / "main.json")
        worst = max(worst, max(abs(a - b) for k in ("lo", "hi")
                               for a, b in zip(J[k], sv[k])))
        allc += J["code"]
        print(f"  rent {'LMH'[r]}, cost {'LMH'[c]}: "
              f"c_boot {J['c_boot']:.3f}  c_cal {cc:.3f}")
        print("    " + " | ".join(
            f"{J['d'][i] * 100:+5.1f} [{J['lo'][i] * 100:+5.1f}, "
            f"{J['hi'][i] * 100:+4.1f}]" for i in range(3)))
print(f"  max difference of lo, hi from stored bfixr main.json "
      f"{worst:.2e}")
print(f"  code types over 27 cells {sorted(set(allc))}")

f = Q.make_c02(df, "kr", 1, 1)
base = G / "1b_i_a/results9/main_1b_i_a/C02_kr_r1_c1"
cc = load(base / "T2cal.json")["c_cal"]
J = main(f, 1999, cc)
sv = load(base / "main.json")
print("\n[before the correction, B = 1,999, mid/mid] capital "
      f"[{J['lo'][0] * 100:+.1f}, {J['hi'][0] * 100:+.1f}]")
print(f"  stored [{sv['lo'][0] * 100:+.1f}, {sv['hi'][0] * 100:+.1f}],"
      f" c_boot {J['c_boot']:.3f}, c_used {J['c_used']:.3f}, "
      f"same codes {J['code'] == sv['code']}")

# 4) seal check for bundles 1b-i-a and bfix (read-only)
import hashlib  # noqa: E402
for b in ("1b_i_a", "bfix"):
    rec = load(B9 / f"prereg9/SEAL_{b}_v1.json")
    now = {rel: hashlib.sha256(
        ((B9.parent / rel) if rel.startswith("book8_")
         else (B9 / rel)).read_bytes()).hexdigest()
        for rel in rec["files"]}
    bad = [k for k in rec["files"] if rec["files"][k] != now[k]]
    canon = "\n".join(f"{v}  {k}" for k, v in sorted(now.items()))
    print(f"[seal {b}] {rec['sealed_utc']}, {len(now)} files, "
          f"changed: {bad or 'none'}")
    print("  bundle hash, first 16: "
          f"{hashlib.sha256(canon.encode()).hexdigest()[:16]} "
          f"(recorded {rec['seal_sha256'][:16]})")
