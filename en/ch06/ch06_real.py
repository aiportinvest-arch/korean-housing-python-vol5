"""Chapter 6, real data: call q1b_ii2.breakeven2 (v2 ledger _win2) read-only
and recompute the six C05v2 cells on the frozen panel kr_1bii.
Same inputs, seeds (rng_for(45, 2, cell number)), replications (B=1,999)
and Bonferroni (6 cells) as run9c2.c05_main (lines 64-76): p(h), h*,
interval and label, compared with the stored c05main.json (main run of
bundle 1b-ii v2). The runner is not imported; only a few lines are copied.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch06_real.py [B]"""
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
import q1b_ii as L
import q1b_ii2 as L2

B = int(sys.argv[1]) if len(sys.argv) > 1 else 1999
R9 = ROOT / "book9_realestate"
SAVED = R9 / "results9_gcp" / "1b_ii_v2" / "results9" / "main_1b_ii_v2"
df = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
n = len(df)
SERIES = ("H_CAP_APT", "H_NONCAP_APT", "H_DETACHED")
CELLS = [f"C05v2_{h}_{c}" for h in SERIES for c in L2.RES_CASES]  # run9c2.py line 33
NB = len(CELLS)
NAME = {"H_CAP_APT": "Capital-region apts", "H_NONCAP_APT": "Non-capital apts",
        "H_DETACHED": "Detached houses"}


def c05_cols(h):                              # run9c.py lines 116-119
    return np.column_stack([df[f"P_{h}"], df[f"RY_{h}"], df["CASH"], df["CPI"], df["RATE"], np.zeros(n), np.zeros(n), np.zeros(n)])


def stat(Z, adj, res_m):                      # run9c2.py lines 55-57
    cols, _ = L._cols(Z, None)
    return L2.breakeven2(cols, adj, res_m)


def txt(h):
    return "none in 20 y" if h > L2.HMAX else f"{int(h)} y"


print(f"kr_1bii {n} months, B = {B}, Bonferroni cells {NB},"
      f" quantiles [{0.025 / NB:.5f}, {1 - 0.025 / NB:.5f}]")
lab_en = {"shorter_than_5y": "shorter than 5 y",
          "longer_than_5y": "longer than 5 y", "uncertain": "uncertain"}
for ci, name in enumerate(CELLS):
    t0 = time.time()
    h, case = name.split("_", 1)[1].rsplit("_", 1)
    adj, res_m = L2.ADJ[h], L2.RES_CASES[case]
    Z = c05_cols(h)
    hs, ps = stat(Z, adj, res_m)
    idx = K.sb_index(n, B, 12.0, K.rng_for(45, 2, ci))
    hb = np.array([stat(Z[i], adj, res_m)[0] for i in idx])
    lo, hi = np.quantile(hb, [0.025 / NB, 1 - 0.025 / NB], method="higher")
    lab = "shorter_than_5y" if hi < 5 else ("longer_than_5y" if lo > 5 else "uncertain")
    sv = json.loads((SAVED / name / "c05main.json").read_text(encoding="utf-8"))
    dp = float(np.nanmax(np.abs(ps - np.array(sv["p_by_h"], float))))
    print(f"\n{NAME[h]}, {'rented all along' if res_m == 0 else 'live 2 y, then rent'}"
          f" (adjusted area {adj})  {time.time() - t0:.1f} s")
    print("  p(h) " + " ".join(f"{h_}:{ps[h_ - 1]:.2f}" for h_ in (1, 2, 3, 4, 5, 7, 10, 15, 20)))
    print(f"  h* {txt(hs)} (stored {sv['h_star']})")
    print(f"  interval [{txt(lo)}, {txt(hi)}] (stored {sv['interval']})")
    print(f"  label {lab_en[lab]} (stored {lab_en[sv['label']]})")
    print(f"  share of histories with none in 20 y {np.mean(hb > L2.HMAX):.3f}"
          f" (stored {sv['boot_share_not_crossing']:.3f}), p(h) max diff {dp:.1e}")
    vals, cnt = np.unique(hb, return_counts=True)
    print("  h* counts (top 6): " + ", ".join(f"{txt(v)}: {c}" for v, c in sorted(zip(vals, cnt), key=lambda t: -t[1])[:6]))

nw = [len(range(0, n - 1 - 12 * k)) for k in (1, 5, 10, 15, 20)]
print(f"\nwindows by holding period (1, 5, 10, 15, 20 y): {nw}\n"
      f"({n - 1} months after unsmoothing; {nw[-1]} starts for 20-year"
      f" windows = {nw[-1] / 12:.1f} years)")
