# Capítulo 12, corrida real: copia las herramientas del sitio a una
# carpeta temporal, corre build_tables y build_loans_rent sin cambios,
# ve a dónde van las tablas del capítulo 12 y compara con resultados
# guardados del capítulo 11 (depósito, lado del dueño). No escribe nada
# en la app. Uso: AIPORT_ROOT=<raíz de la app> python ch12_real.py
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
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
print("(1) tables.json reconstruido == tables.json del sitio:",
      new == load(DH / "tables.json"))
print("    loans_rent.json también igual:",
      load(work / "loans_rent.json") == load(DH / "loans_rent.json"))

ko = new["editions"]["ko"]
print("(2) tablas del capítulo 12 en el conjunto ko")
for t in (t for t in ko if t["ch"] == 12):
    brackets = sum("[" in c for r in t["rows"] for c in r)
    print(f"    {t['id']} tabla {t['no'] or '(sin número)'}: "
          f"{len(t['rows'])} filas, {len(t['head'])} columnas, "
          f"celdas con intervalo {brackets}")

t121 = next(t for t in ko if t["no"] == "12-1")


def eok(s):
    """Texto coreano de monto -> 100 millones de wones (KRW).
    \uc870 = 10,000 unidades, \uc5b5 = la unidad."""
    m = re.match("(?:(\\d+)\uc870\\s*)?([\\d,]+)\uc5b5", s)
    return (int(m.group(1) or 0) * 10000
            + int(m.group(2).replace(",", "")))


def count(s):
    return int(re.sub(r"\D", "", s))


print("(3) por caso, recalculado del texto que leyó el sitio")
print("    (unidad: 100 millones de wones)")
for y, acc, n, sub, nsub in t121["rows"]:
    a, k = eok(acc), count(n)
    print(f"    {y}: accidentes {a:,} / {k:,} = {a / k:.2f}  |  "
          f"pagado {eok(sub):,}  razón del año {eok(sub) / a:.2f}")

lr = load(work / "loans_rent.json")["editions"]
chs = {t["id"]: t["ch"] for t in ko}
print("(4) build_loans_rent, selección coreana:")
for g, ids in lr["ko"].items():
    print(f"    {g}: {[(i, chs[i]) for i in ids]}")
print("    alguna tabla del capítulo 12 en ella:",
      any(chs[i] == 12 for ids in lr["ko"].values() for i in ids))

# (5) la pestaña de préstamos de hoy sale de cells.json y LOANS
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "book9_web" / "src_housinglab"))
import cells_panes as CP  # noqa: E402
cells = load(DH / "cells.json")
tabs = [t for t in cells["tables"]
        if t["ed"] == "ko" and t["group"] in CP.LOANS]
print("(5) tablas en la pestaña de préstamos, renta e impuestos:")
for t in tabs:
    n = sum(c["tid"] == t["tid"] for c in cells["cells"])
    print(f"    {t['table']} ({t['group']}): {n} celdas")
bhl = ROOT / "book9_web" / "build_housinglab.py"
print("    build_housinglab.py lee loans_rent.json:",
      "loans_rent" in bhl.read_text(encoding="utf-8"))
print("    cells.json tiene una celda del capítulo 12:",
      any(c["ed"] == "ko" and c["ch"] == 12 for c in cells["cells"]))

led = load(DH / "ledger.json")["editions"]["ko"]["chapters"]
c12 = next(c for c in led if c["ch"] == 12)
print("(6) tarjeta del capítulo 12: filas de veredicto",
      len(c12["rows"]))
print("    tarjetas de la primera pestaña (capítulos):",
      [c["ch"] for c in led if c["rows"]][:8])

# (7) resultados guardados del capítulo 11: depósito, lado del dueño
R = (ROOT / "book9_realestate" / "results9_gcp" / "bfix"
     / "results9" / "bfixr_1b_ii_v2")
for s in ("H_CAP_APT", "H_NONCAP_APT"):
    j = load(R / f"K1v2_{s}" / "main.json")
    g = j["ledger_report"][f"{s}-gap"]
    w, dd = g["windows"], g["deposit_down"]
    sh = g["shortfall_vs_reserve"]
    print(f"(7) {s}: brecha rend./riesgo {j['d'][0]:+.3f} "
          f"[{j['lo'][0]:+.3f}, {j['hi'][0]:+.3f}] B={j['B']} "
          f"código {j['code']}")
    print(f"    bajó el depósito: {dd}/{w} ventanas = {dd / w:.1%}")
    print(f"    sobre 10/25/50% del capital: "
          f"{sh['0.1']}/{sh['0.25']}/{sh['0.5']} "
          f"(sobre 25%: {sh['0.25'] / w:.1%})")
