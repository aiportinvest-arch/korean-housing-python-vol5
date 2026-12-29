# ch07_cover.py: capítulo 7, datos reales. Repite la cota superior de la
# pérdida por elegir (regret_bound) y su comprobación de cobertura
# (regret_coverage), en versión reducida.
# Completo: regret_bound B=4,999; regret_coverage R=500 mundos x B=999.
# Aquí: B=199, y R=40 x B=99.
# Con menos sorteos los números se mueven. Se imprimen junto a los
# guardados (bfix regret.json) solo para comparar el tamaño.
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_i as Q

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
rs = json.loads((ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_a/C06r_kr/regret.json").read_text(encoding="utf-8"))
fr = Q.make_c06(df, "kr", regret=True)

t0 = time.time()
r, U, c = Q.regret_bound(fr, B=199)
print(f"regret_bound B=199: c_up = {c:.3f} (guardado {rs['c_up']:.3f}),"
      f" {time.time() - t0:.1f} s")
print(f"  celdas con cota < vara {int((U < fr.yard).sum())}/75"
      f" (guardado {int((np.array(rs['upper']) < 0.0025).sum())}/75)")
i = fr.cells.index("g6.5-w0.2")
print(f"  celda de cota más baja g6.5, 20%: pérdida {r[i]*100:.2f}, cota"
      f" {U[i]*100:.2f} pp (guardado {rs['upper'][i]*100:.2f})")

t0 = time.time()
p0 = fr.pop_d({}, 0); p1 = fr.pop_d({}, 1)
print(f"pérdida poblacional (2 tray. de {K.LONG:,} meses): brecha máx. /"
      f" vara = {np.max(np.abs(p0 - p1)) / 0.0025:.3f} "
      f"(guardado {rs['coverage']['two_path_maxdiff_over_yard']:.3f}),"
      f" {time.time() - t0:.1f} s")
pop = (p0 + p1) / 2
for gg in ("1.0", "4.0", "6.5"):
    row = [pop[fr.cells.index(f'g{gg}-w{w}')] * 100 for w in ("0.0", "0.05", "0.1", "0.15", "0.2")]
    print(f"  g {gg}: pérdida poblacional " + " ".join(f"{x:.2f}" for x in row))

t0 = time.time()
cv = Q.regret_coverage(fr, R=40, B=99)
print(f"regret_coverage R=40, B=99: cobertura {cv['cover_rate']:.3f}, CP95 (fallo)"
      f" [{cv['cp95_miss'][0]:.3f}, {cv['cp95_miss'][1]:.3f}], "
      f"\n  por aversión al riesgo {cv['cover_rate_by_gamma']}, {time.time() - t0:.1f} s")
print(f"guardado (R=500, B=999): cobertura {rs['coverage']['cover_rate']:.3f}, regla 0.95"
      f" -> publicar 'dentro de la pérdida tolerada' {rs['verdict_valid']}")
