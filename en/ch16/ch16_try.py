# Chapter 16, try it yourself: the cell pattern and verdict rules of
# build_cells.py and the display rules of cells_panes.py and
# hl_cells.js, applied to ten cell texts copied by hand from the
# book's tables. The verdict words are restated in English; the rule
# for the bare word "worse" stands for the Korean bare-word rule.
# Standard library only; the app is not called.
import re

RULES = [
    ("anomaly", r"anomal"),
    ("shown_worse", r"worse[^;]*shown|worse, shown|\bworse\b"),
    ("shown_better", r"better[^;]*shown"),
    ("below_yard", r"below yardstick"),
    ("uncertain", r"uncertain"),
    ("zero_inside", r"includes 0")]
CELL = re.compile(
    r"^(?P<pt>[+\-−]?\d[\d.,]*)\s*(?P<u>%p|%|points|puntos|pp)?"
    r"\s*\[(?P<iv>[^\]]+)\]\s*(?P<rest>.*)$")
PRIORITY = ("shown_worse", "shown_better", "shown_other",
            "anomaly", "uncertain")      # cells_panes.py line 12


def codes(s):
    s = re.sub(r"\*\*", "", s)
    return [k for k, rx in RULES if re.search(rx, s, re.I)]


def num_s(s):
    s = s.strip().replace("−", "-").replace("+", "")
    return float(s.replace("%", "").replace("p", ""))


def prim(c):
    return next((k for k in PRIORITY if k in c), "uncertain")


def num(x):              # digit rule of cells_panes and hl_cells
    a = abs(x)
    s = (f"{x:.2f}" if a < 10 else
         f"{x:.1f}" if a < 100 else f"{x:.0f}")
    return s.replace("-", "−")


def bar(lo, hi, pt):     # hl_cells.js bar(): padding = width / 4
    pad = (hi - lo) * 0.25 or 0.5
    a, b = min(lo, 0) - pad, max(hi, 0) + pad

    def p(v):
        return (v - a) / (b - a) * 100
    return p(0), p(lo), max(p(hi) - p(lo), 0.6), p(pt)


# (name, cell text, text of the verdict column in the same row)
SAMPLES = [
    ("ch2 capital-KOSPI", "−7.2 [−19.7, +5.3] uncertain", ""),
    ("ch2 detached-dep.",
     "−1.4 [−2.6, −0.1] uncertain (below yardstick)", ""),
    ("ch4 40% variable", "−0.47 [−0.93, −0.02]",
     "uncertain (below yardstick)"),
    ("ch8 detached (a)", "−2.8% [−5.5, −0.2]",
     "**worse, shown** (purchasing power)"),
    ("ch11 capital", "−0.88 [−1.54, −0.21]", "**worse, shown**"),
    ("ch11 non-capital", "−0.81 [−2.00, +0.39]", "uncertain"),
    ("ch13 three series", "42.9% [34.5, 51.3]",
     "**better, shown**"),
    ("ch14 non-cap 1.2bn",
     "−1.23 [−1.70, −0.76] **worse, shown**", ""),
    ("ch14 sens. 1.2bn", "−1.07 [−1.62, −0.52] worse", ""),
    ("ch14 sens. 600m", "−0.95 [−1.99, +0.09] includes 0", "")]
count = {}
for name, cell, row_v in SAMPLES:
    m = CELL.match(cell.replace("**", "").strip())
    lo, hi = (num_s(x) for x in m["iv"].split(","))
    pt = num_s(m["pt"])
    vtext = m["rest"].strip() or row_v.replace("**", "")
    cd = codes(vtext)
    src = "cell" if m["rest"].strip() else "row"
    k = prim(cd)
    count[k] = count.get(k, 0) + 1
    z, lf, w, e = bar(lo, hi, pt)
    print(f"{name}: point {num(pt)}, interval "
          f"[{num(lo)}, {num(hi)}], from {src}")
    print(f"    codes {cd} -> colour {k}")
    print(f"    bar: zero {z:.1f}%, start {lf:.1f}%, width "
          f"{w:.1f}%, point {e:.1f}%")
print("cells by colour:", count)

# 'worse, shown' counts: book Figure 16-1 (main sample) vs the site
fig = {"ch8": (1, 6), "ch11": (1, 2), "ch14": (1, 6)}
site = {"ch8": (1, 6), "ch11": (1, 2), "ch14": (2, 9)}
print("worse, shown: Figure 16-1",
      sum(v[0] for v in fig.values()), "cells / site",
      sum(v[0] for v in site.values()), "cells")
print("chapter 14 cells: Figure 16-1", fig["ch14"][1], "/ site",
      site["ch14"][1], "(three sensitivity cells included)")
