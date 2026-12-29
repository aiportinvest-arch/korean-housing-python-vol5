# Chapter 16, real run 2: compare the seal fingerprints (first 16
# characters) on the pre-registration tab with the engine's seal
# records (prereg9/SEAL_*.json). Recompute the seal rule of seal9.py
# (sha256 per file -> sorted 'hash  path' lines -> sha256) and check
# that the sealed files are unchanged. Read only.
# Run: AIPORT_ROOT=<app root> python ch16_seal.py
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ML = Path(os.environ["AIPORT_ROOT"])
B9 = ML / "book9_realestate"
site = json.loads((ML / "book9_web" / "data_housinglab"
                   / "seal_errata.json").read_text("utf-8"))
NAME = {"1a": "1a", "1b-la": "1b_la", "1b-i-a": "1b_i_a",
        "1b-i-b": "1b_i_b", "1b-ii": "1b_ii",
        "1b-ii v2": "1b_ii_v2", "bfix": "bfix"}


def path(rel):                  # same rule as seal9.py
    return ML / rel if rel.startswith("book8_") else B9 / rel


print("bundle    site hash = record hash, recomputed; "
      "files unchanged")
for s in site["seals"]["ko"]:
    p = B9 / "prereg9" / f"SEAL_{NAME[s['bundle']]}_v1.json"
    rec = json.loads(p.read_text(encoding="utf-8"))
    files = rec["files"]
    canon = "\n".join(f"{v}  {k}"
                      for k, v in sorted(files.items()))
    again = hashlib.sha256(canon.encode()).hexdigest()
    same, missing = 0, []
    for rel, h in files.items():
        q = path(rel)
        if not q.is_file():
            missing.append(rel)
        elif hashlib.sha256(q.read_bytes()).hexdigest() == h:
            same += 1
    ok = (again == rec["seal_sha256"]
          and again[:16] == s["hash16"])
    print(f"{s['bundle']:9s} {s['hash16']} "
          f"{rec['seal_sha256'][:16]} {ok}")
    print(f"          sealed {rec['sealed_utc']}  files "
          f"{same}/{len(files)} same"
          + (f" (missing {len(missing)})" if missing else ""))

print("correction cards:")
for e in site["entries"]:
    if "ko" in e["editions"]:
        print(f"  seal {e['seal16']}  sealed "
              f"{e.get('sealed_utc') or e['date_utc']}")
