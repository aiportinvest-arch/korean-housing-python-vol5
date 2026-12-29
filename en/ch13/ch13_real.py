"""Chapter 13, real data: import q1a.make_k3 and core9.Family
read-only, recompute K3 on the frozen kr_m.csv and compare with the
stored results. The null test is run with smaller R and B."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd  # noqa: E402
import core9 as K                 # noqa: E402
import q1a as Q                   # noqa: E402


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


kr = pd.read_csv(B9 / "data9" / "frozen" / "kr_m.csv",
                 index_col=0, parse_dates=True)
cols = ["H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
H = kr[cols]
print(f"sample {H.index[0]:%Y-%m} to {H.index[-1]:%Y-%m}, "
      f"{len(H)} months")

# ---- 1. main verdict (registered q 63, B 1,999, block 12)
F = Q.make_k3(63, 1, H.values)
J = F.main(B=K.B_MAIN)
res = B9 / "results9_gcp" / "1a" / "results9" / "main_1a"
S = load(res / "K3" / "main.json")
print("\n[1] K3 main verdict (B 1,999)")
print(f"  d = {J['d'][0]:.6f}  interval [{J['lo'][0]:.4f}, "
      f"{J['hi'][0]:.4f}]  c = {J['c']:.4f}  {J['code'][0]}")
print(f"  stored d = {S['d'][0]:.6f}  interval "
      f"[{S['lo'][0]:.4f}, {S['hi'][0]:.4f}]  {S['code'][0]}")
print(f"  difference {abs(J['d'][0] - S['d'][0]):.1e} / "
      f"{abs(J['lo'][0] - S['lo'][0]):.1e}")

# ---- 2. descriptive numbers (same formulas as run9.describe)
Hd = pd.DataFrame(K.desmooth(H.values.T)[0].T,
                  index=H.index[1:], columns=cols)
vol = Hd.std() * np.sqrt(12)
ew = Hd.mean(1).std() * np.sqrt(12)
print("\n[2] de-smoothed annual volatility:",
      ", ".join(f"{c} {v:.2%}" for c, v in vol.items()))
print(f"  equal weight {ew:.2%}, correlation 1 (mean) "
      f"{vol.mean():.2%}")
print(f"  fall: actual {1 - ew / vol.iloc[0]:.1%}, correlation 1 "
      f"{1 - vol.mean() / vol.iloc[0]:.1%}, pure diversification "
      f"{(vol.mean() - ew) / vol.iloc[0]:.1%}p")
yr = (1 + H["H_CAP_APT"]).rolling(12).apply(np.prod, raw=True)
down = yr.reindex(Hd.index) < 1
D = load(res / "descriptive.json")["K3_desc"]
iu = np.triu_indices(3, 1)
for nm, M, Ms in (
        ("full period", Hd.corr().values, D["corr_full"]),
        (f"down {int(down.sum())} months",
         Hd[down].corr().values, D["corr_down"])):
    print(f"  correlation, {nm}: {np.round(M[iu], 3)}  "
          f"stored {np.round(np.array(Ms)[iu], 3)}")
for nm, part in (("before splice (to 2003-10)", Hd.loc[:"2003-10"]),
                 ("after (from 2003-11)", Hd.loc["2003-11":])):
    red = 1 - part.mean(1).std() / part["H_CAP_APT"].std()
    print(f"  {nm}, {len(part)} months: fall {red:.1%}")

# ---- 3. generator knob k and long-path population (stored theta)
print("\n[3] boundary worlds: population d at the stored k")
print("    (two paths of 1.2 million months)")
for kind in ("T0_0", "T1p_0", "T1m_0"):
    T = load(res / "K3" / f"{kind}.json")
    pop, chk = F.pop_check(T["theta"])
    print(f"  {kind}: k = {T['theta']['k']:.4f}  population d = "
          f"{pop[0]:+.5f} (target {T['target']:+.2f})")
    print(f"    two-path gap/yardstick "
          f"{chk['two_path_maxdiff_over_yard']:.4f} (stored "
          f"{T['pop_check']['two_path_maxdiff_over_yard']:.4f})"
          f"  stored events {T['events']}/{T['R']}")

# ---- 4. one reduced null test (T1p: population fall is +10%)
T = load(res / "K3" / "T1p_0.json")
pop, _ = F.pop_check(T["theta"])
R, B = 60, 199
out = F.null_run(T["theta"], pop, R=R, B=B, tag=200, cell=0)
print(f"\n[4] reduced null test T1p (R {R}, B {B}; "
      f"original R 500, B 999)")
print(f"  worlds labelled 'shown' though |d| <= yardstick: "
      f"{out['events']}/{R} = {out['rate']:.1%}, CP95 "
      f"[{out['cp95'][0]:.3f}, {out['cp95'][1]:.3f}]")
print(f"  stored original run: {T['events']}/{T['R']} = "
      f"{T['rate']:.1%}")
