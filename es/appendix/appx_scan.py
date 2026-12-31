# Para el apéndice: cuenta líneas de los archivos del código de la
# aplicación y busca funciones de nivel superior definidas y nunca
# nombradas. Uso: AIPORT_ROOT=<raíz de la app> python -I appx_scan.py
# (solo lee archivos, no escribe nada)
import ast
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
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
show("engine8 (los dos citados)", two8, E8.parent)
show("sitio", SITE, W)

# funciones de nivel superior cuyo nombre solo sale en la línea def
pool = engine9 + two8 + [p for p in SITE if p.suffix == ".py"]
# los llamadores se buscan también en todo el motor del tomo 8
refs = pool + [p for p in sorted(E8.glob("*.py")) if p not in pool]
text = {p: p.read_text(encoding="utf-8") for p in refs}
print("== funciones solo definidas")
for p in pool:
    try:
        tree = ast.parse(text[p])
    except SyntaxError as e:
        print("error de sintaxis", p.name, e)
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
print("== datos y resultados")
print("csv congelados", len(list(fz.glob("*.csv"))),
      "| json en results9_gcp", len(list(rs.rglob("*.json"))))

# scripts de capítulos: líneas, líneas de la salida, primera línea.
# Sirve con una carpeta plana o una carpeta por capítulo (chNN/).
T = Path(__file__).resolve().parent
scripts = sorted(T.glob("ch*.py"))
if not scripts:
    scripts = sorted(T.parent.glob("ch*/ch*.py"))
print(f"== scripts de capítulos: {len(scripts)}")
for p in scripts:
    out = p.with_suffix(".txt")
    first = p.read_text(encoding="utf-8").splitlines()[0]
    head = first.lstrip('#" ')[:36]
    n_out = nlines(out) if out.is_file() else "no"
    print(f"{p.name:21s}{nlines(p):4d}  salida {n_out:>4}  {head}")
