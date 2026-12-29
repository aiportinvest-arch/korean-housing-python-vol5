"""Capítulo 14, datos reales: llama en solo lectura las funciones de
impuestos numba y K4Fam de q1b_ii y q1b_ii2. (1) compara impuestos con
ch14_try.py, (2) recalcula las nueve celdas de la tabla 14-1 con
kr_1bii.csv congelado y compara con lo guardado. Mismo procedimiento
que 'rulecalc' de run9c2 (B 999, semilla rng_for(64, 0))."""
import json
import os
import sys
import time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd   # noqa: E402
import core9 as K                  # noqa: E402
import core9b as KB                # noqa: E402
import q1b_ii as L                 # noqa: E402
import q1b_ii2 as L2               # noqa: E402

EOK = L.EOK
PBR, PRT = L.PROP_BR, L.PROP_RT
CBR, CRT = L.CPT_BR, L.CPT_RT
c = L.consts()   # vector de constantes del motor

# ---- 1. funciones de impuestos llamadas directamente
print("[1] impuestos de las funciones del motor (KRW)")
print("  _acq1:", ", ".join(f"{p * 100:g}m {L._acq1(p * EOK):.2%}"
                            for p in (5, 6, 7.5, 9, 12)))
for P in (6, 12, 20):
    h = [L2._hold_tax2(P * EOK, P * EOK, reg, c[0], c[2], c[3],
                       c[4], c[5], PBR, PRT, CBR, CRT)
         for reg in (1, 2)]
    print(f"  _hold_tax2 {P * 100}m: reg1 {h[0]:,.0f}, "
          f"reg2 {h[1]:,.0f}")
for y in (1.8e7, 2.0e7, 2.0001e7, 2.5e7):
    tax = L2._rent_tax(y, c[7], c[8], L2.RENT_DED_V2, c[10],
                       c[11], c[15])
    print(f"  _rent_tax {y:,.0f}: {tax:,.0f}")
print("  _ltd(10,0,F) {:.2f}  _ltd(10,10,T) {:.2f}  "
      "_ltd(10,2,T) {:.2f}".format(L2._ltd(10, 0, False),
                                   L2._ltd(10, 10, True),
                                   L2._ltd(10, 2, True)))
print("  ADJ (supuesto de zona de ajuste):", L2.ADJ)

# ---- 2. Tabla 14-1: nueve celdas K4 v2
df = pd.read_csv(B9 / "data9" / "frozen" / "kr_1bii.csv",
                 index_col=0, parse_dates=True)
print(f"\n[2] kr_1bii {df.index[0]:%Y-%m} a {df.index[-1]:%Y-%m},"
      f" {len(df)} meses -> {len(df) - 1 - 120} ventanas de 10 años")
bf = B9 / "results9_gcp" / "bfix" / "results9" / "bfix_1b_ii_v2"
B = 999
NAMES = {"H_CAP_APT": "capital", "H_NONCAP_APT": "resto"}
rows = []
t0 = time.time()
for h, adj0 in (("H_CAP_APT", False), ("H_NONCAP_APT", False),
                ("H_CAP_APT", True)):
    for P in (6, 12, 20):
        f = L2.K4Fam(h, P * EOK, df)
        if adj0:
            f.adj = 0          # sensibilidad: no designada
        g = K.rng_for(f.q, 0)
        d = f.stat(f.X)
        D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
        J = KB.judge_c(d, D, f.yard, 0.0)
        tag = (f"K4v2{'s' if adj0 else ''}_{h}_{P}"
               f"{'_adj0' if adj0 else ''}")
        S = json.loads((bf / tag / "rulecalc.json")
                       .read_text(encoding="utf-8"))
        nm = ("(sens) " if adj0 else "") + NAMES[h]
        rows.append((nm, P, J, S, f.flags()))
print(f"  calculado en {time.time() - t0:.1f} s "
      f"(9 celdas x {B} remuestreos x dos libros)")
print(f"  {'celda':<20}{'d(pp)':>6}  {'intervalo':<16}código | igual")
for nm, P, J, S, fl in rows:
    same = (abs(J["d"][0] - S["d"][0]) < 1e-12
            and abs(J["lo"][0] - S["lo"][0]) < 1e-12
            and J["code"] == S["code"])
    print(f"  {nm + ' ' + str(P * 100) + 'm':<20}"
          f"{J['d'][0] * 100:>6.2f}  [{J['lo'][0] * 100:+.2f}, "
          f"{J['hi'][0] * 100:+.2f}]  {J['code'][0]}"
          f"  | {'sí' if same else 'no'}")
print("\n[3] informe del libro (MIRR real mediana, ventanas de 10 años;"
      "\n    p10 = percentil 10)")
for nm, P, J, S, fl in rows:
    a, b = fl["one_house_rented"], fl["second_house"]
    print(f"  {nm} {P * 100}m: trayectorias con pérdida "
          f"{a['loss_paths']}/{b['loss_paths']}")
    print(f"    única casa {a['mirr_q50']:+.2%} "
          f"(p10 {a['mirr_q10']:+.2%})")
    print(f"    segunda    {b['mirr_q50']:+.2%} "
          f"(p10 {b['mirr_q10']:+.2%})")
