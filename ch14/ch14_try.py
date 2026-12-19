"""14장 직접 해 볼 것 — q1b_ii(v1)·q1b_ii2(v2)의 세금 함수를 표준 라이브러리로 옮겨 사례별 세액을 계산한다.
상수는 q1b_ii.py 27~41행, q1b_ii2.py 23~25행과 같다(기준일 2026-10-01 조문, 공시가격 = 시가 × 0.69 가정). 집값은 가상의 예다."""
EOK = 1e8
PUB = 0.69; FMV_N = 0.60; FMV_C = 0.60; D1, DN = 12 * EOK, 9 * EOK; CGX = 12 * EOK
PBR = [0.6e8, 1.5e8, 3e8, 1e30]; PRT = [0.001, 0.0015, 0.0025, 0.004]; PRT_SP = [0.0005, 0.001, 0.002, 0.0035]
CBR = [3e8, 6e8, 12e8, 25e8, 50e8, 94e8, 1e30]; CRT = [0.005, 0.007, 0.01, 0.013, 0.015, 0.02, 0.027]
IBR = [0.14e8, 0.5e8, 0.88e8, 1.5e8, 3e8, 5e8, 10e8, 1e30]; IRT = [0.06, 0.15, 0.24, 0.35, 0.38, 0.40, 0.42, 0.45]
LOC = 1.1; RSR, REXP, RCAP, ROVER = 0.14, 0.50, 2e7, 0.24; CGD = 2.5e6; CGS = 0.20; ACQ2 = 0.08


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
    return 0.01 if e <= 6 else ((e * 2 / 3 - 3) / 100 if e <= 9 else 0.03)


def fmv1(pv):                              # q1b_ii2._fmv1
    return 0.43 if pv <= 3e8 else (0.44 if pv <= 6e8 else 0.45)


def prop1(pv):                             # q1b_ii2._prop1
    return prog(pv * fmv1(pv), PBR, PRT_SP if pv <= 9e8 else PRT)


def hold_tax2(V, own, reg):                # q1b_ii2._hold_tax2 → (합계, 항목)
    pv = V * PUB
    if reg == 1:
        a, b = prop1(pv), prog(max(pv - D1, 0) * FMV_C, CBR, CRT)
        return a + b, {"재산세": a, "종부세": b}
    po = own * PUB
    new = prog(pv * FMV_N, PBR, PRT); chg = prog(po * FMV_N, PBR, PRT) - prop1(po)
    cpt = prog(max(pv + po - DN, 0) * FMV_C, CBR, CRT) - prog(max(po - D1, 0) * FMV_C, CBR, CRT)
    return new + chg + cpt, {"새 집 재산세": new, "기존 집 재산세 증가": chg, "종부세 증분": cpt}


def rent_tax(y, rded=0.0):                 # q1b_ii2._rent_tax (v2 기본공제 0)
    if y <= 0:
        return 0.0
    return max(y * (1 - REXP) - rded, 0) * RSR * LOC if y <= RCAP else y * (1 - REXP) * ROVER * LOC


def rent_tax_v1(y, rded=2e6):              # q1b_ii._win 128~133행(2주택, v1): 2천만 초과분만 종합과세
    base = y * (1 - REXP) - rded
    return max(base, 0) * RSR * LOC if y <= RCAP else (max(RCAP * (1 - REXP) - rded, 0) * RSR + (y - RCAP) * (1 - REXP) * ROVER) * LOC


def ltd(hy, ry, res_ok):                   # q1b_ii2._ltd
    if hy < 3:
        return 0.0
    return min(0.04 * hy, 0.4) + min(0.04 * ry, 0.4) if res_ok else min(0.06 + 0.02 * (hy - 3), 0.30)


man = lambda x: f"{x / 1e4:,.1f}만"
print("취득세율(1주택 본세):", ", ".join(f"{p:g}억 {acq1(p * EOK):.2%}" for p in (5, 6, 7.5, 9, 12)))
for P in (6, 12, 20):
    t1, _ = hold_tax2(P * EOK, P * EOK, 1); t2, parts = hold_tax2(P * EOK, P * EOK, 2)
    print(f"보유세 {P}억 집(첫해, 집값 그대로): 유일한 집 {man(t1)}원 / 두 번째 집 가계 증분 {man(t2)}원 = "
          + " + ".join(f"{k} {man(v)}" for k, v in parts.items()))
for y in (1.8e7, 2.0e7, 2.0001e7, 2.5e7):
    print(f"임대소득세 연 총수입 {y / 1e4:,.1f}만 원 → v2 {man(rent_tax(y))}원 (v1 방식 {man(rent_tax_v1(y))}원)")
print("장기보유특별공제 10년 보유: 표1", f"{ltd(10, 0, False):.0%}", "/ 표2(10년 거주)", f"{ltd(10, 10, True):.0%}",
      "/ 표2(2년 거주)", f"{ltd(10, 2, True):.0%}", "/ 2년 보유", f"{ltd(2, 2, True):.0%}")

# 양도세: 12억에 사서 10년 뒤 16억에 판 가상의 예(엔진 _win2 132~155행과 같은 식, 거래비용 왕복 3%: 취득 2%·매각 1%)
P0, V = 12 * EOK, 16 * EOK
for nm, reg, adj in (("유일한 집·비조정(거주 없음)", 1, 0), ("유일한 집·조정(거주 없음)", 1, 1), ("두 번째 집·비조정", 2, 0), ("두 번째 집·조정", 2, 1)):
    a_rt = (ACQ2 if adj else acq1(P0)) if reg == 2 else acq1(P0)
    gain = V * 0.99 - P0 * (1 + 0.02 + a_rt)
    if reg == 1:
        exempt = adj == 0                              # 보유 2년 이상 + (조정이면 거주 2년) — 여기선 거주 0
        tax = prog(gain * (V - CGX) / V * (1 - ltd(10, 0, False)) - CGD, IBR, IRT) * LOC if exempt else \
            prog(gain * (1 - ltd(10, 0, False)) - CGD, IBR, IRT) * LOC
    else:
        tax = (prog(gain - CGD, IBR, IRT) + max(gain - CGD, 0) * CGS) * LOC if adj else \
            prog(gain * (1 - ltd(10, 0, False)) - CGD, IBR, IRT) * LOC
    print(f"양도세 {nm}: 취득세율 {a_rt:.0%}, 차익 {gain / EOK:.3f}억 → 세액 {man(tax)}원")
