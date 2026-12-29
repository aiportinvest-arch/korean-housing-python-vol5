# Chapter 12, real run: copy the site data tools to a temp folder,
# run build_tables and build_loans_rent unchanged, see where the
# chapter 12 tables go, and compare with the stored chapter 11
# results (deposit events on the owner side). Nothing is written to
# the app folders. Run: AIPORT_ROOT=<app root> python ch12_real.py
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
DH = ROOT / "book9_web" / "data_housinglab"
work = Path(tempfile.mkdtemp(prefix="ch12_")) / "data_housinglab"
shutil.copytree(DH / "tools", work / "tools")
for n in ("raw_en.json", "raw_ko.json", "raw_es.json"):
    shutil.copy(DH / n, work / n)


def run(tool):
    r = subprocess.run(
        [sys.executable, "-I", "-B", str(work / "tools" / tool)],
        capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    print(f"$ {tool}\n  " + r.stdout.strip().replace("\n", "\n  "))


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


run("build_tables.py")
run("build_loans_rent.py")
new = load(work / "tables.json")
print("(1) rebuilt tables.json == the site's tables.json:",
      new == load(DH / "tables.json"))
print("    loans_rent.json also equal:",
      load(work / "loans_rent.json") == load(DH / "loans_rent.json"))

ko = new["editions"]["ko"]
print("(2) chapter 12 tables of the ko set")
for t in (t for t in ko if t["ch"] == 12):
    brackets = sum("[" in c for r in t["rows"] for c in r)
    print(f"    {t['id']} table {t['no'] or '(no number)'}: "
          f"{len(t['rows'])} rows, {len(t['head'])} columns, "
          f"interval cells {brackets}")

t121 = next(t for t in ko if t["no"] == "12-1")


def eok(s):
    """Korean amount text -> KRW 100 million.
    \uc870 = 10,000 units, \uc5b5 = the unit itself."""
    m = re.match("(?:(\\d+)\uc870\\s*)?([\\d,]+)\uc5b5", s)
    return (int(m.group(1) or 0) * 10000
            + int(m.group(2).replace(",", "")))


def count(s):
    return int(re.sub(r"\D", "", s))


print("(3) per case, recomputed from the text the site read")
print("    (unit KRW 100 million)")
for y, acc, n, sub, nsub in t121["rows"]:
    a, k = eok(acc), count(n)
    print(f"    {y}: accidents {a:,} / {k:,} = {a / k:.2f}  |  "
          f"paid {eok(sub):,}  same-year ratio {eok(sub) / a:.2f}")

lr = load(work / "loans_rent.json")["editions"]
chs = {t["id"]: t["ch"] for t in ko}
print("(4) build_loans_rent, Korean selection:")
for g, ids in lr["ko"].items():
    print(f"    {g}: {[(i, chs[i]) for i in ids]}")
print("    any chapter 12 table in it:",
      any(chs[i] == 12 for ids in lr["ko"].values() for i in ids))

# (5) today's loan tab is built from cells.json and LOANS
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "book9_web" / "src_housinglab"))
import cells_panes as CP  # noqa: E402
cells = load(DH / "cells.json")
tabs = [t for t in cells["tables"]
        if t["ed"] == "ko" and t["group"] in CP.LOANS]
print("(5) tables on the loans, renting and tax tab:")
for t in tabs:
    n = sum(c["tid"] == t["tid"] for c in cells["cells"])
    print(f"    {t['table']} ({t['group']}): {n} cells")
bhl = ROOT / "book9_web" / "build_housinglab.py"
print("    build_housinglab.py reads loans_rent.json:",
      "loans_rent" in bhl.read_text(encoding="utf-8"))
print("    cells.json has a chapter 12 cell:",
      any(c["ed"] == "ko" and c["ch"] == 12 for c in cells["cells"]))

led = load(DH / "ledger.json")["editions"]["ko"]["chapters"]
c12 = next(c for c in led if c["ch"] == 12)
print("(6) ledger card of chapter 12: verdict rows",
      len(c12["rows"]))
print("    question cards on the first tab (chapters):",
      [c["ch"] for c in led if c["rows"]][:8])

# (7) stored chapter 11 results: deposit events, owner side
R = (ROOT / "book9_realestate" / "results9_gcp" / "bfix"
     / "results9" / "bfixr_1b_ii_v2")
for s in ("H_CAP_APT", "H_NONCAP_APT"):
    j = load(R / f"K1v2_{s}" / "main.json")
    g = j["ledger_report"][f"{s}-gap"]
    w, dd = g["windows"], g["deposit_down"]
    sh = g["shortfall_vs_reserve"]
    print(f"(7) {s}: return/risk gap {j['d'][0]:+.3f} "
          f"[{j['lo'][0]:+.3f}, {j['hi'][0]:+.3f}] B={j['B']} "
          f"code {j['code']}")
    print(f"    deposit fell: {dd}/{w} windows = {dd / w:.1%}")
    print(f"    above 10/25/50% of equity: "
          f"{sh['0.1']}/{sh['0.25']}/{sh['0.5']} "
          f"(above 25%: {sh['0.25'] / w:.1%})")
