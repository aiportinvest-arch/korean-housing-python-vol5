"""1장 직접 해 볼 것 — 정상 부트스트랩 + 가족 max-T 판정을 처음부터 다시 쓴다(합성 자료).

엔진(core8.sb_index, core8.judge, core9.judge9)을 불러오지 않고 같은 식을 numpy 로 다시 적었다.
가짜 월 자료 307개월에 세 칸(연 차이 약 +3%p, 0, -0.2%p)을 만들고 잣대 0.5%p 로 판정한 뒤,
세 칸 모두 모집단 차이가 0인 가짜 세계에서 거짓 라벨을 센다. 몇 초 안에 끝난다.
"""
import numpy as np

N, L, B, YARD = 307, 12.0, 999, 0.005
g = np.random.default_rng(20261219)


def sb_index(n, B, L, rng):
    """정상 부트스트랩 지수 (B, n): 매달 확률 1/L 로 새 덩어리, 아니면 앞 달의 다음 달(끝은 처음으로 순환)."""
    new = rng.random((B, n)) < 1.0 / L
    new[:, 0] = True
    starts = rng.integers(0, n, size=(B, n))
    out = np.empty((B, n), dtype=np.int64)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (starts[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out


def judge(d, D, yard):
    """가족 max-T: c = 행별 max|D - 중앙값|/s 의 95% 분위(higher), 라벨 = |d| - c*s >= 잣대."""
    s = D.std(0, ddof=1)
    Mx = (np.abs(D - np.median(D, 0)) / s).max(1)
    c = float(np.quantile(Mx, 0.95, method="higher"))
    lab = np.where(np.abs(d) - c * s >= yard, np.sign(d), 0).astype(int)
    code = ["improve" if l == 1 else "worsen" if l == -1 else
            ("uncertain_zero_in" if lo <= 0 <= hi else "uncertain_below_yard")
            for l, lo, hi in zip(lab, d - c * s, d + c * s)]
    return c, s, lab, code


def stat(Z):
    """칸 = 열 1..3 의 기하 연 수익 - 열 0 의 기하 연 수익 (마지막에서 두 번째 축 = 달)."""
    g_ = np.expm1(12 * np.log1p(Z).mean(-2))
    return g_[..., 1:] - g_[..., :1]


def make_world(rng, shifts):
    """공통 요인이 있는 월 수익 4열. shifts = 비교 자산(열 0) 대비 연 차이."""
    f = rng.standard_normal(N) * 0.02
    Z = np.empty((N, 4))
    Z[:, 0] = 0.004 + f + rng.standard_normal(N) * 0.01
    for k, sh in enumerate(shifts, 1):
        Z[:, k] = 0.004 + sh / 12 + f + rng.standard_normal(N) * 0.01
    return Z


X = make_world(g, (0.03, 0.0, -0.002))
d = stat(X)
D = stat(X[sb_index(N, B, L, g)])
c, s, lab, code = judge(d, D, YARD)
print("합성 자료 307개월, 세 칸, 잣대 연 0.5%p, 가상 역사", B, "개")
print("칸별 점추정(연):", np.round(d, 4).tolist())
print(f"가족 임계값 c = {c:.3f}  (칸 하나만 볼 때의 정규 근사 1.96)")
for i in range(3):
    print(f"  칸{i}: 구간 [{d[i] - c * s[i]:+.4f}, {d[i] + c * s[i]:+.4f}]  라벨 {lab[i]:+d}  코드 {code[i]}")

# 실제 블록 길이: 새 덩어리 시작 간격의 평균이 L 에 가까운지
idx = sb_index(N, 200, L, g)
jumps = (np.diff(idx, axis=1) != 1) & ~((idx[:, :-1] == N - 1) & (idx[:, 1:] == 0))
print(f"평균 덩어리 길이(200개 역사): {N * 200 / (jumps.sum() + 200):.1f}개월 (설정 L = {L:.0f})")

# 귀무 세계: 세 칸 모두 모집단 차이 0. 세계마다 새 역사 하나를 뽑고 같은 판정을 한다.
R, Bn = 200, 299
ev = 0
for r in range(R):
    gr = np.random.default_rng([20261219, 1000, r])
    Xr = make_world(gr, (0.0, 0.0, 0.0))
    dr = stat(Xr); Dr = stat(Xr[sb_index(N, Bn, L, gr)])
    ev += int(np.any(judge(dr, Dr, YARD)[2] != 0))
print(f"귀무 세계 {R}개(B={Bn}) 중 가족 거짓 라벨이 하나라도 붙은 세계: {ev}개 ({ev / R:.1%})")
print(f"엔진 기준: 세계 500개 중 33개(6.6%) 초과면 이상 징후 -> 이 비율로 환산하면 {33 / 500 * R:.1f}개")

# 33/500 은 어디서 왔나: 참 거짓 라벨 비율이 정확히 5% 라면 500개 중 34개 이상이 나올 확률
from math import comb
for R_, cut in ((500, 33), (200, 15)):
    tail = sum(comb(R_, k) * 0.05 ** k * 0.95 ** (R_ - k) for k in range(cut + 1, R_ + 1))
    print(f"이항(R={R_}, p=0.05): {cut}개 초과일 확률 {tail:.3f}  (평균 {R_ * 0.05:.0f}개)")
