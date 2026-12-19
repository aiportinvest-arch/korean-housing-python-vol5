"""3장 직접 해 볼 것 — q1b_i.add_on 의 식(RY·k − 유지 − 보유세)/12 를 임대 3 × 비용 3 으로 펼치고,
원고 표 3-0(집값 100당 1년 현금흐름)과 '가상 예'(매매 8억)를 산수로 다시 맞춘다. 평균 수준 하나로 셈한 예시다.
아홉 경우 결합 판정 규칙(모두 같은 쪽일 때만 판정)도 함수로 적는다.
"""
import math

MAINT = (0.010, 0.025, 0.035)       # q1b_i.py 20행
TAX_KR = (0.001, 0.002, 0.003)      # q1b_i.py 21행
RY = (0.030, 0.034, 0.046)          # 원고: 수도권 아파트 평균 총임대수익률 낮음·중간·높음
NAMES = ("낮음", "중간", "높음")

print("연 가산분(%) = RY·k - 유지 - 보유세  (수도권 아파트 평균 수준)")
print("           " + "  ".join(f"비용 {n}" for n in NAMES))
for r, n in enumerate(NAMES):
    print(f"임대 {n}   " + "  ".join(f"{(RY[r] - MAINT[c] - TAX_KR[c]) * 100:+7.2f}" for c in range(3)))

# 가격 2.3%(실질, 기하)에 월 가산분을 더한 총수익 — 엔진처럼 '월 수익 + 월 가산분'을 복리로
price = 0.023
for r, n in enumerate(NAMES):
    add_m = (RY[r] - MAINT[1] - TAX_KR[1]) / 12
    tot = math.expm1(12 * math.log1p(math.expm1(math.log1p(price) / 12) + add_m))
    print(f"임대 {n}·비용 중간: 월 가산분 {add_m * 100:.4f}% -> 연 총수익 약 {tot * 100:.2f}% (가격 몫 {price / tot:.0%})")

# 표 3-0: 집값 100당 1년 현금흐름(이자·세금·거래비용 전)
ry, vac, mgmt, maint, htax = 3.4, 0.08, 0.30, 2.5, 0.2
own = ry - maint - htax
rent = ry * (1 - vac) * (1 - mgmt) - maint - htax
jeon = -maint - htax
print(f"\n[표 3-0] 내가 사는 집 {own:+.2f} / 월세로 빌려준 집 {rent:+.2f} (받는 월세 {ry * (1 - vac) * (1 - mgmt):.2f}) / 전세로 빌려준 집 {jeon:+.2f}")
print(f"         전세 보증금을 이자 없이 쓰는 효과(전세가율 60% × 금리 3%) = {0.6 * 3:+.1f}")

# 원고 3.3절 가상 예: 매매 8억, 보증금 1억, 월세 200만 원
P, dep, mon, rate = 8e8, 1e8, 2e6, 0.03
gross = mon * 12 + dep * rate
print(f"\n[가상 예] 연 월세 {mon * 12 / 1e4:,.0f}만 원 + 보증금 운용 {dep * rate / 1e4:,.0f}만 원 = {gross / 1e4:,.0f}만 원, 매매가 대비 {gross / P:.2%}")
net = gross * (1 - vac) * (1 - mgmt) - P * (maint + htax) / 100
print(f"         공실·관리·수선·보유세를 빼면 {net / 1e4:+,.0f}만 원 (이자 전)")

# 전월세 전환율 × 전세가율 ≈ 집값 대비 임대수익률
for conv, jr in ((0.05, 0.6), (0.055, 0.6), (0.05, 0.7)):
    print(f"전환율 {conv:.1%} × 전세가율 {jr:.0%} = 집값 대비 {conv * jr:.2%}")


def combined(codes9):
    """아홉 경우가 모두 같은 쪽일 때만 판정(원고 3장 규칙). 하나라도 다르면 '불확실'."""
    if all(c == "improve" for c in codes9):
        return "improve"
    if all(c == "worsen" for c in codes9):
        return "worsen"
    return "uncertain"


print("\n결합 판정 예:", combined(["worsen"] * 8 + ["uncertain_zero_in"]), "/", combined(["worsen"] * 9))
