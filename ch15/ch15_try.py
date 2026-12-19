# 15장 직접 해 볼 것: 표 15-2(2026-10-01 기준 사실)를 산수로 확인한다. 엔진 계산이 아니며 비중을 추천하지 않는다.
# 계좌·상품·금액은 모두 가상이다. 표준 라이브러리만 쓴다.
import sys

sys.stdout.reconfigure(encoding="utf-8")

RISK_CAP = 0.70                                  # DC·IRP 위험자산 한도(시행규칙 §10①)
CREDIT_CAP = 900                                 # 연금저축+퇴직연금 세액공제 대상 합계(만 원)
SAVINGS_CAP = 600                                # 그 안에서 연금저축 몫(만 원)
PAY_CAP = 1800                                   # 연금계좌 납입 합계(만 원)
PENSION_TAX = {"70세 미만": 0.05, "70~80세": 0.04, "80세 이상": 0.03, "연금 외 수령": 0.165}

# (1) 위험자산 한도
bal = 10_000
print(f"(1) DC·IRP 적립금 {bal:,}만 원 → 위험자산(리츠·리츠 ETF 포함) 상한 {bal * RISK_CAP:,.0f}만 원")


# (1b) 가상 계좌의 위험자산 합계 점검: 리츠·리츠 ETF·주식형 펀드는 원리금 비보장이라 70% 안에 합산
def risk_check(holdings):
    total = sum(v for _, v, _ in holdings)
    risky = sum(v for _, v, r in holdings if r)
    return total, risky, risky / total


acct = [("예금형 상품", 2_500, False), ("주식형 펀드", 4_000, True), ("리츠 ETF", 2_000, True), ("상장 리츠", 1_500, True)]
tot, risky, share = risk_check(acct)
print(f"(1b) 가상 계좌 {tot:,}만 원 중 위험자산 {risky:,}만 원 = {share:.0%} → 한도 {'안' if share <= RISK_CAP else '초과'}"
      f" (초과분 {max(0, risky - tot * RISK_CAP):,.0f}만 원)")


# (2) 세액공제: 연금저축은 600만 원까지, 퇴직연금과 합쳐 900만 원까지
def credit(savings, irp, rate):
    s = min(savings, SAVINGS_CAP)
    base = min(s + irp, CREDIT_CAP)
    return base, base * rate


for pay in (600, 900, 1200):
    base, c12 = credit(0, pay, 0.12)
    print(f"(2) IRP에만 연 {pay:,}만 원 → 공제 대상 {base:,}만 원, 세액공제 12% {c12:,.0f}만 원 / 15% {base * 0.15:,.0f}만 원")
for s, i in ((900, 0), (600, 300), (300, 600)):
    base, c = credit(s, i, 0.12)
    print(f"(2b) 연금저축 {s}만 + IRP {i}만 → 공제 대상 {base}만 원, 12% 공제 {c:,.0f}만 원")
print(f"(2c) 두 계좌 합계 2,000만 원을 넣으려 하면 납입 한도 {PAY_CAP:,}만 원을 {2000 - PAY_CAP}만 원 넘는다")

# (3) 받을 때 세금(1,000만 원 기준)
for k, r in PENSION_TAX.items():
    print(f"(3) 1,000만 원을 {k}에 받으면 세금 {1000 * r:.1f}만 원 ({r:.1%})")

# (4) 계좌 밖과 안 — 세금 '시점'만 비교하는 가상 계산(10년, 매년 배당 4%, 배당소득세는 원고에서 '확인 못 함'이라 15.4%를 가정값으로 둔다)
div, years, tax_out = 0.04, 10, 0.154
inside = outside = 1000.0
for _ in range(years):
    inside *= 1 + div
    outside *= 1 + div * (1 - tax_out)
print(f"(4) 1,000만 원, 배당 4%만 10년 재투자: 계좌 안 {inside:,.0f}만 원(받기 전), 계좌 밖 {outside:,.0f}만 원 (배당소득세 15.4% 가정)")
print("    → 계좌 안은 받을 때 연금소득세(5·4·3%)나 16.5%가 붙는다. 어느 몫에 붙는지는 세액공제 여부에 따라 달라 이 계산 밖이다.")
print("    → 차이는 세금 시점과 세율 가정에서 나온다. 리츠 자체의 수익·위험은 이 계산에 없다.")

# (5) 같은 '부동산' 이름의 세 물건 — 사실표의 열을 사전으로 옮겨 서로 다른 점만 뽑는다(15.3a)
THREE = {"직접 소유한 집": dict(거래="드묾", 위험="한 채 그대로", 비용="크다", 거주="가능", 계좌="불가"),
         "집값 지수": dict(거래="불가(기준선)", 위험="평균으로 지워짐", 비용="없음(가상)", 거주="불가", 계좌="불가"),
         "상장 리츠·리츠 ETF": dict(거래="매일", 위험="주식시장과 함께", 비용="보수·차입", 거주="불가", 계좌="가능(70% 안)")}
for col in ("거래", "위험", "계좌"):
    print(f"(5) {col:2s}: " + " | ".join(f"{k}={v[col]}" for k, v in THREE.items()))
