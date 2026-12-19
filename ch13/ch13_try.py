"""13장 직접 해 볼 것 — K3 통계(걷어 낸 변동성의 상대 감소)를 합성 자료로 따라 하기.
가: 원고의 변동성·상관으로 공식 계산 / 나: 같은 상관을 넣은 합성 월 표본(평활된 지수)에 1차 걷어 내기 후 통계
다: 걷어 내기 전후 변동성 / 라: 생성기 손잡이 k(지방·단독 열의 흔들림 배율)를 바꿔 '감소가 잣대(10%)인 세계' 찾기.
합성 자료다. 실제 자료는 ch13_real.py."""
import numpy as np

PHI_CAP, R_FLOOR = 0.9, -0.95


def desmooth(r):
    """core9.desmooth 와 같은 식: 마지막 축에서 φ 추정, 상한 0.9, 하한 −95%."""
    x = r - r.mean(-1, keepdims=True)
    num = (x[..., 1:] * x[..., :-1]).sum(-1)
    den = np.sqrt((x[..., 1:] ** 2).sum(-1) * (x[..., :-1] ** 2).sum(-1))
    phi = np.minimum(num / den, PHI_CAP)
    out = (r[..., 1:] - phi[..., None] * r[..., :-1]) / (1 - phi[..., None])
    return np.maximum(out, R_FLOOR), phi


def k3_stat(Z):
    """q1a.make_k3 의 stat 와 같은 식. Z (n, 3) = [수도권 아파트, 지방 아파트, 단독] 월 수익."""
    Dz, _ = desmooth(np.moveaxis(Z, -1, -2))
    ew = Dz.mean(-2)
    return 1 - ew.std(-1, ddof=1) / Dz[..., 0, :].std(-1, ddof=1)


def apply_k(Z, k):
    """q1a.make_k3 의 apply: 1·2열(지방·단독)만 평균 둘레 흔들림을 k 배."""
    Z = Z.copy()
    for j in (1, 2):
        m = Z[:, j].mean(); Z[:, j] = m + k * (Z[:, j] - m)
    return Z


# ---- 가: 공식
vol = np.array([0.102, 0.072, 0.024])                       # 원고 표 13-3 의 걷어 낸 연 변동성
C = np.array([[1, .71, .50], [.71, 1, .42], [.50, .42, 1]])  # 원고 표 13-2 전체 기간 상관
w = np.full(3, 1 / 3)
S = np.outer(vol, vol) * C
ew = np.sqrt(w @ S @ w); ew1 = w @ vol                      # 실제 상관 / 상관을 모두 1로
print("[가] 공식")
print(f"  같은 비중 변동성 {ew:.2%}, 감소 1 − {ew:.4f}/{vol[0]:.3f} = {1 - ew / vol[0]:.1%}")
print(f"  상관 1(변동성 평균) {ew1:.2%}, 감소 {1 - ew1 / vol[0]:.1%}")
print(f"  → 순수 분산 몫 {(ew1 - ew) / vol[0]:.1%}p, 덜 흔들리는 계열 몫 {1 - ew1 / vol[0]:.1%}p")

# ---- 나: 합성 월 표본 (평활된 지수 = 참 수익의 AR(1) 이동평균)
g = np.random.default_rng(20261012)
n, phi_true = 307, np.array([0.77, 0.80, 0.77])
L = np.linalg.cholesky(C)
true = (g.standard_normal((n, 3)) @ L.T) * (vol / np.sqrt(12)) + 0.003   # 참(걷어 낸) 월 수익
obs = np.empty_like(true); obs[0] = true[0]
for t in range(1, n):                                       # 관측 지수 = φ·전월 + (1−φ)·참 수익
    obs[t] = phi_true * obs[t - 1] + (1 - phi_true) * true[t]
d = k3_stat(obs)
print("\n[나] 합성 표본 (307개월 → 걷어 낸 뒤 306개월)")
print(f"  감소 d = {d:.1%} (잣대 10%)")

# ---- 다: 걷어 내기 전후
Dz, ph = desmooth(obs.T)
for i, nm in enumerate(("수도권 아파트", "지방 아파트", "단독주택")):
    print(f"  {nm}: 추정 φ {ph[i]:.2f}, 연 변동성 걷기 전 {obs[:, i].std(ddof=1) * np.sqrt(12):.2%}"
          f" → 걷은 뒤 {Dz[i].std(ddof=1) * np.sqrt(12):.2%} (참 {vol[i]:.1%})")
print("  걷은 뒤 상관:", np.round(np.corrcoef(Dz)[np.triu_indices(3, 1)], 2), "(넣은 값 0.71 0.50 0.42)")

# ---- 라: 손잡이 k 와 경계 세계
print("\n[라] 손잡이 k (지방·단독 흔들림 배율) → 감소")
for k in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(f"  k={k:.1f}: d = {k3_stat(apply_k(obs, k)):+.1%}")
lo, hi = 1.0, 6.0                                            # 이분법: d(k) = 0.10 인 k
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if k3_stat(apply_k(obs, mid)) > 0.10 else (lo, mid)
print(f"  d = +10% 가 되는 k ≈ {lo:.3f} (이 표본 안 계산; 엔진은 120만 개월 긴 경로로 찾는다)")
