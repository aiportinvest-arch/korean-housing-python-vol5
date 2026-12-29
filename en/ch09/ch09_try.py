# ch09_try.py - Chapter 9, try it yourself (synthetic + by hand).
# (1) HHFam balance sheet V = hs/(1-LTV), D = V - hs, F = 1 - hs,
#     property exposure, effect of a 10% fall in house prices
# (2) the two made-up households A and B of section 9.1a
# (3) the cell definition of HHFam._stat in numpy: d = CE(w) - CE(0)
#     for nine households on made-up 12-month growth
import numpy as np

HS, LTV, W3, DEBT_REAL, NW_FLOOR = (0.3, 0.5, 0.7), (0.0, 0.4, 0.6), (0.05, 0.10, 0.20), 0.02, 0.01

print("(1) equity  LTV   home V  debt D  fin. F  "
      "expo(w=10%)  house -10% -> net worth")
for hs in HS:
    for ltv in LTV:
        V = hs / (1 - ltv); D = V - hs; F = 1 - hs
        print(f"    {hs:>5.0%} {ltv:>4.0%}  {V:5.2f}  {D:5.2f}  {F:5.2f}   {V + 0.10 * F:6.1%}      {-0.10 * V:+.1%}")

print("(2) 9.1a households (net worth KRW 500M, amounts in eok)")
for nm, house, loan, fin in (("A", 3.0, 0.0, 2.0), ("B", 7.5, 4.5, 2.0)):
    nw = house - loan + fin; expo = house + 0.10 * fin
    print(f"    {nm}: home {house}, loan {loan}, financial {fin}"
          f" -> net worth {nw}\n"
          f"       home equity share {(house-loan)/nw:.0%}, "
          f"LTV {loan/house:.0%}, "
          f"property exposure {expo:.1f} eok ({expo/nw:.0%})\n"
          f"       house and property fund -10% -> net worth "
          f"{-0.10*expo/nw:+.1%}")


def ce(lg, g):                                    # ce8.ce
    if abs(g - 1.0) < 1e-12:
        return np.expm1(lg.mean(-1))
    a = (1.0 - g) * lg; m = a.max(-1, keepdims=True)
    return np.expm1((np.log(np.exp(a - m).mean(-1)) + m[..., 0]) / (1.0 - g))


rng = np.random.default_rng(9)
k = 295                       # about the number of 12-month windows
z = rng.standard_normal((k, 3))
G_eq = np.exp(0.04 + 0.20 * z[:, 0])
G_bd = np.exp(0.015 + 0.05 * (0.2 * z[:, 0] + z[:, 1]))
# unsmoothed real log growth of the house (a year), weakly with stock
house = 0.01 + 0.09 * (0.3 * z[:, 0] + z[:, 2])
# own home: less owner costs (maintenance 2.5% + tax 0.2%, ~3.5%)
G_home = np.exp(house - 0.035)
# property fund: plus net rent add-on of 1%
G_fre = np.exp(house + 0.010)
fin0 = 0.6 * G_eq + 0.4 * G_bd
print("(3) synthetic 295 windows, d (pp) at gamma 4 and 6.5,"
      " w = 5/10/20%")
print("    equity LTV     g=4: 5%   10%   20%    g=6.5: 5%   10%   20%"
      "   floor hits")
for hs in HS:
    for ltv in LTV:
        V = hs / (1 - ltv); D = V - hs; F = 1 - hs
        nws, floor = [], 0
        for w in (0.0,) + W3:
            nw = V * G_home - D * np.exp(DEBT_REAL) + F * ((1 - w) * fin0 + w * G_fre)
            floor += int((nw < NW_FLOOR).sum()); nws.append(np.log(np.maximum(nw, NW_FLOOR)))
        row = []
        for g in (4.0, 6.5):
            c = np.array([ce(lg, g) for lg in nws]); row += list((c[1:] - c[0]) * 100)
        print(f"    {hs:>5.0%} {ltv:>4.0%}   " + " ".join(f"{x:+5.2f}" for x in row[:3]) + "    " + " ".join(f"{x:+5.2f}" for x in row[3:]) + f"   {floor}")
