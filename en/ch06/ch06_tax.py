"""Chapter 6: feed the same inputs to the tax functions of v1 (q1b_ii) and
v2 (q1b_ii2) and see in numbers what changed (read-only import).
(1) long-holding deduction: v1 'years x 8%, max 80%' vs v2 Tables 1 and 2
(2) holding tax of one home, v1 and v2  (3) rental income tax, v2
(4) same price path (1.5x after 10 years), residence 0 or 24 months,
    adjusted area 0 or 1: after-tax MIRR and capital gains tax (v2 ledger).
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch06_tax.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book9_realestate" / "engine9"))
import numpy as np
import q1b_ii as L
import q1b_ii2 as L2

# (1)
print("(1) long-holding deduction (%)   held 3y   5y   10y   15y   20y")
v1 = [min(0.08 * h, 0.8) if h >= 3 else 0.0 for h in (3, 5, 10, 15, 20)]
print("   v1 (years x 8%, max 80%)        " + "  ".join(f"{100 * x:4.0f}" for x in v1))
print("   v2 Table 1 (never lived in)     " + "  ".join(f"{100 * L2._ltd(h, 0, False):4.0f}" for h in (3, 5, 10, 15, 20)))
print("   v2 Table 2 (lived in 2 years)   " + "  ".join(f"{100 * L2._ltd(h, 2, True):4.0f}" for h in (3, 5, 10, 15, 20)))
print("   v2 Table 2 (lived in all along) " + "  ".join(f"{100 * L2._ltd(h, h, True):4.0f}" for h in (3, 5, 10, 15, 20)))

# (2)
PBR, PRT, CBR, CRT = L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT
print("\n(2) holding tax, one home (KRW a year)\n"
      "   price     v1 _hold_tax   v2 _hold_tax2  C03 simple 0.2%")
for P in (3e8, 6e8, 12e8, 20e8):
    a = L._hold_tax(P, P, 1, L.PUB_RATIO, L.FMV_PROP_1, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N, PBR, PRT, CBR, CRT)
    b = L2._hold_tax2(P, P, 1, L.PUB_RATIO, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N, PBR, PRT, CBR, CRT)
    print(f"   {P / 1e6:5.0f}M  {a:13,.0f}  {b:13,.0f}  {P * L.HTAX_SIMPLE:13,.0f}")

# (3)
print("\n(3) rental income tax v2 (local tax in, basic deduction 0)")
for y in (1.0e7, 2.0e7, 2.1e7, 3.0e7):
    print(f"   gross rent {y / 1e6:4.0f}M a year -> KRW {L2._rent_tax(y, L.RENT_SEP_RATE, L.RENT_EXP, 0.0, L.RENT_SEP_CAP, L.RENT_OVER_RATE, L.LOCAL):10,.0f}")

# (4) 1.5x after 10 years (inflation, deposits, rent, costs all 0):
#     only the capital gains tax differs
n = 200; z = np.zeros(n)
cols = {"p": np.full(n, 1.5 ** (1 / 120) - 1), "ry": z.copy(), "cash": z.copy(), "cpi": np.zeros(n + 1), "rate": z.copy(), "jr": z.copy()}
base = dict(acq_rt=0, sale_rt=0, maint=0, vac=0, mgmt=0)
print("\n(4) held 10 years, value 1.5x (no other flows): after-tax MIRR")
for P0 in (6e8, 10e8):
    for adj in (0, 1):
        row = []
        for rm in (0, 24):
            x = L2.windows2(cols, 120, P0=P0, adj=adj, res_m=rm, **base)[0][0]
            row.append(x)
        print(f"   {P0 / 1e6:5.0f}M, adjusted area {adj}: rented all along"
              f" {100 * row[0]:.3f}% / lived 2 y {100 * row[1]:.3f}%"
              f"\n          (untaxed {100 * (1.5 ** 0.1 - 1):.3f}% less acquisition,"
              f" holding and gains taxes)")
