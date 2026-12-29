"""Capítulo 4: pone el núcleo q1b_ii.windows/_win en trayectorias
con respuesta exacta y compara con la aritmética a mano (las
revisiones de tests() en run9c.py, líneas 272-305, reescritas para
imprimir los valores). El motor solo se importa, en solo lectura.
Uso: AIPORT_ROOT=<raíz de la app> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch04_ledger_tests.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable AIPORT_ROOT (raíz de la app)."); sys.exit(0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book9_realestate" / "engine9"))
import numpy as np
import q1b_ii as L

n = 300; z = np.zeros(n)
base = dict(acq_rt=0, sale_rt=0, maint=0, htax=0, vac=0, mgmt=0)
cols = {"p": z.copy(), "ry": z.copy(), "cash": z.copy(), "cpi": np.zeros(n + 1), "rate": z.copy(), "jr": z.copy()}


def show(name, got, want):
    print(f"{name:30s} núcleo {got:+.10f}  a mano {want:+.10f}"
          f"  dif. {abs(got - want):.1e}")


# (1) sin cambios: TIRM 0, número de ventanas = n - H
x = L.windows(cols, **base)[0]
print(f"ventanas {len(x)} (n {n} - H 120), máx. |TIRM| {np.abs(x).max():.1e}")
# (2) 0.4% de alza cada mes, sin costos: (1.004)^12 - 1
g = 0.004; c2 = dict(cols, p=np.full(n, g))
show("(2) alza constante", L.windows(c2, **base)[0][0], (1 + g) ** 12 - 1)
# (3) tasa casi 0, LTV 60%: el capital pagado cuenta como aporte
c3 = dict(c2, rate=np.full(n, 1e-9))
VT = (1 + g) ** 120; DT = 0.6 * (1 - 120 / 360)
show("(3) tasa 0, LTV 60%", L.windows(c3, ltv=0.6, **base)[0][0], ((VT - DT) / (0.4 + 0.6 * 120 / 360)) ** 0.1 - 1)
# (4) solo costo de transacción: 2% al comprar, 1% al vender
show("(4) costo único de compraventa", L.windows(cols, acq_rt=0.02, sale_rt=0.01, maint=0, htax=0, vac=0, mgmt=0)[0][0], (0.99 / 1.02) ** 0.1 - 1)
# (5) el depósito no es ingreso (mode 1; precio y razón jeonse fijos)
c4 = dict(cols, jr=np.full(n, 0.6))
print(f"{'(5) depósito fijo: TIRM':30s} {np.abs(L.windows(c4, mode=1, **base)[0]).max():.1e}")
# (6) un pago: KRW 100 millones, 4% al año, 30 años
i = 4.0 / 1200; pmt = 1e8 * i / (1 - (1 + i) ** -360)
print(f"(6) 100 mill. al 4%, 30 años: primer pago KRW {pmt:,.0f},"
      f" capital KRW {pmt - 1e8 * i:,.0f}")
# (7) una casa: tasa del impuesto de adquisición y un año de
#     impuesto de tenencia (predial + predial integral)
for P in (6e8, 7.5e8, 12e8, 20e8):
    ht = L._hold_tax(P, P, 1, L.PUB_RATIO, L.FMV_PROP_1, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N,
                     L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT)
    print(f"(7) KRW {P / 1e6:5.0f} mill.: adquisición {100 * L._acq1(P):.2f}%,"
          f" tenencia (v1) KRW {ht:,.0f} = {100 * ht / P:.3f}%")
# (8) misma trayectoria, solo cambia el LTV (renta 3%, depósitos
#     2.4% al año, préstamo 4% al año): sentido del apalancamiento
c5 = dict(c2, ry=np.full(n, 0.03), cash=np.full(n, 0.002), rate=np.full(n, 4.0))
for gg in (0.001, 0.004):
    c6 = dict(c5, p=np.full(n, gg))
    row = [L.windows(c6, ltv=l)[0][0] for l in (0.0, 0.4, 0.7)]
    print(f"(8) alza {100 * gg:.1f}%/mes: LTV 0/40/70% TIRM "
          + " / ".join(f"{100 * v:+.2f}%" for v in row))
print("Todas las revisiones terminadas")
