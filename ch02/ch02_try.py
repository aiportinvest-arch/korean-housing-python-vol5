"""2장 직접 해 볼 것 — make_c01 의 통계량(기하 실질 연 수익 차)과 10년 창 분포를 합성 자료로 다시 계산한다.

집은 '연 실질 약 2%, 작은 흔들림, 달마다 이어지는 추세', 주식은 '연 실질 약 9%, 큰 흔들림'으로 만든 가짜 자료다.
실제 자료가 아니므로 숫자는 원래 책과 다르고, 모양(구간의 폭, 창 수, 손실 창 비율의 차이)만 비교한다.
"""
import numpy as np

N, PER, L, B = 307, 12, 12.0, 1999
g = np.random.default_rng(20261219)

cpi = 0.0021 + 0.002 * g.standard_normal(N)                     # 월 물가 약 2.5%/년
e = np.empty(N); e[0] = 0.0
for t in range(1, N):                                           # 집값: 지난달을 0.8 만큼 끌고 가는 부드러운 계열
    e[t] = 0.8 * e[t - 1] + 0.2 * 0.012 * g.standard_normal()
house = (1 + cpi) * np.exp(0.02 / 12 + e - e.mean()) - 1
stock = (1 + cpi) * np.exp(0.09 / 12 - 0.5 * 0.065 ** 2 + 0.065 * g.standard_normal(N)) - 1
X = np.column_stack([stock, cpi, house])                        # make_c01 열 순서: [비교 자산…, CPI, 집…]


def stat(Z):
    """q1a.make_c01.stat 과 같은 식: 실질 로그 평균 x 12 -> expm1, 칸 = 집 - 비교."""
    lr = np.log1p(Z) - np.log1p(Z[..., 1:2])
    gg = np.expm1(PER * lr.mean(-2))
    return gg[..., 2] - gg[..., 0], gg


d, gg = stat(X)
ar = 12 * (np.c_[stock, house] - cpi[:, None]).mean(0)
print(f"기하 실질 연: 주식 {gg[0] * 100:+.2f}%, 집 {gg[2] * 100:+.2f}% -> 차이 d = {d * 100:+.2f}%p")
print(f"산술 실질 연: 주식 {ar[0] * 100:+.2f}%, 집 {ar[1] * 100:+.2f}%  (흔들림이 큰 주식이 더 부푼다)")

# 정상 부트스트랩으로 s (core8.sb_index 와 같은 규칙)
new = g.random((B, N)) < 1 / L; new[:, 0] = True
st = g.integers(0, N, (B, N)); idx = np.empty((B, N), int)
for b in range(B):
    pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
    idx[b] = (st[b][pos][bid] + np.arange(N) - pos[bid]) % N
D, _ = stat(X[idx])
s = D.std(ddof=1)
print(f"부트스트랩 s = {s * 100:.2f}%p, 칸 하나 구간(1.96) [{(d - 1.96 * s) * 100:+.2f}, {(d + 1.96 * s) * 100:+.2f}]")
print(f"아홉 칸 가족이었다면(엔진 c = 2.635) [{(d - 2.635 * s) * 100:+.2f}, {(d + 2.635 * s) * 100:+.2f}]")

# 10년(120개월) 창: run9.describe 의 rolling(120).mean() x 12 -> expm1 와 같은 계산
lr = np.log1p(np.c_[house, stock]) - np.log1p(cpi)[:, None]
cs = np.vstack([np.zeros(2), np.cumsum(lr, 0)])
roll = np.expm1((cs[120:] - cs[:-120]) / 120 * 12)
print(f"10년 창 수 = {len(roll)} (= 307 - 120 + 1)")
for k, nm in enumerate(("집", "주식")):
    r = roll[:, k]
    print(f"  {nm}: 손실 창 {np.mean(r < 0):.0%}, 10분위 {np.quantile(r, .1) * 100:+.1f}%, 가운데 {np.median(r) * 100:+.1f}%, 90분위 {np.quantile(r, .9) * 100:+.1f}%")
over = 1 - 1 / 120
print(f"이웃한 두 창이 겹치는 달의 비율 = {over:.3f} -> 188개 창은 독립 관측이 아니다")
print(f"독립인 10년 구간은 최대 {N // 120}개뿐")
