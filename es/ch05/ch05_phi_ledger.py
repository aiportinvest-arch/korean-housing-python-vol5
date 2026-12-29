"""Capítulo 5: hasta dónde el supuesto sobre phi llega a los
cálculos de los capítulos 4 y 6. Llama en solo lectura a q1b_ii
(familia C03) y q1b_ii2.breakeven2 y rehace solo las
estimaciones, con phi en 0, la mitad, el estimado y el superior
95%, sobre kr_1bii (sin bootstrap, sin veredicto).
Uso: AIPORT_ROOT=<raíz de la app> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch05_phi_ledger.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable AIPORT_ROOT (raíz de la app)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L
import q1b_ii2 as L2

df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
r = df["P_H_CAP_APT"].values; n = len(r)
ph = K.phi_hat(r); se = np.sqrt((1 - ph ** 2) / n)
levels = (("phi=0", 0.0), ("mitad", ph / 2), ("phi est.", ph),
          ("sup95", ph + 1.96 * se))
print(f"deptos. capital kr_1bii: n {n}, phi estimado {ph:.4f},"
      f" superior 95% {ph + 1.96 * se:.4f}")

f = L.make_c03(df)
print("\n[C03] media de TIRM real en ventanas de 10 años (% al año)"
      " y diferencia d por riesgo (celda - sin préstamo)")
print("nivel     sin préstamo   70% fijo   d: "
      + "  ".join(c for c in f.cells))
for lab, p in levels:
    f.phi = p
    cols, _ = L._cols(f.X, f.phi)
    m0 = L.windows(cols, 120, **f.base)[0].mean()
    m7 = L.windows(cols, 120, **f.cases[5][1])[0].mean()
    d = f.stat(f.X)
    print(f"{lab:8s}  {100 * m0:+7.2f}      {100 * m7:+7.2f}     "
          + "  ".join(f"{v:+.3f}" for v in d))

print("\n[C05 v2] deptos. capital, siempre rentados (adj 1, "
      "residencia 0):\nfracción p(h) de ventanas que superan "
      "depósitos, y h*")
Z = np.column_stack([df["P_H_CAP_APT"], df["RY_H_CAP_APT"], df["CASH"], df["CPI"], df["RATE"], np.zeros(n), np.zeros(n), np.zeros(n)])
for lab, p in levels:
    cols, _ = L._cols(Z, p)
    hs, ps = L2.breakeven2(cols, 1, 0)
    hs_txt = "ninguno en 20" if hs > L2.HMAX else f"{hs} años"
    print(f"{lab:8s} h* {hs_txt:13s} p(1,3,5,10,15,20) = "
          + " ".join(f"{ps[h - 1]:.2f}" for h in (1, 3, 5, 10, 15, 20)))
cols, _ = L._cols(Z, None)
print(f"(sin phi = reestimado como en la corrida principal:"
      f" h* {L2.breakeven2(cols, 1, 0)[0]}, 21 = ninguno en 20 años)")
