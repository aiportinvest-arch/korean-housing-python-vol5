# ch07_real.py: chapter 7, real data. Call q1b_i.make_c06 (CEFam)
# read-only on the frozen data kr_1bi.
# (1) recompute the 60 estimates d and compare with the stored bfix
#     result (main.json)
# (2) bootstrap with B=199 (full run 4,999) for the standard error s, then
#     rebuild intervals and labels with the stored calibrated c
# (3) estimates of the regret family (regret=True) and the stored bounds
#     (regret.json): rebuild Table 7-2
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_i as Q

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
RES = ROOT / "book9_realestate/results9_gcp"
saved = json.loads((RES / "bfix/results9/bfix_1b_i_a/C06_kr/main.json").read_text(encoding="utf-8"))
f = Q.make_c06(df, "kr")
print(f"data {df.index[0]:%Y-%m}..{df.index[-1]:%Y-%m} ({len(df)} months),"
      f" family {f.name}, {len(f.cells)} cells, mean block L={f.L}")
ph = K.phi_hat(df["P_H_CAP_APT"].values)
print(f"capital apts, observed index first-order autocorrelation = {ph:.3f}")

d = np.asarray(f.stat(f.X))
dif = np.max(np.abs(d - np.array(saved["d"])))
print(f"(1) estimates, recomputed vs stored, max diff = {dif:.2e}")

t0 = time.time(); B = 199
g = K.rng_for(f.q, 0)
D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)]))
s = D.std(0, ddof=1); s_saved = np.array(saved["s"])
c = saved["c_used"]
J = K.judge9(d, D, f.yard)
print(f"(2) B={B} bootstrap {time.time() - t0:.1f} s. s ratio (new/stored)"
      f" median {np.median(s / s_saved):.3f},"
      f" range {np.min(s / s_saved):.3f} to {np.max(s / s_saved):.3f}")
print(f"    stored c: c_boot {saved['c_boot']:.3f}, c_cal {saved['c_cal']:.3f},"
      f" used {c:.3f} / this B={B} c_boot {J['c']:.3f}")
print("    g    w     d(pp)   stored c x new s     stored interval   label")
for gg in ("1.0", "2.0", "4.0", "6.5"):
    for w in ("0.05", "0.2"):
        i = f.cells.index(f"g{gg}-w{w}")
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        lab = ("better" if lo >= f.yard[i] else
               "worse" if hi <= -f.yard[i] else "uncertain")
        print(f"    {gg:<4} {float(w)*100:>3.0f}%  {d[i]*100:+.2f}   [{lo*100:+.2f}, {hi*100:+.2f}]           "
              f"[{saved['lo'][i]*100:+.2f}, {saved['hi'][i]*100:+.2f}]   {lab}")
codes = {}
for k in J["code"]:
    codes[k] = codes.get(k, 0) + 1
print(f"    codes of 60 cells with own c (B={B}): {codes}"
      f" / stored: {set(saved['code'])}")

fr = Q.make_c06(df, "kr", regret=True)
r = np.asarray(fr.stat(fr.X))
rs = json.loads((RES / "bfix/results9/bfix_1b_i_a/C06r_kr/regret.json").read_text(encoding="utf-8"))
print(f"(3) regret family {len(fr.cells)} cells, estimates vs stored, max diff"
      f" {np.max(np.abs(r - np.array(rs['regret']))):.2e}")
print(f"    stored c_up = {rs['c_up']:.3f}, coverage {rs['coverage']['cover_rate']:.3f}"
      f"\n    by risk aversion {rs['coverage']['cover_rate_by_gamma']},"
      f" publishable {rs['verdict_valid']}")
print("    Table 7-2 rebuilt: regret estimate / upper bound U (pp a year)")
print("    γ     " + "".join(f"{w:>14}" for w in ("0%", "5%", "10%", "15%", "20%")))
for gg in ("1.0", "2.0", "4.0", "6.5"):
    row = []
    for w in ("0.0", "0.05", "0.1", "0.15", "0.2"):
        i = fr.cells.index(f"g{gg}-w{w}")
        row.append(f"{r[i]*100:5.2f}/{rs['upper'][i]*100:5.2f}")
    print(f"    {gg:<5}" + "".join(f"{x:>14}" for x in row))
U = np.array(rs["upper"])
print(f"    cells with bound < yardstick 0.25 pp: {int((U < 0.0025).sum())}/75,"
      f" lowest bound {U.min()*100:.2f} pp")
