"""Capítulo 4, datos reales: llama al núcleo de cálculo q1b_ii (_win)
en solo lectura y recalcula C03 (seis celdas de préstamo) con el
panel congelado kr_1bii.
(1) ventanas, media, desv., rendimiento por riesgo (tabla 4-2)
(2) estimación d  (3) repite el veredicto con la misma semilla en
    B=399 (primera corrida) y B=999 (corrección bfix) y compara c,
    intervalos y etiquetas con ambos main.json  (4) sensibilidad con
    phi fijo y el valor crítico de la familia principal como piso.
Uso: AIPORT_ROOT=<raíz de la app> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch04_real.py"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable AIPORT_ROOT (raíz de la app)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import core9b as KB
import q1b_ii as L

R9 = ROOT / "book9_realestate"
ORIG = R9 / "results9_gcp" / "1b_ib_ii" / "results9" / "main_1b_ii"
BFIX = R9 / "results9_gcp" / "bfix" / "results9" / "bfixr_1b_ii"
df = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"kr_1bii: {len(df)} meses {df.index[0]:%Y-%m} a {df.index[-1]:%Y-%m}")

f = L.make_c03(df)       # deptos. capital, costo medio, phi por mundo
cols, sp = L._cols(f.X, f.phi)
print(f"sin suavizar {len(cols['p'])} meses, columna de margen = {sp},"
      f" ventanas de 10 años = {len(range(0, len(cols['p']) - 120))}")

# (1) tabla 4-2: media y desv. de la TIRM real (% al año), por riesgo
print("\ncelda           media    desv.   media/desv.  10% peor   bajo agua")
rows = [("sin préstamo", f.base)] + f.cases
ratio = {}
for nm, kw in rows:
    x, fl = L.windows(cols, 120, **kw)
    ratio[nm] = L._ratio(x)
    print(f"{nm:12s} {100 * x.mean():+6.2f}   {100 * x.std(ddof=1):5.2f}     {ratio[nm]:+6.3f}      {100 * np.quantile(x, .1):+5.2f}   {int((fl & 1).sum())}")

# (2) d = rendimiento por riesgo de la celda menos sin préstamo
d = f.stat(f.X)
saved_o = json.loads((ORIG / "C03_H_CAP_APT" / "main.json").read_text(encoding="utf-8"))
saved_b = json.loads((BFIX / "C03_H_CAP_APT" / "main.json").read_text(encoding="utf-8"))
c_cal = saved_b["c_cal"]
print("\nestimación d:", np.round(d, 4).tolist())
print("d guardado  :", np.round(saved_b["d"], 4).tolist(), " máx. dif.",
      float(np.max(np.abs(d - np.array(saved_b["d"])))))
print(f"c_cal calibrado (guardado, 500 peores mundos) = {c_cal:.4f}")

# (3) veredicto con la misma semilla (rng_for(43, 0)) y otro B
short = {"uncertain_below_yard": "bajo", "uncertain_zero_in": "cero",
         "worsen": "peor", "improve": "mejor"}
for B, saved, tag in ((399, saved_o, "primera corrida (B_MAIN 1999 // 5)"),
                      (999, saved_b, "bfix (B9_BMAIN=4999 -> 4999 // 5)")):
    t0 = time.time()
    g = K.rng_for(f.q, 0)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    J = KB.judge_c(d, D, f.yard, c_cal)
    print(f"\nB = {B}  [{tag}]  {time.time() - t0:.1f} s")
    print(f"  c_boot = {J['c_boot']:.4f} (guardado {saved['c_boot']:.4f}),"
          f"  c_used = {J['c_used']:.4f}")
    for i, nm in enumerate(f.cells):
        print(f"  {nm:10s} d {d[i]:+.3f}  s {J['s'][i]:.3f}  [{J['lo'][i]:+.3f},"
              f" {J['hi'][i]:+.3f}]  {short[J['code'][i]]:6s}"
              f" (guardado {short[saved['code'][i]]})")

# (4) phi fijo: mismo d, phi sin reestimar en las historias artificiales
fs = L.make_c03(df); fs.phi = K.phi_hat(df["P_H_CAP_APT"].values)
ds = fs.stat(fs.X)
Ds = fs.stat(fs.X[K.sb_index(len(fs.X), 999, fs.L, K.rng_for(fs.q, 0))])
Js = KB.judge_c(ds, Ds, fs.yard, 0.0)
c_main = float(saved_b["c_used"])
lab_floor = ["peor" if abs(ds[i]) - c_main * Js["s"][i] >= fs.yard[i]
             else "incierto" for i in range(6)]
print(f"\nphi fijo (phi = {fs.phi:.4f}): máx. dif. de d con la familia"
      f" principal {float(np.max(np.abs(ds - d))):.1e}")
print(f"  c_boot propio = {Js['c_boot']:.4f}: etiquetas",
      [short[c] for c in Js["code"]])
print(f"  c principal = {c_main:.4f} como piso: etiquetas", lab_floor)
print("  orden de celdas:", fs.cells)
