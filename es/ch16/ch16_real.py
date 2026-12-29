# Capítulo 16, corrida real: manuscrito -> raw -> libro -> tablas ->
# celdas -> conteos -> pantalla (index.html), todo en copia temporal.
# Compara con los archivos del sitio y cuenta de dónde sale el
# "4 / 1 / 79 celdas" de hoy. No escribe nada en la app.
# Uso: AIPORT_ROOT=<raíz de la app> python ch16_real.py   (segundos)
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
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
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


def spanish(line):
    """Pasa a español las palabras coreanas que imprimen las tools."""
    for ko, es in (("\ubbf8\ubd84\ub958", "sin clasificar"),
                   ("\uac80\uc0ac \ud1b5\uacfc: \ub300\uad04\ud638 "
                    "\uce78 \ub204\ub77d",
                    "verificado: celdas con corchete faltantes")):
        line = line.replace(ko, es)
    return re.sub("[\uac00-\ud7a3]+", "", line)


print("(1) correr otra vez las herramientas de datos, en orden")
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
        print("      " + spanish(x[:110]))
for n in ("raw_ko.json", "ledger.json", "tables.json",
          "cells.json", "texts_ko.json"):
    print(f"    {n:14s} igual al archivo del sitio: "
          f"{load(work / n) == load(DH / n)}")
led0 = load(DH / "ledger.json")
print("    sha256 del manuscrito (16):",
      load(work / "raw_ko.json")["sha256"],
      "| en el libro:", led0["built_from"]["ko"]["sha256_16"])
ra, rb = load(work / "raw_ko.json"), load(DH / "raw_ko.json")
print("    raw_ko sin contar la huella: capítulos iguales",
      ra["chapters"] == rb["chapters"],
      "/ tabla A-1 igual", ra["A1"] == rb["A1"])
print("    cuerpo del libro (editions) igual:",
      load(work / "ledger.json")["editions"] == led0["editions"])

# (2) construcción de pantalla: main() cambiando solo la salida
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "bhl", W / "build_housinglab.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.DATA, B.OUT = work, tmp / "site_housinglab"
B.HERE = tmp             # también omite copiar los archivos 3D
print("(2) build_housinglab.main() ->")
rc = B.main()
print("    valor devuelto (1 = hay palabra vetada):", rc)
page = (tmp / "site_housinglab" / "ko" / "index.html"
        ).read_text(encoding="utf-8")
old = W / "site_housinglab" / "ko" / "index.html"
oldp = old.read_text(encoding="utf-8") if old.is_file() else ""
print("    nuevo ko/index.html igual al construido:", oldp == page)
pat = r"<script src=\"/load3d[^>]*></script>"
print("    líneas solo en la carpeta construida:",
      re.findall(pat, oldp))
print("    igual sin esa línea:",
      re.sub(pat + r"\n?", "", oldp) == page)

# (3) contar en la pantalla
tabs = re.findall(r'<button type="button" data-tab="(\w+)"', page)
print("(3) pestañas:", tabs)
finds = re.search(r'<div class="finds">(.*?)</div></div>',
                  page, re.S).group(1)
big = [re.sub(r"<[^>]+>", " ", x).split()
       for x in finds.split("<div>") if x]
print("    primera pestaña, tres cajas: brecha", big[0][0],
      "pp al año | 'incierto' |", " ".join(big[2][:3]))


def pane(a, b=None):
    rx = rf'data-pane="{a}"(.*?)data-pane="{b}"' if b else \
        rf'data-pane="{a}"(.*)'
    return re.search(rx, page, re.S).group(1)


cells = re.findall(
    r'class="cell (\w+)" data-cell="([^"]+)"[^>]*'
    r'data-sm="(\w+)"', pane("cmap", "ladder"))
print("    cuadros del mapa de comparaciones:", len(cells))
print("      colores:", dict(Counter(c[0] for c in cells)))
for sm, what in (("main", "solo muestra principal"),
                 ("sens", "sensibilidad")):
    print(f"      {what}:",
          dict(Counter(c[0] for c in cells if c[2] == sm)))
print("      celdas 'peor, demostrado':",
      [c[1] for c in cells if c[0] == "shown_worse"])
led = pane("ledger")
rows = re.findall(r'<tr data-codes="([^"]*)"', led)
print("    tarjetas de capítulo", led.count('<section class="chap"'),
      "| filas de veredicto", len(rows))
print("      códigos:",
      dict(Counter(k for r in rows for k in r.split())))
seal = pane("seal", "ledger")
print("    filas de la tabla de sellos",
      seal.split("</thead>")[1].count("<tr>"),
      "| tarjetas de corrección",
      seal.count('<section class="chap"'))

# (4) celdas por tabla en el sitio
C = load(work / "cells.json")
ko = [c for c in C["cells"] if c["ed"] == "ko"]
byt = {}
for c in ko:
    k = next((p for p in ("shown_worse", "shown_better")
              if p in c["code"]),
             "below_yard" if "below_yard" in c["code"] else "other")
    byt.setdefault(c["table"], Counter())[k] += 1
print("(4) cells.json por tabla:")
for tb, v in byt.items():
    print(f"      {tb}: {dict(v)}")
print("    conteos:", C["counts"]["ko"])

# (5) el capítulo 16 no tiene celdas de veredicto
T = load(work / "tables.json")["editions"]["ko"]
for t in (t for t in T if t["ch"] == 16):
    n = sum("[" in x for r in t["rows"] for x in r)
    print(f"(5) {t['id']} sección {t['section'].split()[0]}: "
          f"{len(t['rows'])} filas, celdas con intervalo {n}")
shutil.rmtree(tmp)
