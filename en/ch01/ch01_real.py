"""Chapter 1, real engine: import core9 (the sealed verdict engine)
read-only, show the seed bands, and re-run the C01 main verdict on
the frozen data.

Environment: AIPORT_ROOT (app root), PYTHONDONTWRITEBYTECODE=1,
NUMBA_CACHE_DIR (temp folder). Nothing is written to the engine
folder. Numbers are compared with the stored main.json.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) first."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))

import hashlib       # noqa: E402
import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402
import core9 as K    # noqa: E402  (core9 loads core8 itself)
import q1a as Q      # noqa: E402

print("Constants: BASE_SEED", K.BASE_SEED, "| B_MAIN", K.B_MAIN,
      "| B_NULL", K.B_NULL, "| R_NULL", K.R_NULL, "| LONG", K.LONG)
print("Constants: PHI_CAP", K.PHI_CAP, "| R_FLOOR", K.R_FLOOR,
      "| SEED_NULL", K.SEED_NULL, "| SEED_LONG", K.SEED_LONG)

# 1) seed bands: same question q=41, different sample s -> new stream
print("\n[seeds] first three draws of rng_for(q, s, world, rep)")
for lab, args in (("main verdict s=0", (41, 0)),
                  ("null T0 cell 0 (1000+100)", (41, 1100, 0, 0)),
                  ("calibration c_cal (2000)", (41, 2000, 0, 0)),
                  ("validation (3000)", (41, 3000, 0, 0)),
                  ("long path (9000)", (41, 9000))):
    print(f"  {lab:<26}",
          np.round(K.rng_for(*args).random(3), 6).tolist())
print("  same arguments give the same values again:",
      np.allclose(K.rng_for(41, 0).random(3),
                  K.rng_for(41, 0).random(3)))

# 2) stationary bootstrap indices (307 months, L=12)
idx = K.sb_index(307, 1999, 12.0, K.rng_for(41, 0))
cont = ((np.diff(idx, axis=1) == 1)
        | ((idx[:, :-1] == 306) & (idx[:, 1:] == 0)))
print(f"\n[sb_index] shape {idx.shape}, share of continuing months "
      f"{cont.mean():.4f} (expected about 1 - 1/12 = {1 - 1 / 12:.4f})")

# 3) C01 main verdict, same arguments as run9.families_1a
kr = pd.read_csv(B9 / "data9" / "frozen" / "kr_m.csv", index_col=0,
                 parse_dates=True)   # same read as data9.load
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI",
        "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
print(f"\n[C01_kr] sample {kr.index[0]:%Y-%m} to {kr.index[-1]:%Y-%m},"
      f" {len(kr)} months, {len(f.cells)} cells, yardstick {f.yard[0]}")
J = f.main(B=K.B_MAIN, s=0)
saved = json.loads(
    (B9 / "results9_gcp/1a/results9/main_1a/C01_kr/main.json")
    .read_text(encoding="utf-8"))
names = [f"{h}-{a}" for h in ("Capital", "Non-cap", "Detached")
         for a in ("KOSPI", "KTB", "Deposit")]
for i, nm in enumerate(names):
    print(f"  {nm:<17} d {J['d'][i] * 100:+6.2f}  "
          f"[{J['lo'][i] * 100:+6.2f}, {J['hi'][i] * 100:+6.2f}]  "
          f"{J['code'][i]}")
print(f"  family critical value c = {J['c']:.4f}  "
      f"(stored {saved['c']:.4f})")
dif = max(abs(a - b) for k in ("d", "s", "lo", "hi")
          for a, b in zip(J[k], saved[k]))
print(f"  max difference from stored d, s, lo, hi: {dif:.2e}, "
      f"codes match {J['code'] == saved['code']}")

# 4) seal check, the same work as seal9.verify, read-only
rec = json.loads(
    (B9 / "prereg9/SEAL_1a_v1.json").read_text(encoding="utf-8"))
now = {}
for rel in rec["files"]:
    p = (B9.parent / rel if rel.startswith("book8_")
         else B9 / rel)                        # same rule as seal9._path
    now[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
bad = [k for k in rec["files"] if rec["files"][k] != now[k]]
canon = "\n".join(f"{v}  {k}" for k, v in sorted(now.items()))
print(f"\n[seal 1a] sealed {rec['sealed_utc']}, {len(rec['files'])} "
      f"files, files with a changed hash: {bad or 'none'}")
print("  bundle hash recomputed "
      f"{hashlib.sha256(canon.encode()).hexdigest()[:16]}... / "
      f"recorded {rec['seal_sha256'][:16]}...")
