# Chapter 16, real run: manuscript -> raw -> ledger -> tables ->
# cells -> finds -> screen (index.html), all in a temporary copy.
# Compare with the files of the site and count where today's
# "4 / 1 / 79 cells" comes from. Nothing is written to the app.
# Run: AIPORT_ROOT=<app root> python ch16_real.py   (seconds)
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
W = ROOT / "book9_web"
DH = W / "data_housinglab"
tmp = Path(tempfile.mkdtemp(prefix="ch16_"))
work = tmp / "data_housinglab"
shutil.copytree(DH, work, ignore=shutil.ignore_patterns(
    "raw_*.json", "ledger.json", "tables.json", "cells.json"))


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def english(line):
    """Put the Korean words the tools print into English."""
    for ko, en in (("\ubbf8\ubd84\ub958", "unclassified"),
                   ("\uac80\uc0ac \ud1b5\uacfc: \ub300\uad04\ud638 "
                    "\uce78 \ub204\ub77d",
                    "check passed: bracket cells missing")):
        line = line.replace(ko, en)
    return re.sub("[\uac00-\ud7a3]+", "", line)


print("(1) rerun the data tools in order")
for tool in ("parse_book9.py", "build_ledger.py",
             "build_tables.py", "build_cells.py",
             "build_finds.py"):
    r = subprocess.run(
        [sys.executable, "-I", "-B", str(work / "tools" / tool)],
        capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    last = [x for x in r.stdout.splitlines() if x.strip()]
    print(f"  $ {tool}")
    for x in last[-3:]:
        print("      " + english(x[:110]))
for n in ("raw_ko.json", "ledger.json", "tables.json",
          "cells.json", "texts_ko.json"):
    print(f"    {n:14s} equals the site's file: "
          f"{load(work / n) == load(DH / n)}")
led0 = load(DH / "ledger.json")
print("    manuscript sha256 (first 16):",
      load(work / "raw_ko.json")["sha256"],
      "| in the ledger:", led0["built_from"]["ko"]["sha256_16"])
ra, rb = load(work / "raw_ko.json"), load(DH / "raw_ko.json")
print("    raw_ko, apart from the hash: chapters equal",
      ra["chapters"] == rb["chapters"],
      "/ table A-1 equal", ra["A1"] == rb["A1"])
print("    ledger body (editions) equal:",
      load(work / "ledger.json")["editions"] == led0["editions"])

# (2) screen build: main() with only the output folder changed
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "bhl", W / "build_housinglab.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.DATA, B.OUT = work, tmp / "site_housinglab"
B.HERE = tmp             # also skips copying the 3D assets
print("(2) build_housinglab.main() ->")
rc = B.main()
print("    return value (1 means a banned word):", rc)
page = (tmp / "site_housinglab" / "ko" / "index.html"
        ).read_text(encoding="utf-8")
old = W / "site_housinglab" / "ko" / "index.html"
oldp = old.read_text(encoding="utf-8") if old.is_file() else ""
print("    new ko/index.html equals the built one:", oldp == page)
pat = r"<script src=\"/load3d[^>]*></script>"
print("    lines only in the folder build:",
      re.findall(pat, oldp))
print("    equal without that line:",
      re.sub(pat + r"\n?", "", oldp) == page)

# (3) count on the screen
tabs = re.findall(r'<button type="button" data-tab="(\w+)"', page)
print("(3) tabs:", tabs)
finds = re.search(r'<div class="finds">(.*?)</div></div>',
                  page, re.S).group(1)
big = [re.sub(r"<[^>]+>", " ", x).split()
       for x in finds.split("<div>") if x]
print("    first tab, three boxes: gap", big[0][0],
      "pp a year | 'uncertain' |", " ".join(big[2][:3]))


def pane(a, b=None):
    rx = rf'data-pane="{a}"(.*?)data-pane="{b}"' if b else \
        rf'data-pane="{a}"(.*)'
    return re.search(rx, page, re.S).group(1)


cells = re.findall(
    r'class="cell (\w+)" data-cell="([^"]+)"[^>]*'
    r'data-sm="(\w+)"', pane("cmap", "ladder"))
print("    comparison map squares:", len(cells))
print("      colours:", dict(Counter(c[0] for c in cells)))
for sm, what in (("main", "main sample only"),
                 ("sens", "sensitivity")):
    print(f"      {what}:",
          dict(Counter(c[0] for c in cells if c[2] == sm)))
print("      'worse, shown' cells:",
      [c[1] for c in cells if c[0] == "shown_worse"])
led = pane("ledger")
rows = re.findall(r'<tr data-codes="([^"]*)"', led)
print("    chapter cards", led.count('<section class="chap"'),
      "| verdict rows", len(rows))
print("      codes:",
      dict(Counter(k for r in rows for k in r.split())))
seal = pane("seal", "ledger")
print("    seal table rows",
      seal.split("</thead>")[1].count("<tr>"),
      "| correction cards",
      seal.count('<section class="chap"'))

# (4) cells per table on the site
C = load(work / "cells.json")
ko = [c for c in C["cells"] if c["ed"] == "ko"]
byt = {}
for c in ko:
    k = next((p for p in ("shown_worse", "shown_better")
              if p in c["code"]),
             "below_yard" if "below_yard" in c["code"] else "other")
    byt.setdefault(c["table"], Counter())[k] += 1
print("(4) cells.json by table:")
for tb, v in byt.items():
    print(f"      {tb}: {dict(v)}")
print("    counts:", C["counts"]["ko"])

# (5) chapter 16 itself has no verdict cells
T = load(work / "tables.json")["editions"]["ko"]
for t in (t for t in T if t["ch"] == 16):
    n = sum("[" in x for r in t["rows"] for x in r)
    print(f"(5) {t['id']} section {t['section'].split()[0]}: "
          f"{len(t['rows'])} rows, interval cells {n}")
shutil.rmtree(tmp)
