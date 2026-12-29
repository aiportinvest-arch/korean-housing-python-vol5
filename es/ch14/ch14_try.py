"""Capítulo 14, pruébelo usted mismo: las funciones de impuestos de
q1b_ii (v1) y q1b_ii2 (v2) rehechas con la biblioteca estándar.
Constantes de q1b_ii.py líneas 27-41 y q1b_ii2.py 23-25 (ley al
2026-10-01; valor catastral = 0.69 x precio de mercado, supuesto).
Precios de casas inventados. Dinero en wones (KRW)."""
EOK = 1e8                          # KRW 100 millones
PUB = 0.69
FMV_N = FMV_C = 0.60
D1, DN = 12 * EOK, 9 * EOK
CGX = 12 * EOK
PBR = [0.6e8, 1.5e8, 3e8, 1e30]
PRT = [0.001, 0.0015, 0.0025, 0.004]
PRT_SP = [0.0005, 0.001, 0.002, 0.0035]
CBR = [3e8, 6e8, 12e8, 25e8, 50e8, 94e8, 1e30]
CRT = [0.005, 0.007, 0.01, 0.013, 0.015, 0.02, 0.027]
IBR = [0.14e8, 0.5e8, 0.88e8, 1.5e8, 3e8, 5e8, 10e8, 1e30]
IRT = [0.06, 0.15, 0.24, 0.35, 0.38, 0.40, 0.42, 0.45]
LOC = 1.1
RSR, REXP, RCAP, ROVER = 0.14, 0.50, 2e7, 0.24
CGD, CGS, ACQ2 = 2.5e6, 0.20, 0.08


def prog(x, br, rt):                       # q1b_ii._prog
    t = lo = 0.0
    if x <= 0:
        return 0.0
    for hi, r in zip(br, rt):
        if x > lo:
            t += (min(x, hi) - lo) * r
        lo = hi
    return t


def acq1(P):                               # q1b_ii._acq1
    e = P / 1e8
    if e <= 6:
        return 0.01
    return (e * 2 / 3 - 3) / 100 if e <= 9 else 0.03


def fmv1(pv):                              # q1b_ii2._fmv1
    return 0.43 if pv <= 3e8 else (0.44 if pv <= 6e8 else 0.45)


def prop1(pv):                             # q1b_ii2._prop1
    return prog(pv * fmv1(pv), PBR, PRT_SP if pv <= 9e8 else PRT)


def hold_tax2(V, own, reg):                # q1b_ii2._hold_tax2
    pv = V * PUB
    if reg == 1:
        a = prop1(pv)
        b = prog(max(pv - D1, 0) * FMV_C, CBR, CRT)
        return a + b, {"predial": a, "integral": b}
    po = own * PUB
    new = prog(pv * FMV_N, PBR, PRT)
    chg = prog(po * FMV_N, PBR, PRT) - prop1(po)
    cpt = (prog(max(pv + po - DN, 0) * FMV_C, CBR, CRT)
           - prog(max(po - D1, 0) * FMV_C, CBR, CRT))
    return new + chg + cpt, {"casa nueva": new,
                             "alza en la casa vieja": chg,
                             "integral adicional": cpt}


def rent_tax(y, rded=0.0):                 # v2, deducción 0
    if y <= 0:
        return 0.0
    if y <= RCAP:
        return max(y * (1 - REXP) - rded, 0) * RSR * LOC
    return y * (1 - REXP) * ROVER * LOC


def rent_tax_v1(y, rded=2e6):              # v1, segunda casa
    base = y * (1 - REXP) - rded
    if y <= RCAP:
        return max(base, 0) * RSR * LOC
    return (max(RCAP * (1 - REXP) - rded, 0) * RSR
            + (y - RCAP) * (1 - REXP) * ROVER) * LOC


def ltd(hy, ry, res_ok):                   # q1b_ii2._ltd
    if hy < 3:
        return 0.0
    if res_ok:
        return min(0.04 * hy, 0.4) + min(0.04 * ry, 0.4)
    return min(0.06 + 0.02 * (hy - 3), 0.30)


def won(x):
    return f"KRW {x:,.0f}"


print("tasa del impuesto de compra (una casa):",
      ", ".join(f"{p * 100:g}m {acq1(p * EOK):.2%}"
                for p in (5, 6, 7.5, 9, 12)))
for P in (6, 12, 20):
    t1, _ = hold_tax2(P * EOK, P * EOK, 1)
    t2, parts = hold_tax2(P * EOK, P * EOK, 2)
    print(f"impuesto de tenencia, casa de {P * 100}m (año 1):")
    print(f"  única {won(t1)} / como segunda suma {won(t2)} =")
    for k, v in parts.items():
        print(f"    {k}: {won(v)}")
for y in (1.8e7, 2.0e7, 2.0001e7, 2.5e7):
    print(f"impuesto a la renta, alquiler bruto {won(y)}: v2 "
          f"{won(rent_tax(y))} (v1 {won(rent_tax_v1(y))})")
print("deducción por tenencia, 10 años: tabla 1",
      f"{ltd(10, 0, False):.0%} / tabla 2 (10 años habitada)",
      f"{ltd(10, 10, True):.0%}")
print("  tabla 2 (2 años habitada)", f"{ltd(10, 2, True):.0%}",
      "/ 2 años tenida", f"{ltd(2, 2, True):.0%}")

# ganancia: comprar en 1,200 mill. y vender en 1,600 diez años después
# (inventado; _win2 del motor; costos 2% al comprar, 1% al vender)
P0, V = 12 * EOK, 16 * EOK
CASES = (("única, fuera de zona", 1, 0),
         ("única, en zona de ajuste", 1, 1),
         ("segunda, fuera de zona", 2, 0),
         ("segunda, en zona de ajuste", 2, 1))
for nm, reg, adj in CASES:
    a_rt = (ACQ2 if adj else acq1(P0)) if reg == 2 else acq1(P0)
    gain = V * 0.99 - P0 * (1 + 0.02 + a_rt)
    cut = 1 - ltd(10, 0, False)
    if reg == 1 and adj == 0:      # exento hasta 1,200 mill.
        tax = prog(gain * (V - CGX) / V * cut - CGD, IBR, IRT) * LOC
    elif reg == 1 or adj == 0:
        tax = prog(gain * cut - CGD, IBR, IRT) * LOC
    else:                          # sobretasa, sin deducción
        tax = (prog(gain - CGD, IBR, IRT)
               + max(gain - CGD, 0) * CGS) * LOC
    print(f"impuesto a la ganancia, {nm}: compra {a_rt:.0%}, "
          f"ganancia {gain / EOK:.3f} (x100 mill.) -> {won(tax)}")
