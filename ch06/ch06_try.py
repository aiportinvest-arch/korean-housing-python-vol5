"""6장 직접 해 볼 것(합성 자료, numpy 만). 원 엔진을 부르지 않는다.
(1) 사고파는 비용(취득세 1% + 살 때 2% + 팔 때 1%)이 보유 연수에 나뉘는 산수
(2) breakeven2 규칙을 줄인 원장으로 가짜 경로의 p(h)와 h*(1주택, 무대출, 단기세율만)
(3) h* 의 부트스트랩 구간: 정수·잘린 값(21 = 20년 안 미교차)이라 분위수로 구간을 만들고 본페로니(6칸)로 나눔."""
import numpy as np

# (1)
for h in (1, 2, 3, 5, 10, 20):
    print(f"(1) 보유 {h:2d}년: 거래비용만의 연 손실 {100 * ((0.99 / 1.03) ** (1 / h) - 1):+.2f}%")

# (2) 가짜 월 자료(305개월): 실질 집값 연 약 2%, 총임대수익률 3.5%, 예금 연 3%, 물가 연 2%
g = np.random.default_rng(6)
n = 305
p = 0.0033 + 0.025 * g.standard_normal(n)
ry = np.full(n, 0.035); cash = np.full(n, 0.03 / 12); infl = 0.02 / 12
HMAX = 20


def window(s, H, p):
    V = 1.0; C = 1.0; pv_neg = 1.0 + 0.01 + 0.02; fv = 0.0
    for k in range(H):
        t = s + k; V *= 1 + p[t]; C *= 1 + cash[t]
        f = V * ry[t] / 12 * 0.92 * 0.70 - V * 0.025 / 12 - V * 0.001 / 12      # 공실 8%, 관리 30%, 수선 2.5%, 보유세 0.1%
        if f >= 0: fv += f / C
        else: pv_neg += -f / C
    term = V * 0.99
    gain = term - 1.03
    if gain > 0 and H < 24:
        term -= gain * (0.7 if H < 12 else 0.6) * 1.1                        # 비과세 요건(보유 2년) 전: 단기세율 × 지방세
    fv += term / C
    m = (fv * C / pv_neg) ** (12 / H) - 1
    return (1 + m) / (1 + infl) ** 12 - 1


def breakeven(p):
    n = len(p); ps = []
    for h in range(1, HMAX + 1):
        H = 12 * h
        if n - H < 12:
            ps.append(np.nan); continue
        st = range(0, n - H)
        x = np.array([window(s, H, p) for s in st])
        dep = (1 + 0.03 / 12) ** 12 / (1 + infl) ** 12 - 1                  # 같은 창 예금 실질(여기서는 일정)
        ps.append(float(np.mean(x > dep)))
    ps = np.array(ps); hit = np.where(ps >= 0.5)[0]
    return (int(hit[0]) + 1 if hit.size else HMAX + 1), ps


hs, ps = breakeven(p)
print("(2) p(h): " + " ".join(f"{h}:{ps[h - 1]:.2f}" for h in (1, 2, 3, 5, 8, 10, 15, 20)))
print(f"    h* = {hs}년 / 잣대 5년과 비교: {'짧거나 같다' if hs <= 5 else '길다'}")

# (3) 블록 부트스트랩 60개(줄임)로 h* 분포와 본페로니 구간
def sb_index(n, B, L, rng):
    new = rng.random((B, n)) < 1 / L; new[:, 0] = True
    st = rng.integers(0, n, (B, n)); out = np.empty((B, n), int)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (st[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out

hb = np.array([breakeven(p[i])[0] for i in sb_index(n, 60, 12.0, np.random.default_rng(7))])
for nb in (1, 6):
    lo, hi = np.quantile(hb, [0.025 / nb, 1 - 0.025 / nb], method="higher")
    lab = "짧다" if hi < 5 else ("길다" if lo > 5 else "불확실")
    print(f"(3) 칸 {nb}개 본페로니: 구간 [{lo}, {hi}] → {lab}  (21 = 20년 안 미교차)")
print("    h* 분포: " + ", ".join(f"{v}:{c}" for v, c in zip(*np.unique(hb, return_counts=True))))
print(f"    평균 {hb.mean():.2f}, 표준편차 {hb.std(ddof=1):.2f} — 21 을 숫자로 섞은 값이라 판정에 쓰지 않는다")
