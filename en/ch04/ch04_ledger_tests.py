"""Chapter 4: put the ledger kernel q1b_ii.windows/_win on paths with a
closed-form answer and compare with hand arithmetic (the checks of
run9c.py tests(), lines 272-305, rewritten to print the values).
The original engine is only imported, read-only.
Run: AIPORT_ROOT=<app root> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch04_ledger_tests.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Set the AIPORT_ROOT environment variable (app root folder)."); sys.exit(0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book9_realestate" / "engine9"))
import numpy as np
import q1b_ii as L

n = 300; z = np.zeros(n)
base = dict(acq_rt=0, sale_rt=0, maint=0, htax=0, vac=0, mgmt=0)
cols = {"p": z.copy(), "ry": z.copy(), "cash": z.copy(), "cpi": np.zeros(n + 1), "rate": z.copy(), "jr": z.copy()}


def show(name, got, want):
    print(f"{name:30s} ledger {got:+.10f}  hand {want:+.10f}"
          f"  diff {abs(got - want):.1e}")


# (1) nothing changes: MIRR 0, number of windows = n - H
x = L.windows(cols, **base)[0]
print(f"windows {len(x)} (n {n} - H 120), max |MIRR| {np.abs(x).max():.1e}")
# (2) 0.4% growth every month, no costs: (1.004)^12 - 1
g = 0.004; c2 = dict(cols, p=np.full(n, g))
show("(2) constant growth", L.windows(c2, **base)[0][0], (1 + g) ** 12 - 1)
# (3) rate near 0, LTV 60%: principal repaid counts as added payment
c3 = dict(c2, rate=np.full(n, 1e-9))
VT = (1 + g) ** 120; DT = 0.6 * (1 - 120 / 360)
show("(3) rate 0, LTV 60%", L.windows(c3, ltv=0.6, **base)[0][0], ((VT - DT) / (0.4 + 0.6 * 120 / 360)) ** 0.1 - 1)
# (4) transaction cost only: 2% to buy, 1% to sell
show("(4) one-time trade cost", L.windows(cols, acq_rt=0.02, sale_rt=0.01, maint=0, htax=0, vac=0, mgmt=0)[0][0], (0.99 / 1.02) ** 0.1 - 1)
# (5) a deposit is not income (mode 1; price and jeonse ratio flat)
c4 = dict(cols, jr=np.full(n, 0.6))
print(f"{'(5) flat deposit: MIRR':30s} {np.abs(L.windows(c4, mode=1, **base)[0]).max():.1e}")
# (6) one loan payment: KRW 100 million, 4% a year, 30 years
i = 4.0 / 1200; pmt = 1e8 * i / (1 - (1 + i) ** -360)
print(f"(6) 100M at 4%, 30 years: first payment KRW {pmt:,.0f},"
      f" principal KRW {pmt - 1e8 * i:,.0f}")
# (7) one home: acquisition tax rate (main tax) and one year of
#     holding tax (property tax + comprehensive property tax)
for P in (6e8, 7.5e8, 12e8, 20e8):
    ht = L._hold_tax(P, P, 1, L.PUB_RATIO, L.FMV_PROP_1, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N,
                     L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT)
    print(f"(7) KRW {P / 1e6:5.0f}M: acquisition {100 * L._acq1(P):.2f}%,"
          f" holding tax (v1) KRW {ht:,.0f} = {100 * ht / P:.3f}%")
# (8) same price path, only the loan ratio changes (rent 3%, deposits
#     2.4% a year, loan 4% a year): direction of leverage
c5 = dict(c2, ry=np.full(n, 0.03), cash=np.full(n, 0.002), rate=np.full(n, 4.0))
for gg in (0.001, 0.004):
    c6 = dict(c5, p=np.full(n, gg))
    row = [L.windows(c6, ltv=l)[0][0] for l in (0.0, 0.4, 0.7)]
    print(f"(8) growth {100 * gg:.1f}%/month: LTV 0/40/70% MIRR "
          + " / ".join(f"{100 * v:+.2f}%" for v in row))
print("All checks done")
