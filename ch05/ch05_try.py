"""5장 직접 해 볼 것(합성 자료, numpy 만). core9.phi_hat·desmooth 와 같은 식을 옮겨 적었다(원 엔진 import 없음).
(1) 원고 5.1a 손계산  (2) 참 수익을 φ=0.77 로 부드럽게 만든 가짜 지수를 네 수준의 φ 로 되돌림
(3) φ 상한 0.9 와 수익 하한 −95% 가 왜 필요한지  (4) 블록 부트스트랩이 φ̂ 를 낮추는 쪽으로 치우치는지."""
import numpy as np

PHI_CAP, R_FLOOR = 0.9, -0.95


def phi_hat(r):
    a, b = r[1:] - r[1:].mean(), r[:-1] - r[:-1].mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def desmooth(r, phi):
    phi = min(phi, PHI_CAP)
    return np.maximum((r[1:] - phi * r[:-1]) / (1 - phi), R_FLOOR), phi


def maxdd(r):
    w = np.cumprod(1 + r); return float((w / np.maximum.accumulate(w) - 1).min())


# (1) 손계산
for now in (1.2, 0.5):
    print(f"손계산: 이번 달 {now}%, 지난달 1.0%, φ = 0.77 → {(now - 0.77 * 1.0) / 0.23:.2f}%")

# (2) 가짜 지수: 참 월 수익 평균 0.4%, 표준편차 3% → φ=0.77 로 부드럽게
g = np.random.default_rng(5)
n = 307
true = 0.004 + 0.03 * g.standard_normal(n)
idx = np.empty(n); idx[0] = true[0]
for t in range(1, n):
    idx[t] = 0.77 * idx[t - 1] + 0.23 * true[t]
ph = phi_hat(idx); se = np.sqrt((1 - ph ** 2) / n)
print(f"φ̂ = {ph:.3f}, 표준오차 {se:.3f}, 95% 상한 φ = {ph + 1.96 * se:.3f}")
v0 = None
for lab, p in (("φ=0", 0.0), ("절반", ph / 2), ("φ̂", ph), ("상한95", ph + 1.96 * se)):
    d, used = desmooth(idx, p)
    v = d.std(ddof=1) * np.sqrt(12); v0 = v if v0 is None else v0
    print(f"  {lab:5s}: 연 변동성 {100 * v:5.2f}% (배수 {v / v0:.2f}), 걷은 뒤 자기상관 {phi_hat(d):+.2f}, "
          f"최대 낙폭 {100 * maxdd(d):+.1f}%, 평균 {100 * d.mean():.3f}%")
print(f"참 수익의 연 변동성 {100 * true[1:].std(ddof=1) * np.sqrt(12):.2f}%, 평균 {100 * true[1:].mean():.3f}% (비교용)")

# (3) φ 가 1 에 가까우면: 1/(1−φ) 배율과 하한
for p in (0.5, 0.77, 0.9, 0.95, 0.99):
    used = min(p, PHI_CAP)
    d = np.maximum((idx[1:] - used * idx[:-1]) / (1 - used), R_FLOOR)
    raw = (idx[1:] - p * idx[:-1]) / (1 - p)
    print(f"  φ 요청 {p:.2f} → 사용 {used:.2f}: 배율 1/(1−φ) = {1 / (1 - used):5.1f}, 연 변동성 {100 * d.std(ddof=1) * np.sqrt(12):6.2f}%,"
          f" 상한 없을 때 {100 * raw.std(ddof=1) * np.sqrt(12):7.2f}%, 하한(−95%) 닿은 달 {int((raw <= R_FLOOR).sum())}")

# (4) 정상 블록 부트스트랩(평균 블록 12개월)으로 φ̂ 를 다시 재면
def sb_index(n, B, L, rng):
    new = rng.random((B, n)) < 1 / L; new[:, 0] = True
    st = rng.integers(0, n, (B, n)); out = np.empty((B, n), int)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (st[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out

for L in (6.0, 12.0, 36.0):
    pb = np.array([phi_hat(idx[i]) for i in sb_index(n, 400, L, np.random.default_rng(1))])
    print(f"  블록 평균 {L:4.0f}개월: 가상 역사 φ̂ 중앙 {np.median(pb):.3f} (원 표본 {ph:.3f}), 2.5~97.5% [{np.quantile(pb, .025):.3f}, {np.quantile(pb, .975):.3f}]")
