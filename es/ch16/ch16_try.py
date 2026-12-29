# Capítulo 16, pruébelo usted mismo: el patrón de celdas y reglas de
# veredicto de build_cells.py y las reglas de pantalla de cells_panes.py
# y hl_cells.js, sobre diez textos de celda copiados a mano de las
# tablas del libro. Las palabras de veredicto van en español; la regla
# de la palabra sola "peor" representa la regla coreana.
# Solo biblioteca estándar; no se llama a la app.
import re

RULES = [
    ("anomaly", r"anomal"),
    ("shown_worse", r"peor[^;]*demostrado|peor, demostrado|\bpeor\b"),
    ("shown_better", r"mejor[^;]*demostrado"),
    ("below_yard", r"bajo la vara"),
    ("uncertain", r"incierto"),
    ("zero_inside", r"incluye 0")]
CELL = re.compile(
    r"^(?P<pt>[+\-−]?\d[\d.,]*)\s*(?P<u>%p|%|points|puntos|pp)?"
    r"\s*\[(?P<iv>[^\]]+)\]\s*(?P<rest>.*)$")
PRIORITY = ("shown_worse", "shown_better", "shown_other",
            "anomaly", "uncertain")      # cells_panes.py línea 12


def codes(s):
    s = re.sub(r"\*\*", "", s)
    return [k for k, rx in RULES if re.search(rx, s, re.I)]


def num_s(s):
    s = s.strip().replace("−", "-").replace("+", "")
    return float(s.replace("%", "").replace("p", ""))


def prim(c):
    return next((k for k in PRIORITY if k in c), "uncertain")


def num(x):              # regla de cifras de cells_panes y hl_cells
    a = abs(x)
    s = (f"{x:.2f}" if a < 10 else
         f"{x:.1f}" if a < 100 else f"{x:.0f}")
    return s.replace("-", "−")


def bar(lo, hi, pt):     # hl_cells.js bar(): margen = ancho / 4
    pad = (hi - lo) * 0.25 or 0.5
    a, b = min(lo, 0) - pad, max(hi, 0) + pad

    def p(v):
        return (v - a) / (b - a) * 100
    return p(0), p(lo), max(p(hi) - p(lo), 0.6), p(pt)


# (nombre, texto de celda, texto de la columna de veredicto)
SAMPLES = [
    ("cap2 capital-KOSPI", "−7.2 [−19.7, +5.3] incierto", ""),
    ("cap2 casa-depós.",
     "−1.4 [−2.6, −0.1] incierto (bajo la vara)", ""),
    ("cap4 40% variable", "−0.47 [−0.93, −0.02]",
     "incierto (bajo la vara)"),
    ("cap8 casas (a)", "−2.8% [−5.5, −0.2]",
     "**peor, demostrado** (poder de compra)"),
    ("cap11 capital", "−0.88 [−1.54, −0.21]", "**peor, demostrado**"),
    ("cap11 resto", "−0.81 [−2.00, +0.39]", "incierto"),
    ("cap13 tres series", "42.9% [34.5, 51.3]",
     "**mejor, demostrado**"),
    ("cap14 resto 1,200m",
     "−1.23 [−1.70, −0.76] **peor, demostrado**", ""),
    ("cap14 sens. 1,200m", "−1.07 [−1.62, −0.52] peor", ""),
    ("cap14 sens. 600m", "−0.95 [−1.99, +0.09] incluye 0", "")]
count = {}
for name, cell, row_v in SAMPLES:
    m = CELL.match(cell.replace("**", "").strip())
    lo, hi = (num_s(x) for x in m["iv"].split(","))
    pt = num_s(m["pt"])
    vtext = m["rest"].strip() or row_v.replace("**", "")
    cd = codes(vtext)
    src = "celda" if m["rest"].strip() else "fila"
    k = prim(cd)
    count[k] = count.get(k, 0) + 1
    z, lf, w, e = bar(lo, hi, pt)
    print(f"{name}: punto {num(pt)}, intervalo "
          f"[{num(lo)}, {num(hi)}], de {src}")
    print(f"    códigos {cd} -> color {k}")
    print(f"    barra: cero {z:.1f}%, inicio {lf:.1f}%, ancho "
          f"{w:.1f}%, punto {e:.1f}%")
print("celdas por color:", count)

# 'peor, demostrado': figura 16-1 (muestra principal) frente al sitio
fig = {"ch8": (1, 6), "ch11": (1, 2), "ch14": (1, 6)}
site = {"ch8": (1, 6), "ch11": (1, 2), "ch14": (2, 9)}
print("peor, demostrado: figura 16-1",
      sum(v[0] for v in fig.values()), "celdas / sitio",
      sum(v[0] for v in site.values()), "celdas")
print("celdas del cap. 14: figura 16-1", fig["ch14"][1], "/ sitio",
      site["ch14"][1], "(incluye tres de sensibilidad)")
