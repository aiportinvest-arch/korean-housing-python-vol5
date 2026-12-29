"""Capítulo 10, datos reales: carga q1b_ib.IlliqFam (C10) en solo lectura,
la corre sobre el panel congelado kr_1bi y compara con lo guardado.
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch10_real.py
B registrado = 4,999. Sin argumento B = 399 (intervalos y cotas difieren
un poco). Con el argumento 4999 se reproducen los valores guardados."""
import json, os, sys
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

FROZ = ROOT / "book9_realestate" / "data9" / "frozen"
SAVED = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_i_b"
B_SMALL = int(sys.argv[1]) if len(sys.argv) > 1 else 399

df = pd.read_csv(FROZ / "kr_1bi.csv", index_col=0, parse_dates=True)
print(f"kr_1bi: {len(df)} meses {df.index[0]:%Y-%m} a "
      f"{df.index[-1]:%Y-%m}")
f = QB.make_c10(df, "kr")
print("familia", f.name, "q =", f.q, "vara", f.yard[0],
      "bloque L =", f.L)
print("celdas", f.cells)
phi = K.phi_hat(f.X[:, 3])
print(f"autocorrelación de orden 1 del índice phi = {phi:.3f}")

# 1) estimación: CE(de inmediato) - CE(fricción), pp
d = f.stat(f.X)
saved = json.loads((SAVED / "C10_kr" / "main.json").read_text(encoding="utf-8"))
print("\n[1] estimación d (pp al año): recalculada, guardada (main.json)")
for c, a, b in zip(f.cells, d, saved["d"]):
    print(f"  {c:8s} {a * 100:+.5f}  {b * 100:+.5f}"
          f"  dif. {abs(a - b):.1e}")

# 2) episodios de fricción (12 inicios, caso 1 = demora 6, sin rebaja)
ev_kr = f.friction_events()
dfu = pd.read_csv(FROZ / "us_1bi.csv", index_col=0, parse_dates=True)
ev_us = QB.make_c10(dfu, "us").friction_events()
fin = json.loads((SAVED / "C10_kr" / "c10final.json").read_text(encoding="utf-8"))
print(f"\n[2] episodios de fricción: Corea {ev_kr} (guardado "
      f"{fin['friction_events_sample']}), EE. UU. {ev_us}")

# 3) bootstrap menor: intervalo simultáneo y cota unilateral
g = K.rng_for(f.q, 0)
D = f.stat(f.X[K.sb_index(len(f.X), B_SMALL, f.L, g)])
J = K.judge9(d, D, f.yard)
_, U, c_up = Q.regret_bound(f, B=B_SMALL)
print(f"\n[3] B={B_SMALL}: c = {J['c']:.3f} "
      f"(guardada B=4999: {saved['c']:.3f}), cota c_up = {c_up:.3f} "
      f"(guardada {saved['c_up']:.3f})")
print(f"  celda    intervalo(B={B_SMALL})  intervalo(guardado)"
      f"  cota, guardada  código")
for i, c in enumerate(f.cells):
    print(f"  {c:8s} [{J['lo'][i]*100:+.3f}, {J['hi'][i]*100:+.3f}]   [{saved['lo'][i]*100:+.3f}, {saved['hi'][i]*100:+.3f}]"
          f"   {U[i]*100:.4f}     {saved['upper'][i]*100:.4f}    {J['code'][i]}")
print(f"  mayor cota / vara = "
      f"{max(saved['upper']) / f.yard[0]:.3f} (valores guardados)")

# 4) filtro 'la pérdida es pequeña': abre solo si ambas coberturas >= 95%
c0 = json.loads((SAVED / "C10_kr" / "cov0.json").read_text(encoding="utf-8"))
cs = json.loads((SAVED / "C10_kr" / "covstar.json").read_text(encoding="utf-8"))
gate = ev_kr > 0 and c0["cover_rate"] >= 0.95 and cs["cover_rate"] >= 0.95
print(f"\n[4] cobertura theta=0: {c0['cover_rate']:.3f} (R={c0['R']}), "
      f"x*={cs['theta']['x']:.4f}: {cs['cover_rate']:.3f}"
      f"\n    filtro {'abierto' if gate else 'cerrado'} "
      f"(guardado gate_open={fin['gate_open']})")
print(f"  pérdida poblacional en el mundo x* (pp): "
      f"{[round(p * 100, 4) for p in cs['pop']]}")
print(f"  mundos x* que dirían 'pequeña' por error: "
      f"{cs['false_small_events']}/{cs['R']}")
