"""Capítulo 10, datos reales: repite, en menor tamaño, la comprobación
de cobertura (cov0) exigida antes de publicar que la pérdida es pequeña.
Registrado: R=500 historias, B=999 cada una. Aquí R=100, B=199
(misma banda de semillas 4000).
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch10_cov.py [R] [B]"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ib as QB
import q1b_i as Q

R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
B = int(sys.argv[2]) if len(sys.argv) > 2 else 199
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bi.csv", index_col=0, parse_dates=True)
f = QB.make_c10(df, "kr")
t0 = time.time()

# population loss: two 1.2-million-month paths (theta = 0), averaged
p0 = f.pop_d({}, 0); p1 = f.pop_d({}, 1); pop = (p0 + p1) / 2
print("pérdida poblacional (pp, media de 2 tray. largas):",
      np.round(pop * 100, 5))
print(f"brecha entre trayectorias / vara = "
      f"{np.max(np.abs(p0 - p1)) / QB.YARD:.6f}  "
      f"({time.time() - t0:.0f} s)")

n = len(f.X); miss = 0; per_cell = np.zeros(len(f.cells), int); Us = []
for r in range(R):
    g = K.rng_for(f.q, 4000, 0, r)          # registered seed band
    Xr = f.X[K.sb_index(n, 1, f.L, g, total=n)[0]]      # new history
    _, U, _ = Q._rb(f, Xr, B, g)          # its one-sided joint bound
    bad = pop > U + 1e-12
    miss += bool(bad.any()); per_cell += bad; Us.append(U)
Us = np.array(Us)
print(f"\nR={R}, B={B}: mundos cuya cota cubre todas las celdas "
      f"{R - miss}/{R} = {1 - miss / R:.3f}")
print("  mundos sin cubrir por celda:",
      dict(zip(f.cells, per_cell.tolist())))
print("  cota mediana entre mundos (pp):",
      np.round(np.median(Us, 0) * 100, 4))
print("  cota menor (pp):", np.round(Us.min(0) * 100, 5))
saved = json.loads((ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_i_b" / "C10_kr" / "cov0.json").read_text(encoding="utf-8"))
print(f"guardado (R=500, B=999): cobertura {saved['cover_rate']:.3f}, rango "
      f"95% de fallos {np.round(saved['cp95_miss'], 3).tolist()}")
print(f"transcurrido {time.time() - t0:.0f} s")
