"""Capítulo 2, datos reales: rendimientos descriptivos, ventanas de
10 años, veredicto principal C01 y sensibilidad a la longitud de
bloque, recalculados del panel congelado kr_m (2001-01 a 2026-07).

El motor (core9, q1a) se importa en solo lectura y se compara con
lo guardado (main.json de 1a, descriptive.json).
Entorno: AIPORT_ROOT, PYTHONDONTWRITEBYTECODE=1, NUMBA_CACHE_DIR.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina antes AIPORT_ROOT (raíz de la app)."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402
import core9 as K    # noqa: E402
import q1a as Q      # noqa: E402

RES = B9 / "results9_gcp/1a/results9/main_1a"
kr = pd.read_csv(B9 / "data9/frozen/kr_m.csv", index_col=0,
                 parse_dates=True)
NM = {"H_CAP_APT": "Depto. capital",
      "H_NONCAP_APT": "Depto. resto",
      "H_DETACHED": "Unifamiliar", "KR_EQ": "KOSPI",
      "KR_BOND": "KTB", "CASH": "Depósitos"}

# 1) rendimiento real geométrico de todo el periodo
#    (libro original 2.1: 2.3 / 1.0 / -0.7 / 9.5 / 2.2 / 0.6)
lr = np.log1p(kr[list(NM)]).sub(np.log1p(kr["CPI"]), axis=0)
full = np.expm1(12 * lr.mean())
print(f"[todo el periodo] {kr.index[0]:%Y-%m} a {kr.index[-1]:%Y-%m}, "
      f"{len(kr)} meses, inflación "
      f"{np.expm1(12 * np.log1p(kr['CPI']).mean()) * 100:.2f}% al año")
for c in NM:
    print(f"  {NM[c]:<19} {full[c] * 100:+.2f}%")

# 2) ventanas de 10 años (como run9.describe) vs descriptive.json
desc = json.loads(
    (RES / "descriptive.json").read_text(encoding="utf-8"))
desc = desc["C01_windows"]["kr_10y"]
roll = np.expm1(lr.rolling(120).mean().dropna() * 12)
print(f"\n[ventanas de 10 años] {len(roll)} ventanas; la primera acaba "
      f"{roll.index[0]:%Y-%m}, la última {roll.index[-1]:%Y-%m}")
print("  con pérdida (guardado); percentil 10 / 50 / 90")
for c in NM:
    r = roll[c]
    print(f"  {NM[c]:<19}{np.mean(r < 0) * 100:5.1f}% "
          f"({desc[c]['neg_share'] * 100:5.1f}%)  "
          f"{r.quantile(.1) * 100:+.1f} / {r.median() * 100:+.1f} / "
          f"{r.quantile(.9) * 100:+.1f}")

# 3) veredicto C01 (B = 1,999) vs guardado; intervalos de una celda
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI",
        "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
J = f.main(B=K.B_MAIN, s=0)
sv = json.loads((RES / "C01_kr/main.json").read_text(encoding="utf-8"))
print(f"\n[veredicto C01] c = {J['c']:.4f} (guardado {sv['c']:.4f}), "
      f"códigos iguales {J['code'] == sv['code']}")
d, s = np.array(J["d"]), np.array(J["s"])
print("  celda                  d     s   familia (c)     "
      "una celda (1.96)")
cells = [(h, a) for h in ("Capital", "No cap.", "Unifam.")
         for a in ("KOSPI", "KTB", "Depósito")]
for i, (h, a) in enumerate(cells):
    nm = f"{h}-{a}"
    print(f"  {nm:<18}{d[i] * 100:+6.2f} {s[i] * 100:5.2f} "
          f"[{J['lo'][i] * 100:+6.1f}, {J['hi'][i] * 100:+5.1f}] "
          f"[{(d[i] - 1.96 * s[i]) * 100:+6.1f}, "
          f"{(d[i] + 1.96 * s[i]) * 100:+5.1f}]")
i = 8
print(f"  Unifam.-Depósito: extremo superior {J['hi'][i] * 100:+.2f} "
      f"> vara -0.50 -> {J['code'][i]}")
print(f"  |d| - c*s = {(abs(d[i]) - J['c'] * s[i]) * 100:+.2f} pp "
      "(se necesita 0.50)")

# 4) longitud de bloque (registrado: 6 y 24, solo cambios)
for Lb in (6.0, 24.0):
    f.L = Lb
    Jb = f.main(B=K.B_MAIN, s=0)
    ch = [k for k in range(9) if Jb["code"][k] != J["code"][k]]
    print(f"[sensibilidad de bloque L={Lb:.0f}] c = {Jb['c']:.3f}, "
          f"Capital-KOSPI [{Jb['lo'][0] * 100:+.1f}, "
          f"{Jb['hi'][0] * 100:+.1f}], celdas con otro código {ch}")
f.L = 12.0

# 5) celdas del libro de Corea (cells.json, tabla 2-1) contra
#    los valores del motor con una cifra decimal
cj = json.loads((B9.parent / "book9_web/data_housinglab/cells.json")
                .read_text(encoding="utf-8"))["cells"]
t21 = [c for c in cj if c["ed"] == "ko" and c["table"] == "2-1"]
bad = []
for c in t21:
    row = int(c["id"].split("-r")[1].split("c")[0])
    i = 3 * (row - 1) + int(c["id"].split("c")[-1]) - 1
    eng = [round(v * 100, 1)
           for v in (J["d"][i], J["lo"][i], J["hi"][i])]
    if eng != [c["point"], c["lo"], c["hi"]]:
        bad.append((c["id"], [c["point"], c["lo"], c["hi"]], eng,
                    round(J["d"][i] * 100, 4)))
print(f"\n[libro de resultados, tabla 2-1] {len(t21)} celdas; distintas "
      f"del motor (una cifra decimal): {len(bad)}")
for b in bad:
    print("  ", b)
