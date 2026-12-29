# ch08_real.py - Chapter 8, real data (1): run q1a.event_stats on
# the three Korean event windows of q1a.EVENTS and
# compare with the stored C08_events (descriptive.json, bundle 1a).
# Also the drawdown of the unsmoothed index in the same windows.
import json, os, sys
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1a as Q

FZ = ROOT / "book9_realestate/data9/frozen"
kr = pd.read_csv(FZ / "kr_m.csv", index_col=0, parse_dates=True)
kh = pd.read_csv(FZ / "kr_h_long.csv", index_col=0, parse_dates=True)
saved = json.loads((ROOT / "book9_realestate/results9_gcp/1a/results9/main_1a/descriptive.json").read_text(encoding="utf-8"))["C08_events"]
src = {"kr_house_only": (kh, ["H_CAP_APT"]), "kr_m": (kr, ["H_CAP_APT", "KR_EQ", "KR_BOND"])}
NAME = {"H_CAP_APT": "Cap. apts", "KR_EQ": "KOSPI", "KR_BOND": "KTB"}
print(f"kr_m {kr.index[0]:%Y-%m}..{kr.index[-1]:%Y-%m}"
      f" ({len(kr)} months), kr_h_long {kh.index[0]:%Y-%m}.."
      f"{kh.index[-1]:%Y-%m} ({len(kh)} months)")
for ev in ("KR_1997", "KR_2008", "KR_2022"):
    s, a, b = Q.EVENTS[ev]
    dfe, cols = src[s]
    z = dfe.loc[a:b]
    out = Q.event_stats(dfe, cols, a, b)
    print(f"\n{ev}: data {s}, window {a}..{b or 'end'}"
          f" ({len(z)} months)")
    for c in cols:
        o, sv = out[c], saved[ev][c]
        same = (abs(o["maxdd"] - sv["maxdd"]) < 1e-12 and o["periods_to_trough"] == sv["periods_to_trough"]
                and o["periods_trough_to_recover"] == sv["periods_trough_to_recover"])
        w = np.cumprod(1 + z[c].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
        it = int(np.argmin(w / pk - 1)); ip = int(np.argmax(w[: it + 1] >= pk[it] - 1e-15)) if pk[it] > 1 else -1
        peak = z.index[ip].strftime("%Y-%m") if ip >= 0 else "start"
        rec = o["periods_trough_to_recover"]
        print(f"  {NAME[c]:<9} drawdown {o['maxdd']*100:6.1f}%"
              f"  start-trough {o['periods_to_trough']:>2} mo\n"
              f"      peak {peak}, trough {z.index[it]:%Y-%m}, "
              f"recovery {('none' if rec is None else f'{rec} mo')},"
              f" =stored {same}")

# same windows on the unsmoothed index (phi from the full sample)
print("\nUnsmoothed capital-region apartment index, same windows"
      " (nominal):")
for ev, (s, a, b) in [(e, Q.EVENTS[e]) for e in ("KR_1997", "KR_2008", "KR_2022")]:
    base = kh if s == "kr_house_only" else kr
    r = base["H_CAP_APT"].values
    ds, phi = K.desmooth(r)
    sd = pd.Series(ds, index=base.index[1:])
    w = np.cumprod(1 + sd.loc[a:b].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
    print(f"  {ev}: phi = {float(phi):.3f}, index "
          f"{saved[ev]['H_CAP_APT']['maxdd']*100:.1f}% -> unsmoothed "
          f"{(w/pk-1).min()*100:.1f}%")
