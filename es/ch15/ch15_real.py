# Capítulo 15, corrida real: llama rules_pane de build_housinglab.py
# en solo lectura para rehacer en memoria la pestaña de reglas, y prueba
# en una copia temporal cómo se corren los identificadores en serie
# (números b) al insertar una tabla. No escribe en la app.
# Uso: AIPORT_ROOT=<raíz de la app> python ch15_real.py
import html
import importlib.util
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
W = ROOT / "book9_web"
DH = W / "data_housinglab"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "bhl", W / "build_housinglab.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)     # solo nivel superior, sin main()


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def name(x):
    """número de tabla; si no, número de sección"""
    return x["no"] or "sección " + x["section"].split()[0]


def label(x):
    s = x["section"]
    if x["no"]:
        return x["no"]
    return s.split()[0] if s[0].isdigit() else "(tabla de veredictos)"


tables = load(DH / "tables.json")
t = load(DH / "texts_ko.json")
pane = B.rules_pane(t, "ko", tables, B.LOC["ko"])
print("(1) RULE_TABLES['ko'] =", B.RULE_TABLES["ko"])
print("    HTML de rules_pane:", len(pane), "caracteres,",
      pane.count("<details"), "cuadros <details>")
boxes = re.findall(r"<summary>(.*?)</summary>(.*?)</details>",
                   pane, re.S)
for i, (s, body) in enumerate(boxes):
    nrow = body.count("<tr>") - 1
    nos = re.findall(r"(\d+)\S* \u00b7 (\d+[-.]\d+)",
                     html.unescape(s))
    print(f"    cuadro {i + 1}: capítulo {nos[0][0]}, {nos[0][1]} "
          f"({nrow} filas, {body.count('<th>')} columnas)")
print("    cuadros de cómo leer:", len(B.HOW2["rules"]["ko"]))

byid = {x["id"]: x for x in tables["editions"]["ko"]}
print("(2) origen de las tablas elegidas")
for i in B.RULE_TABLES["ko"]:
    x = byid[i]
    how = ("título" if x["caption"]
           else "sin título, se usa el de la sección")
    print(f"    {i}: capítulo {x['ch']}, {name(x)}, {how}, "
          f"ban_hit={x['ban_hit']}")
print("    tablas coreanas con ban_hit activo (id, capítulo):",
      [(x["id"], x["ch"]) for x in tables["editions"]["ko"]
       if x["ban_hit"]])

print("(3) cómo trata table_html el texto de las celdas")
print("   ", B.md("**peor, demostrado** <b>etiqueta</b> & signo"))

# (4) una tabla antes del capítulo 14 en una copia del manuscrito
tmp = Path(tempfile.mkdtemp(prefix="ch15_"))
work = tmp / "data_housinglab"
shutil.copytree(DH / "tools", work / "tools")
for n in ("raw_en.json", "raw_es.json"):
    shutil.copy(DH / n, work / n)
raw = load(DH / "raw_ko.json")
src = Path(raw["src"]).read_text(encoding="utf-8")
i14 = src.index("# 14\uc7a5")          # título del capítulo 14
extra = ("*\ud45c 13-9. (tabla de prueba)*\n\n"   # "Tabla" en coreano
         "| a | b |\n|---|---|\n| 1 | 2 |\n\n")
(tmp / "ko_test.md").write_text(src[:i14] + extra + src[i14:],
                                encoding="utf-8")
raw["src"] = str(tmp / "ko_test.md")
(work / "raw_ko.json").write_text(
    json.dumps(raw, ensure_ascii=False), encoding="utf-8")
r = subprocess.run(
    [sys.executable, "-I", "-B",
     str(work / "tools" / "build_tables.py")],
    capture_output=True, text=True, encoding="utf-8")
assert r.returncode == 0, r.stderr
moved = {x["id"]: x
         for x in load(work / "tables.json")["editions"]["ko"]}
print("(4) mismos ids tras agregar una tabla al final del cap. 13")
for i in B.RULE_TABLES["ko"]:
    a, b = byid[i], moved[i]
    print(f"    {i}: era cap.{a['ch']} {label(a)}  ->  "
          f"ahora cap.{b['ch']} {label(b)}")


# (5) alternativa: clave (capítulo, número o título de sección)
def key(x):
    return (x["ch"], x["no"] or x["section"])


want = [key(byid[i]) for i in B.RULE_TABLES["ko"]]
found = {key(x): x["id"] for x in moved.values()}
print("(5) ids hallados otra vez con la clave (capítulo, número/sección):")
print("   ", [found[k] for k in want])
print("    mismas celdas:", all(
    moved[found[k]]["rows"] == byid[i]["rows"]
    for k, i in zip(want, B.RULE_TABLES["ko"])))
shutil.rmtree(tmp)
