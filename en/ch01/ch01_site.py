"""Chapter 1, the results ledger: recount the numbers of the front tab
of the Korea ledger (79 cells, 4 worse / 1 better, the eight
question cards) from the site's JSON data.

The site build (build_housinglab.py, cells_panes.py, build_finds.py)
is not imported; the same rules are written again. Read-only.
Environment: AIPORT_ROOT. English labels are given here by cell id
and chapter number.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) first."); sys.exit(1)
DATA = Path(os.environ["AIPORT_ROOT"]) / "book9_web" / "data_housinglab"
cells = json.loads((DATA / "cells.json").read_text(encoding="utf-8"))
led = json.loads((DATA / "ledger.json").read_text(encoding="utf-8"))

# cells_panes.py line 12
PRIORITY = ("shown_worse", "shown_better", "shown_other", "anomaly",
            "uncertain")
LTV = {1: "40% adjustable", 2: "40% fixed", 3: "60% adjustable",
       4: "60% fixed", 5: "70% adjustable", 6: "70% fixed"}
ROW14 = {1: "Capital-region apt (yes)", 2: "Non-capital apt (no)",
         3: "(sensitivity) capital region, not regulated"}
PRICE = {1: "KRW 600m", 2: "KRW 1.2bn", 3: "KRW 2.0bn"}
LABEL = {
    "ko-2-1-r3c3": "Detached house, minus bank deposits",
    "ko-8-2-r3c1": "Detached house, (a) real total return",
    "ko-11-1-r1c1": "Capital-region apt, return per unit of risk",
    "ko-13-1-r2c2": "Equal thirds (about 5.8%), cut vs capital only",
}
for r in LTV:
    LABEL[f"ko-4-1-r{r}c2"] = f"LTV {LTV[r]}, return per unit of risk"
for r in ROW14:
    for c in PRICE:
        LABEL[f"ko-14-1-r{r}c{c}"] = f"{ROW14[r]}, {PRICE[c]}"


def prim(c):
    """Colour of a cell = the highest-priority code in its code list
    (else uncertain). Same rule as cells_panes.prim."""
    return next((k for k in PRIORITY if k in c["code"]), "uncertain")


ko = [c for c in cells["cells"]
      if c["ed"] == "ko" and c["has_interval"]]
n = len(ko)
cnt = Counter(prim(c) for c in ko)
w, b = cnt["shown_worse"], cnt["shown_better"]
print(f"[At a glance, big numbers] cells with an interval {n} / "
      f"worse, shown {w} / better, shown {b} / others {n - w - b}")
print("  counts stored by build_finds:", cells["counts"]["ko"])
x = next(c for c in ko if c["id"] == "ko-2-1-r1c1")
print(f"  card: {x['point']} pp a year | houses (price only) minus "
      f"KOSPI: [{x['lo']}, {x['hi']}] -> uncertain")
print("  card: uncertain | where most comparisons end")
print(f"  card: {w} / {b} | worse, shown in {w}, better, shown in "
      f"{b} (of {n} cells)")

print("\n[cells with a verdict]")
for c in ko:
    if prim(c) in ("shown_worse", "shown_better"):
        print(f"  Table {c['table']:<5} {LABEL[c['id']]}: {c['point']} "
              f"[{c['lo']}, {c['hi']}] -> {prim(c)}")

print("\n[comparison-map blocks] table (number of cells)")
blk = Counter(c["table"] for c in ko)
print("  " + ", ".join(f"{t}({k})" for t, k in blk.items()))

print("\n[code list and screen colour differ] "
      "(below_yard in the code, coloured uncertain)")
for c in ko:
    if "below_yard" in c["code"]:
        print(f"  Table {c['table']} {LABEL[c['id']]}: "
              f"{c['code']} -> {prim(c)}")

TITLE = {
    2: "House Prices Alone", 3: "Adding Rent", 4: "With a Mortgage",
    6: "Years to Break Even",
    7: "Adding Real Estate",
    8: "Crises, Interest Rates and Inflation",
    9: "The Homeowner's Portfolio", 10: "If You Cannot Sell",
}
chs = led["editions"]["ko"]["chapters"]
print("\n[question cards] chapters with table rows, first 8 "
      "(build_housinglab.overview line 123)")
print("  chapters without table rows:",
      [c["ch"] for c in chs if not c["rows"]])
for c in [c for c in chs if c["rows"]][:8]:
    print(f"  Chapter {c['ch']:>2}  {TITLE[c['ch']]}")
print("  table rows over all chapters:",
      led["editions"]["ko"]["n_rows"])
