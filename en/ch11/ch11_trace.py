"""Chapter 11, real data: rewrite _win in plain Python for mode 1
(jeonse purchase) and mode 0 with LTV 0 (rent, no loan),
(1) check the same MIRR as numba on all 185 windows and
(2) follow month by month the window with the largest repayment.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch11_trace.py"""
import math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import q1b_ii as L

EOK = 1e8
A = dict(P0=6 * EOK, acq=L.RT_KR[1] * 2 / 3, sale=L.RT_KR[1] / 3, maint=L.MAINT[1], vac=L.VAC[1], mgmt=L.MGMT[1], htax=L.HTAX_SIMPLE)


def win_py(c, s, mode, H=120, trace=None):
    """One window of _win (reg 0, ltv 0).
    Returns (real MIRR, largest repayment / own cash)."""
    V = A["P0"]
    B = c["jr"][s] * V if mode == 1 else 0.0
    # own cash = price x (1 + buying cost) - deposit
    out0 = V * (1 + A["acq"]) - B
    pv_neg, fv_pos, C, mx = out0, 0.0, 1.0, 0.0
    for k in range(H):
        t = s + k
        V *= 1 + c["p"][t]; C *= 1 + c["cash"][t]
        f = 0.0
        if mode == 0:          # rent x (1 - vacancy) x (1 - management)
            f += V * c["ry"][t] / 12 * (1 - A["vac"]) * (1 - A["mgmt"])
        # maintenance and holding tax (both modes pay)
        f -= V * A["maint"] / 12 + V * A["htax"] / 12
        if mode == 1 and k % 24 == 23 and k < H - 1:   # deposit reset
            Bn = c["jr"][t] * V
            if Bn < B:
                mx = max(mx, (B - Bn) / out0)
            if trace is not None:
                trace.append((t, k, V, B, Bn, (Bn - B) / out0))
            f += Bn - B; B = Bn
        if f >= 0:
            fv_pos += f / C       # money in earns the deposit rate
        else:
            pv_neg += -f / C      # money out: set aside at the start
    # sale: less selling cost, return the last deposit
    term = V * (1 - A["sale"]) - B
    if term >= 0:
        fv_pos += term / C
    else:
        pv_neg += -term / C
    m = (fv_pos * C / pv_neg) ** (1 / (H / 12)) - 1
    infl = math.exp((c["cpi"][s + H] - c["cpi"][s]) / (H / 12))
    return (1 + m) / infl - 1, mx, out0, term


df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
dates = df.index[1:]
for h, nm in (("H_CAP_APT", "Capital-region apartments"),
              ("H_NONCAP_APT", "Non-capital apartments")):
    f = L.make_k1(df, h)
    c, _ = L._cols(f.X, None)
    xg, fl, dr = L.windows(c, 120, with_drop=True, mode=1)
    xb, _ = L.windows(c, 120, mode=0, ltv=0.0)
    pg = [win_py(c, s, 1) for s in range(len(xg))]
    pb = [win_py(c, s, 0)[0] for s in range(len(xb))]
    e1 = max(abs(a[0] - b) for a, b in zip(pg, xg)); e2 = max(abs(a[1] - b) for a, b in zip(pg, dr)); e3 = max(abs(a - b) for a, b in zip(pb, xb))
    print(f"=== {nm}: max |Python - numba|\n  jeonse MIRR {e1:.1e}, "
          f"repayment ratio {e2:.1e}, rent MIRR {e3:.1e}")
    s = int(np.argmax(dr))
    tr = []
    r, mx, out0, term = win_py(c, s, 1, trace=tr)
    print(f"  Largest repayment: 10 years from {dates[s]:%Y-%m}, "
          f"first ratio {c['jr'][s]:.3f}")
    print(f"  own cash = 6 eok x {1 + A['acq']:.2f} - deposit "
          f"{c['jr'][s] * 6:.2f} eok = {out0 / EOK:.2f} eok")
    for t, k, V, B0, Bn, rel in tr:
        print(f"    {dates[t]:%Y-%m} (month {k + 1:3d}) price "
              f"{V / EOK:5.2f}, ratio {c['jr'][t]:.3f}\n"
              f"      deposit {B0 / EOK:5.2f} -> {Bn / EOK:5.2f} eok"
              f", {(Bn - B0) / EOK:+.2f} ({rel * 100:+.0f}% of own cash)")
    print(f"  End: {term / EOK:.2f} eok left after sale and deposit,\n"
          f"  10-year real MIRR {r * 100:+.2f}% "
          f"(rent, same window {pb[s] * 100:+.2f}%)")
    # group the windows by start year
    yrs = pd.Series([d.year for d in dates[:len(dr)]])
    down = pd.Series((fl & 2) > 0)
    big = pd.Series(dr > 0.25)
    tab = pd.DataFrame({"n": yrs.value_counts().sort_index(), "fall": down.groupby(yrs).sum(), "over25": big.groupby(yrs).sum()})
    print("  By start year: windows / deposit fell / repaid > 25%")
    print("   " + " ".join(f"{y}:{int(a)}/{int(b)}/{int(cc)}" for y, (a, b, cc) in tab.iterrows()))
    print()
