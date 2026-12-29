# ch08_infl.py - Chapter 8, real data (2): rebuild the top-25%
# inflation flag and InflFam statistic with q1b_ib.make_c08 (kr_1bi).
# Cash is read as in run9b2.cash (CASH of kr_m on kr_1bi rows).
# The statistic is a function of means, so the bootstrap is cheap:
# B = 4,999 as registered, intervals with the stored critical c.
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_ib as QB

FZ = ROOT / "book9_realestate/data9/frozen"
df = pd.read_csv(FZ / "kr_1bi.csv", index_col=0, parse_dates=True)
cash = pd.read_csv(FZ / "kr_m.csv", index_col=0, parse_dates=True)["CASH"].reindex(df.index).values
BF = ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_b"
NAME = {"H_CAP_APT": "Cap. apts", "H_NONCAP_APT": "Non-cap apts",
        "H_DETACHED": "Detached"}

X, hs, thr = QB.c08_X(df, "kr", cash)
flag = X[:, 0].astype(bool)
print(f"75th percentile of 12-month inflation = {thr*100:.2f}%, "
      f"flagged months = {int(flag.sum())} of {len(df)}")
yrs = pd.Series(flag, index=df.index).groupby(df.index.year).sum()
print("Flagged months by year: "
      + ", ".join(f"{y}:{int(n)}" for y, n in yrs.items() if n > 0))
runs, start = [], None
for t, (d, f_) in enumerate(zip(df.index, flag)):
    if f_ and start is None:
        start = d
    if (not f_ or t == len(df) - 1) and start is not None:
        end = d if f_ else df.index[t - 1]; runs.append((start, end)); start = None
print("Runs: " + "; ".join(f"{a:%Y-%m}~{b:%Y-%m}" for a, b in runs))

for kind in ("a", "b"):
    f = QB.make_c08(df, "kr", cash, kind)
    sv = json.loads((BF / f"C08{kind}_kr/main.json").read_text(encoding="utf-8"))
    d = np.asarray(f.stat(f.X))
    t0 = time.time(); B = 4999
    D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), B, f.L, K.rng_for(f.q, 0))]))
    J = K.judge9(d, D, f.yard)
    s = np.nanstd(D, 0, ddof=1); c = sv["c_used"]
    print(f"\nC08{kind}: yardstick {f.yard[0]*100:.0f} pp, exact "
          f"population {f.exact}, B={B} {time.time()-t0:.1f} s\n"
          f"  c_boot {J['c']:.3f} / stored c_boot {sv['c_boot']:.3f},"
          f" stored c used {c:.3f}")
    for i, h in enumerate(hs):
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        lab = ("worse" if hi <= -f.yard[i] and hi < 0 else
               "better" if lo >= f.yard[i] and lo > 0 else "uncertain")
        print(f"  {NAME[h]:<12} d {d[i]*100:+6.2f}  "
              f"[{lo*100:+6.2f}, {hi*100:+6.2f}]  {lab}\n"
              f"       stored {sv['d'][i]*100:+6.2f} "
              f"[{sv['lo'][i]*100:+6.2f}, {sv['hi'][i]*100:+6.2f}] "
              f"{sv['code'][i]}")

mh, mc = QB.InflFam("x", 48, X, hs, "a")._m(X)
print(f"\nMean monthly real log return, flagged months:\n"
      f"  houses {np.round(mh*100, 3)}%, cash {mc[0]*100:.3f}%"
      f" -> cash {np.expm1(12*mc[0])*100:+.2f}% a year")
