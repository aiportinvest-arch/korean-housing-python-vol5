"""Capítulo 6: da las mismas entradas a las funciones de impuestos de v1
(q1b_ii) y v2 (q1b_ii2) y muestra en números qué cambió (solo lectura).
(1) deducción por tenencia larga: v1 'años x 8%, máx. 80%' vs. tablas v2
(2) impuesto a la tenencia, una casa, v1 y v2  (3) impuesto a la renta v2
(4) misma trayectoria de precio (1.5x en 10 años), residencia 0 o 24
    meses, zona ajustada 0 o 1: TIRM después de impuestos (libro v2).
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch06_tax.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book9_realestate" / "engine9"))
import numpy as np
import q1b_ii as L
import q1b_ii2 as L2

# (1)
print("(1) deducción tenencia larga (%)   3 a   5 a   10 a  15 a  20 a")
v1 = [min(0.08 * h, 0.8) if h >= 3 else 0.0 for h in (3, 5, 10, 15, 20)]
print("   v1 (años x 8%, máx. 80%)        " + "  ".join(f"{100 * x:4.0f}" for x in v1))
print("   v2 tabla 1 (nunca habitada)     " + "  ".join(f"{100 * L2._ltd(h, 0, False):4.0f}" for h in (3, 5, 10, 15, 20)))
print("   v2 tabla 2 (habitada 2 años)    " + "  ".join(f"{100 * L2._ltd(h, 2, True):4.0f}" for h in (3, 5, 10, 15, 20)))
print("   v2 tabla 2 (habitada siempre)   " + "  ".join(f"{100 * L2._ltd(h, h, True):4.0f}" for h in (3, 5, 10, 15, 20)))

# (2)
PBR, PRT, CBR, CRT = L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT
print("\n(2) impuesto a la tenencia, una casa (KRW al año)\n"
      "   precio    v1 _hold_tax   v2 _hold_tax2  C03 simple 0.2%")
for P in (3e8, 6e8, 12e8, 20e8):
    a = L._hold_tax(P, P, 1, L.PUB_RATIO, L.FMV_PROP_1, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N, PBR, PRT, CBR, CRT)
    b = L2._hold_tax2(P, P, 1, L.PUB_RATIO, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N, PBR, PRT, CBR, CRT)
    print(f"   {P / 1e6:5.0f}M  {a:13,.0f}  {b:13,.0f}  {P * L.HTAX_SIMPLE:13,.0f}")

# (3)
print("\n(3) impuesto a la renta v2 (con local, deducción básica 0)")
for y in (1.0e7, 2.0e7, 2.1e7, 3.0e7):
    print(f"   renta bruta {y / 1e6:4.0f}M al año -> KRW {L2._rent_tax(y, L.RENT_SEP_RATE, L.RENT_EXP, 0.0, L.RENT_SEP_CAP, L.RENT_OVER_RATE, L.LOCAL):10,.0f}")

# (4) 1.5x en 10 años (inflación, depósitos, renta y costos en 0):
#     solo cambia el impuesto a la ganancia de capital
n = 200; z = np.zeros(n)
cols = {"p": np.full(n, 1.5 ** (1 / 120) - 1), "ry": z.copy(), "cash": z.copy(), "cpi": np.zeros(n + 1), "rate": z.copy(), "jr": z.copy()}
base = dict(acq_rt=0, sale_rt=0, maint=0, vac=0, mgmt=0)
print("\n(4) 10 años, valor 1.5x (sin otros flujos): TIRM neta de impuestos")
for P0 in (6e8, 10e8):
    for adj in (0, 1):
        row = []
        for rm in (0, 24):
            x = L2.windows2(cols, 120, P0=P0, adj=adj, res_m=rm, **base)[0][0]
            row.append(x)
        print(f"   {P0 / 1e6:5.0f}M, zona ajustada {adj}: siempre alquilada"
              f" {100 * row[0]:.3f}% / habitada 2 a {100 * row[1]:.3f}%"
              f"\n          (sin impuestos {100 * (1.5 ** 0.1 - 1):.3f}% antes de"
              f" adquisición, tenencia y ganancia)")
