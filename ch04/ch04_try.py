"""4장 직접 해 볼 것(합성 자료, numpy 만). 원 엔진을 부르지 않는다.
(1) 원고 4.3절 MIRR 손계산  (2) _win 을 세금 없이 줄인 원장으로 가짜 가격 경로의 LTV 별 위험당 수익
(3) 반복 수 산수(B_MAIN // 5)  (4) 같은 자료·같은 시드에서 B 만 바꿀 때 max-T 임계값이 흔들리는 폭."""
import numpy as np

# (1) 2억 원 내고, 해마다 500만 원 더 내고(10년), 끝에 3억 원. 예금 연 3%.
dep = 0.03
pv_extra = sum(5e6 / (1 + dep) ** t for t in range(1, 11))
pv_neg = 2e8 + pv_extra
mirr = (3e8 / pv_neg) ** (1 / 10) - 1
print(f"(1) 당긴 추가 납입 {pv_extra:,.0f}원, 처음 낸 돈 합 {pv_neg / 1e8:.3f}억, MIRR {100 * mirr:.2f}%"
      f" / 집값만 보면 {100 * ((3 / 2) ** 0.1 - 1):.2f}%")

# (2) 가짜 월 자료: 참 수익 → φ=0.77 로 부드럽게 만든 지수, 임대수익률·예금·물가·대출금리
g = np.random.default_rng(4)
n = 306
true = 0.004 + 0.012 * g.standard_normal(n)
idx = np.empty(n); idx[0] = true[0]
for t in range(1, n):
    idx[t] = 0.77 * idx[t - 1] + 0.23 * true[t]
cash = np.full(n, 0.03 / 12); cpi = np.full(n, 0.02 / 12)
rate = 4.0 + 1.5 * np.sin(np.arange(n) / 40)             # 대출 금리(연 %), 2.5~5.5
ry = np.full(n, 0.035)                                       # 총임대수익률(연)


def desmooth(r):
    a, b = r[1:] - r[1:].mean(), r[:-1] - r[:-1].mean()
    phi = (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())
    return (r[1:] - phi * r[:-1]) / (1 - phi)


p = desmooth(idx); ry, cash, cpi, rate = ry[1:], cash[1:], cpi[1:], rate[1:]
lcpi = np.concatenate([[0.0], np.cumsum(np.log1p(cpi))])


def window_mirr(s, H, ltv, acq=0.02, sale=0.01, maint=0.025, vac=0.08, mgmt=0.30, htax=0.002):
    V = 1.0; D = ltv; C = 1.0
    pv_neg = 1 + acq - D; fv_pos = 0.0
    for k in range(H):
        t = s + k
        V *= 1 + p[t]; C *= 1 + cash[t]
        f = V * ry[t] / 12 * (1 - vac) * (1 - mgmt) - V * (maint + htax) / 12
        if D > 0:
            i = rate[t] / 1200; rem = 360 - k
            pmt = D * i / (1 - (1 + i) ** (-rem)); D -= pmt - D * i; f -= pmt
        if f >= 0: fv_pos += f / C
        else: pv_neg += -f / C
    term = V * (1 - sale) - D
    if term >= 0: fv_pos += term / C
    else: pv_neg += -term / C
    m = (fv_pos * C / pv_neg) ** (12 / H) - 1
    return (1 + m) / np.exp((lcpi[s + H] - lcpi[s]) * 12 / H) - 1, term < 0


H = 120; starts = range(0, len(p) - H)
print(f"(2) 비평활화 뒤 {len(p)}개월, 10년 창 수 {len(starts)}")
base = None
for ltv in (0.0, 0.4, 0.6, 0.7):
    res = [window_mirr(s, H, ltv) for s in starts]
    x = np.array([r[0] for r in res]); under = sum(r[1] for r in res)
    rr = x.mean() / x.std(ddof=1); base = rr if base is None else base
    print(f"   LTV {int(ltv * 100):2d}%: 실질 MIRR 평균 {100 * x.mean():+.2f}%, 표준편차 {100 * x.std(ddof=1):.2f}%,"
          f" 위험당 수익 {rr:+.2f}, 차이 {rr - base:+.2f}, 깡통 창 {under}")

# (3) 반복 수 산수
for bm in (1999, 4999):
    print(f"(3) B_MAIN = {bm} → 1b-ii 본 판정 반복 수 {bm // 5}")

# (4) 가족 max-T 임계값: 같은 원 표본·같은 시드에서 B 만 바꾸면 c 가 얼마나 움직이나(합성 6칸, 상관 0.8)
cov = 0.8 * np.ones((6, 6)) + 0.2 * np.eye(6)
X = g.multivariate_normal(np.zeros(6), cov, size=185)
for B in (399, 999, 4999):
    cs = []
    for seed in range(20):
        r = np.random.default_rng(seed)
        D = np.stack([X[r.integers(0, len(X), len(X))].mean(0) for _ in range(B)])
        s = D.std(0, ddof=1); Mx = (np.abs(D - np.median(D, 0)) / s).max(1)
        cs.append(np.quantile(Mx, 0.95, method="higher"))
    print(f"(4) B = {B:4d}: 시드 20개의 c 범위 {min(cs):.3f} ~ {max(cs):.3f} (표준편차 {np.std(cs):.3f})")
