# For the appendix: count file lines of the application source and
# find top-level functions that are defined but never named elsewhere.
# Run: AIPORT_ROOT=<app root> python -I appx_scan.py
# (reads files only, writes nothing)
import ast
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
E9 = ROOT / "book9_realestate" / "engine9"
E8 = ROOT / "book8_digital_asset" / "engine8"
W = ROOT / "book9_web"
SRC = W / "src_housinglab"
SITE = [W / "build_housinglab.py", W / "build_housing_site.py",
        *sorted((W / "data_housinglab" / "tools").glob("*.py")),
        SRC / "cells_panes.py", SRC / "hl_cells.js",
        SRC / "hl.js", SRC / "legal_footer.py"]


def nlines(p: Path) -> int:
    return len(p.read_text(encoding="utf-8").splitlines())


def show(title, files, base):
    print(f"== {title}")
    for p in files:
        rel = str(p.relative_to(base)).replace(os.sep, "/")
        print(f"{rel:44s} {nlines(p):5d}")


engine9 = sorted(E9.glob("*.py"))
two8 = [E8 / "core8.py", E8 / "ce8.py"]
show("engine9", engine9, E9.parent)
show("engine8 (the two quoted)", two8, E8.parent)
show("site", SITE, W)

# top-level functions whose name appears only on the def line
pool = engine9 + two8 + [p for p in SITE if p.suffix == ".py"]
# callers are searched in the whole volume-8 engine as well
refs = pool + [p for p in sorted(E8.glob("*.py")) if p not in pool]
text = {p: p.read_text(encoding="utf-8") for p in refs}
print("== functions defined only")
for p in pool:
    try:
        tree = ast.parse(text[p])
    except SyntaxError as e:
        print("syntax error", p.name, e)
        continue
    for node in tree.body:
        if (isinstance(node, ast.FunctionDef)
                and not node.name.startswith("__")):
            rx = re.compile(r"\b" + re.escape(node.name) + r"\b")
            uses = sum(len(rx.findall(t)) for t in text.values())
            if uses <= 1:
                rel = p.relative_to(ROOT).as_posix()
                print(f"{rel}:{node.lineno}  {node.name}")

fz = ROOT / "book9_realestate" / "data9" / "frozen"
rs = ROOT / "book9_realestate" / "results9_gcp"
print("== data and results")
print("frozen csv", len(list(fz.glob("*.csv"))),
      "| results9_gcp json", len(list(rs.rglob("*.json"))))

# chapter scripts: lines, lines of the saved output, first line.
# Works with one flat folder or one folder per chapter (chNN/).
T = Path(__file__).resolve().parent
scripts = sorted(T.glob("ch*.py"))
if not scripts:
    scripts = sorted(T.parent.glob("ch*/ch*.py"))
print(f"== chapter scripts: {len(scripts)}")
for p in scripts:
    out = p.with_suffix(".txt")
    first = p.read_text(encoding="utf-8").splitlines()[0]
    head = first.lstrip('#" ')[:36]
    n_out = nlines(out) if out.is_file() else "none"
    print(f"{p.name:21s}{nlines(p):4d}  out {n_out:>4}  {head}")
