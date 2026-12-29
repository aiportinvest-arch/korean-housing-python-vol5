"""Chapter 2, real data: descriptive returns, 10-year windows, the
C01 main verdict and block-length sensitivity, recomputed from the
frozen panel kr_m (2001-01 to 2026-07).

The engine (core9, q1a) is imported read-only and compared with the
stored results (1a main.json, descriptive.json).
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
import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402
import core9 as K    # noqa: E402
import q1a as Q      # noqa: E402

RES = B9 / "results9_gcp/1a/results9/main_1a"
kr = pd.read_csv(B9 / "data9/frozen/kr_m.csv", index_col=0,
                 parse_dates=True)
NM = {"H_CAP_APT": "Capital-region apt",
      "H_NONCAP_APT": "Non-capital apt",
      "H_DETACHED": "Detached house", "KR_EQ": "KOSPI",
      "KR_BOND": "KTB", "CASH": "Deposits"}

# 1) full-period geometric real return
#    (main book 2.1: 2.3 / 1.0 / -0.7 / 9.5 / 2.2 / 0.6)
lr = np.log1p(kr[list(NM)]).sub(np.log1p(kr["CPI"]), axis=0)
full = np.expm1(12 * lr.mean())
print(f"[full period] {kr.index[0]:%Y-%m} to {kr.index[-1]:%Y-%m}, "
      f"{len(kr)} months, inflation "
      f"{np.expm1(12 * np.log1p(kr['CPI']).mean()) * 100:.2f}% a year")
for c in NM:
    print(f"  {NM[c]:<19} {full[c] * 100:+.2f}%")

# 2) 10-year windows (as in run9.describe), vs descriptive.json
desc = json.loads(
    (RES / "descriptive.json").read_text(encoding="utf-8"))
desc = desc["C01_windows"]["kr_10y"]
roll = np.expm1(lr.rolling(120).mean().dropna() * 12)
print(f"\n[10-year windows] {len(roll)} windows, first ends "
      f"{roll.index[0]:%Y-%m}, last ends {roll.index[-1]:%Y-%m}")
print("  losing windows (stored); 10th / 50th / 90th percentile")
for c in NM:
    r = roll[c]
    print(f"  {NM[c]:<19}{np.mean(r < 0) * 100:5.1f}% "
          f"({desc[c]['neg_share'] * 100:5.1f}%)  "
          f"{r.quantile(.1) * 100:+.1f} / {r.median() * 100:+.1f} / "
          f"{r.quantile(.9) * 100:+.1f}")

# 3) C01 main verdict (B = 1,999) vs stored; one-cell intervals
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI",
        "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
J = f.main(B=K.B_MAIN, s=0)
sv = json.loads((RES / "C01_kr/main.json").read_text(encoding="utf-8"))
print(f"\n[C01 main verdict] c = {J['c']:.4f} (stored {sv['c']:.4f}), "
      f"codes match {J['code'] == sv['code']}")
d, s = np.array(J["d"]), np.array(J["s"])
print("  cell                   d     s   family (c)      "
      "one cell (1.96)")
cells = [(h, a) for h in ("Capital", "Non-cap", "Detached")
         for a in ("KOSPI", "KTB", "Deposit")]
for i, (h, a) in enumerate(cells):
    nm = f"{h}-{a}"
    print(f"  {nm:<18}{d[i] * 100:+6.2f} {s[i] * 100:5.2f} "
          f"[{J['lo'][i] * 100:+6.1f}, {J['hi'][i] * 100:+5.1f}] "
          f"[{(d[i] - 1.96 * s[i]) * 100:+6.1f}, "
          f"{(d[i] + 1.96 * s[i]) * 100:+5.1f}]")
i = 8
print(f"  Detached-Deposit: upper end {J['hi'][i] * 100:+.2f} > "
      f"yardstick -0.50 -> {J['code'][i]}")
print(f"  |d| - c*s = {(abs(d[i]) - J['c'] * s[i]) * 100:+.2f} pp "
      "(0.50 needed)")

# 4) block length (registered: 6 and 24 months, label changes only)
for Lb in (6.0, 24.0):
    f.L = Lb
    Jb = f.main(B=K.B_MAIN, s=0)
    ch = [k for k in range(9) if Jb["code"][k] != J["code"][k]]
    print(f"[block sensitivity L={Lb:.0f}] c = {Jb['c']:.3f}, "
          f"Capital-KOSPI [{Jb['lo'][0] * 100:+.1f}, "
          f"{Jb['hi'][0] * 100:+.1f}], cells with a new code {ch}")
f.L = 12.0

# 5) Korea ledger cells (cells.json, Table 2-1) against the
#    engine values rounded to one decimal
cj = json.loads((B9.parent / "book9_web/data_housinglab/cells.json")
                .read_text(encoding="utf-8"))["cells"]
t21 = [c for c in cj if c["ed"] == "ko" and c["table"] == "2-1"]
bad = []
for c in t21:
    row = int(c["id"].split("-r")[1].split("c")[0])
    i = 3 * (row - 1) + int(c["id"].split("c")[-1]) - 1
    eng = [round(v * 100, 1)
           for v in (J["d"][i], J["lo"][i], J["hi"][i])]
    if eng != [c["point"], c["lo"], c["hi"]]:
        bad.append((c["id"], [c["point"], c["lo"], c["hi"]], eng,
                    round(J["d"][i] * 100, 4)))
print(f"\n[ledger Table 2-1] {len(t21)} cells, cells that differ from "
      f"the engine (one decimal): {len(bad)}")
for b in bad:
    print("  ", b)
