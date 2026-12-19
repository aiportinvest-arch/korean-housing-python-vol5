# ch09_try.py — 9장 직접 해 볼 것 (합성 자료 + 손산수).
# (1) HHFam 의 대차대조표 V = hs/(1−LTV), D = V − hs, F = 1 − hs 와 부동산 노출, 집값 10% 하락의 순자산 영향
# (2) 9.1a 절의 가상 가구 A·B
# (3) HHFam._stat 의 칸 정의를 numpy 로 옮겨, 가짜 12개월 성장으로 아홉 가구의 d = CE(w) − CE(0) 를 계산
import numpy as np

HS, LTV, W3, DEBT_REAL, NW_FLOOR = (0.3, 0.5, 0.7), (0.0, 0.4, 0.6), (0.05, 0.10, 0.20), 0.02, 0.01

print("(1) 집순비중 LTV   집 V   대출 D  금융 F  노출(w=10%)  집값−10% → 순자산")
for hs in HS:
    for ltv in LTV:
        V = hs / (1 - ltv); D = V - hs; F = 1 - hs
        print(f"    {hs:>5.0%} {ltv:>4.0%}  {V:5.2f}  {D:5.2f}  {F:5.2f}   {V + 0.10 * F:6.1%}      {-0.10 * V:+.1%}")

print("(2) 9.1a 가상 가구(순자산 5억 원, 단위 억 원)")
for nm, house, loan, fin in (("A", 3.0, 0.0, 2.0), ("B", 7.5, 4.5, 2.0)):
    nw = house - loan + fin; expo = house + 0.10 * fin
    print(f"    가구 {nm}: 집 {house}, 대출 {loan}, 금융 {fin} → 순자산 {nw}, 집 순비중 {(house-loan)/nw:.0%}, LTV {loan/house:.0%}, "
          f"부동산 노출 {expo:.1f}억({expo/nw:.0%}), 집값·부동산형 −10% → 순자산 {-0.10*expo/nw:+.1%}")


def ce(lg, g):                                    # ce8.ce
    if abs(g - 1.0) < 1e-12:
        return np.expm1(lg.mean(-1))
    a = (1.0 - g) * lg; m = a.max(-1, keepdims=True)
    return np.expm1((np.log(np.exp(a - m).mean(-1)) + m[..., 0]) / (1.0 - g))


rng = np.random.default_rng(9)
k = 295                                            # 실제 자료의 12개월 창 수와 비슷하게
z = rng.standard_normal((k, 3))
G_eq = np.exp(0.04 + 0.20 * z[:, 0])
G_bd = np.exp(0.015 + 0.05 * (0.2 * z[:, 0] + z[:, 1]))
house = 0.01 + 0.09 * (0.3 * z[:, 0] + z[:, 2])     # 걷어 낸 집 실질 로그 성장(연), 주식과 약하게
G_home = np.exp(house - 0.035)                     # 거주 주택: − 자가 비용(유지 2.5% + 세금 0.2% ≈ 3.5% 근사)
G_fre = np.exp(house + 0.010)                      # 금융형 부동산: + 임대 가산분(순) 1%
fin0 = 0.6 * G_eq + 0.4 * G_bd
print("(3) 합성 12개월 성장 295개 창, γ 4·6.5 의 d(%p), w = 5/10/20%")
print("    집순비중 LTV    γ=4: 5%   10%   20%    γ=6.5: 5%   10%   20%   하한 닿은 창")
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
