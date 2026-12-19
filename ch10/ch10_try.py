"""10장 직접 해 볼 것(합성 자료): _fall·_sim 의 규칙을 긴 가짜 경로 하나(3,600개월 = 300년)에 돌려
마찰 사건 수와 위험회피 4의 확실성등가(CE) 손실을 센다. numpy 와 표준 라이브러리만 쓴다. 숫자는 실제 시장이 아니다."""
import math
import numpy as np

W, GAMMA, N = 0.20, 4.0, 3600
CASES = [(0, 0.0)] + [(d, h) for d in (6, 12) for h in (0.0, 0.05, 0.10)]


def make_path(seed, phi):
    """가짜 실질 월수익: 주식, 채권, 집(참값 + 임대), 그리고 관측 지수(참값을 φ 로 평활한 것)."""
    g = np.random.default_rng(seed)
    eq = g.normal(0.005, 0.050, N)
    bd = g.normal(0.002, 0.012, N)
    true_h = 0.6 * g.normal(0.002, 0.020, N) + 0.15 * eq          # 집 참값: 주식과 조금 같이 움직임
    obs = np.zeros(N)
    for t in range(N):                                               # 관측 = 평활된 지수: obs_t = φ obs_{t-1} + (1-φ) r_t
        obs[t] = phi * (obs[t - 1] if t else 0.0) + (1 - phi) * true_h[t]
    rent = np.full(N, 0.002)
    return np.column_stack([eq, bd, true_h + rent]), obs


def sim(R, P, dl, dc, o):
    """q1b_ib._sim 의 한 시작 달·한 안. (연 로그 성장 목록, 마찰 사건 수)"""
    ny = (len(R) - o) // 12
    e, b, h = (1 - W) * 0.6, (1 - W) * 0.4, W
    Wp, pend, out, hits = 1.0, -1, [], 0
    for k in range(ny * 12):
        m = o + k
        if k > 0 and k % 12 == 0:
            Wt = e + b + h; out.append(math.log(Wt / Wp)); e, b, h, Wp = e / Wt, b / Wt, h / Wt, 1.0
        if pend == m:
            Wt = e + b + h; ex = h - W * Wt
            if ex > 0:
                h -= ex; f = e + b + ex * (1 - dc); e, b = 0.6 * f, 0.4 * f
            pend = -1
        if k % 12 == 0:
            Wt = e + b + h
            fall = m >= 12 and sum(math.log1p(P[j]) for j in range(m - 12, m)) < 0
            if (dl, dc) == (0, 0.0) or not (h > W * Wt * (1 + 1e-12) and fall):
                if pend < 0:
                    e, b, h = (1 - W) * 0.6 * Wt, (1 - W) * 0.4 * Wt, W * Wt
            else:
                hits += 1
                f = e + b; e, b = 0.6 * f, 0.4 * f
                if dl == 0:
                    ex = h - W * Wt; h -= ex; f = e + b + ex * (1 - dc); e, b = 0.6 * f, 0.4 * f
                elif pend < 0:
                    pend = m + dl
        e *= 1 + R[m, 0]; b *= 1 + R[m, 1]; h *= 1 + R[m, 2]
    out.append(math.log((e + b + h) / Wp))
    return out, hits


def ce(lg, g=GAMMA):
    lg = np.asarray(lg)
    return math.expm1(math.log(np.mean(np.exp((1 - g) * lg))) / (1 - g))


def run(seed, phi, show=True):
    R, P = make_path(seed, phi)
    res = []
    for dl, dc in CASES:
        lg, hits = [], 0
        for o in range(12):
            a, b = sim(R, P, dl, dc, o); lg += a; hits += b
        res.append((dl, dc, hits, ce(lg)))
    base = res[0][3]
    if show:
        print(f"[seed {seed}, φ = {phi}] 즉시 리밸런싱 CE = {base * 100:.3f}%/년")
        for dl, dc, hits, c in res[1:]:
            print(f"  지연 {dl:2d}개월·할인 {dc:4.0%}: 마찰 사건 {hits:3d}번, CE 손실 {(base - c) * 100:+.4f}%p (잣대 0.25%p)")
    return [(base - c) for *_, c in res[1:]], res[1][2]


run(9, 0.77)
# 경로를 바꿔 보면 손실의 부호와 크기가 얼마나 흔들리는지
print("\n다른 가짜 경로 20개(φ = 0.77): 안별 CE 손실의 범위(%p)와 마찰 사건 수")
L, H = [], []
for s in range(20):
    d, hits = run(100 + s, 0.77, show=False); L.append(d); H.append(hits)
L = np.array(L) * 100
for i, (dl, dc) in enumerate(CASES[1:]):
    print(f"  지연 {dl:2d}·할인 {dc:4.0%}: 최소 {L[:, i].min():+.4f}  중앙 {np.median(L[:, i]):+.4f}  최대 {L[:, i].max():+.4f}")
print(f"  마찰 사건(안 1, 12개 시작 달 합): 최소 {min(H)}  중앙 {int(np.median(H))}  최대 {max(H)}")
# 평활을 없애면(φ = 0) 하락 판단이 빨라진다
print("\nφ = 0 (관측 = 참값)으로 같은 경로:")
run(9, 0.0)
