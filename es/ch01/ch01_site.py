"""Capítulo 1, libro de resultados: recuenta los números de la
primera pestaña del libro de Corea (79 celdas, 4 peor / 1 mejor,
las ocho tarjetas de preguntas) a partir de los JSON del sitio.

No importa la construcción del sitio (build_housinglab.py,
cells_panes.py, build_finds.py); escribe otra vez las mismas
reglas. Solo lectura. Entorno: AIPORT_ROOT. Las etiquetas en
español se dan aquí por id de celda y número de capítulo.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina antes AIPORT_ROOT (raíz de la app)."); sys.exit(1)
DATA = Path(os.environ["AIPORT_ROOT"]) / "book9_web" / "data_housinglab"
cells = json.loads((DATA / "cells.json").read_text(encoding="utf-8"))
led = json.loads((DATA / "ledger.json").read_text(encoding="utf-8"))

# cells_panes.py línea 12
PRIORITY = ("shown_worse", "shown_better", "shown_other", "anomaly",
            "uncertain")
LTV = {1: "40% variable", 2: "40% fijo", 3: "60% variable",
       4: "60% fijo", 5: "70% variable", 6: "70% fijo"}
ROW14 = {1: "Depto. región capital (sí)",
         2: "Depto. fuera de la capital (no)",
         3: "(sensibilidad) región capital, no regulada"}
PRICE = {1: "KRW 600 mill.", 2: "KRW 1,200 mill.",
         3: "KRW 2,000 mill."}
LABEL = {
    "ko-2-1-r3c3": "Casa unifamiliar, menos depósitos bancarios",
    "ko-8-2-r3c1": "Casa unifamiliar, (a) rend. total real",
    "ko-11-1-r1c1": "Depto. región capital, rend. por riesgo",
    "ko-13-1-r2c2": "Tercios iguales (aprox. 5.8%), recorte vs capital",
}
for r in LTV:
    LABEL[f"ko-4-1-r{r}c2"] = f"LTV {LTV[r]}, rend. por riesgo"
for r in ROW14:
    for c in PRICE:
        LABEL[f"ko-14-1-r{r}c{c}"] = f"{ROW14[r]}, {PRICE[c]}"


def prim(c):
    """Color de una celda = el código de mayor prioridad de su lista
    (si no, uncertain). Misma regla que cells_panes.prim."""
    return next((k for k in PRIORITY if k in c["code"]), "uncertain")


ko = [c for c in cells["cells"]
      if c["ed"] == "ko" and c["has_interval"]]
n = len(ko)
cnt = Counter(prim(c) for c in ko)
w, b = cnt["shown_worse"], cnt["shown_better"]
print(f"[De un vistazo, números grandes] celdas con intervalo {n} / "
      f"peor, demostrado {w} / mejor, demostrado {b} / "
      f"otras {n - w - b}")
print("  conteos guardados por build_finds:", cells["counts"]["ko"])
x = next(c for c in ko if c["id"] == "ko-2-1-r1c1")
print(f"  tarjeta: {x['point']} pp al año | casas (solo precio) menos "
      f"KOSPI: [{x['lo']}, {x['hi']}] -> incierto")
print("  tarjeta: incierto | donde terminan la mayoría")
print(f"  tarjeta: {w} / {b} | peor, demostrado en {w}; mejor, "
      f"demostrado en {b} (de {n} celdas)")

print("\n[celdas con veredicto]")
for c in ko:
    if prim(c) in ("shown_worse", "shown_better"):
        print(f"  Tabla {c['table']:<5} {LABEL[c['id']]}: {c['point']} "
              f"[{c['lo']}, {c['hi']}] -> {prim(c)}")

print("\n[bloques del mapa de comparaciones] tabla (número de celdas)")
blk = Counter(c["table"] for c in ko)
print("  " + ", ".join(f"{t}({k})" for t, k in blk.items()))

print("\n[la lista de códigos y el color difieren] "
      "(below_yard en el código, color de uncertain)")
for c in ko:
    if "below_yard" in c["code"]:
        print(f"  Tabla {c['table']} {LABEL[c['id']]}: "
              f"{c['code']} -> {prim(c)}")

TITLE = {
    2: "Solo el precio de la vivienda", 3: "Sumar la renta",
    4: "Con hipoteca",
    6: "Cuánto tiempo hasta que la compra rinda",
    7: "Agregar bienes raíces",
    8: "Crisis, tasas de interés e inflación",
    9: "El portafolio del propietario",
    10: "Cuando no se puede vender",
}
chs = led["editions"]["ko"]["chapters"]
print("\n[tarjetas de preguntas] capítulos con filas, primeros 8 "
      "(build_housinglab.overview línea 123)")
print("  capítulos sin filas de tabla:",
      [c["ch"] for c in chs if not c["rows"]])
for c in [c for c in chs if c["rows"]][:8]:
    print(f"  Capítulo {c['ch']:>2}  {TITLE[c['ch']]}")
print("  filas de tabla en todos los capítulos:",
      led["editions"]["ko"]["n_rows"])
