# ch07_try.py — 7장 직접 해 볼 것 (합성 자료).
# ce8.ce 와 q1b_i.CEFam._stat 의 칸 정의를 numpy 로 다시 짜서, 가짜 월 자료 307개월로
# 위험회피 γ 1·2·4·6.5 × 부동산 비중 5~20% 의 d = CE(w) − CE(0) 와 후회 최댓값을 계산한다.
# 자료는 모두 난수로 만든 합성 자료다. 실제 시장 숫자가 아니다.
import numpy as np

N = 307                      # 실제 kr_1bi 표본 길이(2001-01..2026-07)와 같은 개월 수
W = (0.05, 0.10, 0.15, 0.20)
GAM = (1.0, 2.0, 4.0, 6.5)
YARD = 0.0025                # 잣대: 확실성등가 연 0.25%p


def ce(lg, g):
    """ce8.ce 와 같은 식: lg(12개월 로그 성장들) → 확실성등가."""
    if abs(g - 1.0) < 1e-12:
        return np.expm1(lg.mean(-1))
    a = (1.0 - g) * lg
    m = a.max(-1, keepdims=True)
    lse = np.log(np.exp(a - m).mean(-1)) + m[..., 0]
    return np.expm1(lse / (1.0 - g))


def desmooth(r):
    """core9.desmooth 의 1차 비평활화(φ 를 표본에서 추정, 상한 0.9)."""
    x = r - r.mean()
    phi = min((x[1:] * x[:-1]).sum() / np.sqrt((x[1:] ** 2).sum() * (x[:-1] ** 2).sum()), 0.9)
    return np.maximum((r[1:] - phi * r[:-1]) / (1 - phi), -0.95), phi


def fake_panel(seed=7):
    g = np.random.default_rng(seed)
    eq = 0.006 + 0.060 * g.standard_t(5, N) / np.sqrt(5 / 3)       # 주식: 월 평균 0.6%, 두꺼운 꼬리
    bd = 0.003 + 0.012 * g.standard_normal(N) + 0.05 * (eq - eq.mean()) * 0.1
    cpi = 0.002 + 0.003 * g.standard_normal(N)
    shock = 0.012 * g.standard_normal(N) + 0.03 * (eq - eq.mean())    # 집: 주식과 약하게만 함께
    hp = np.empty(N); hp[0] = 0.003
    for t in range(1, N):                                             # 부드럽게(φ≈0.6) 만든 관측 지수
        hp[t] = 0.6 * hp[t - 1] + 0.4 * (0.003 + shock[t])
    add = np.full(N, (0.035 - 0.025 - 0.002) / 12)                    # 임대 가산분 (RY − 유지 − 세금)/12
    return eq, bd, cpi, hp, add


def stat(eq, bd, cpi, hp, add, regret=False):
    Hd, phi = desmooth(hp)
    H = Hd + add[1:]
    R = np.stack([eq[1:], bd[1:], H], -1)
    lr = np.log1p(R) - np.log1p(cpi[1:])[:, None]
    cs = np.vstack([np.zeros((1, 3)), np.cumsum(lr, 0)])
    G = np.exp(cs[12:] - cs[:-12])                                   # 12개월 겹친 창 성장
    lgs = [np.log(np.maximum((1 - w) * (0.6 * G[:, 0] + 0.4 * G[:, 1]) + w * G[:, 2], 1e-12)) for w in (0.0,) + W]
    out = {}
    for g in GAM:
        c = np.array([ce(lg, g) for lg in lgs])
        out[g] = (c.max() - c) if regret else (c[1:] - c[0])
    return out, phi, len(G)


if __name__ == "__main__":
    P = fake_panel()
    d, phi, k = stat(*P)
    r, _, _ = stat(*P, regret=True)
    print(f"합성 자료 {N}개월, 걷어 낸 φ = {phi:.3f}, 12개월 창 {k}개")
    print("γ     w=5%   w=10%  w=15%  w=20%   (d = CE(w) − CE(0), 연 %p)")
    for g in GAM:
        best = [0, 5, 10, 15, 20][int(np.argmin(r[g]))]
        print(f"{g:<4}" + "".join(f"{x * 100:+7.2f}" for x in d[g]) + f"   후회 최대 {r[g].max() * 100:.2f}%p, 최선 비중 {best}%")
    big = [(g, int(W[i] * 100)) for g in GAM for i in range(4) if abs(d[g][i]) > YARD]
    print(f"점추정 |d| 가 잣대 0.25%p 를 넘은 칸: {len(big)}개 {big}")
    print("주의: 점추정이 잣대를 넘어도 동시 구간 전체가 잣대 밖이어야 라벨이 붙는다(core8.judge).")
    # --- 판정까지: 정상 부트스트랩(평균 덩어리 12개월, B=300; 본 판정은 B=4,999) + 가족 max-T
    B, L = 300, 12.0
    g = np.random.default_rng(11)
    dv = np.concatenate([d[x] for x in GAM])
    Db = []
    for b in range(B):
        new = g.random(N) < 1 / L; new[0] = True
        st = g.integers(0, N, N); pos = np.flatnonzero(new); bid = np.cumsum(new) - 1
        idx = (st[pos][bid] + np.arange(N) - pos[bid]) % N               # core8.sb_index 와 같은 순환 덩어리
        db, _, _ = stat(*(x[idx] for x in P))
        Db.append(np.concatenate([db[x] for x in GAM]))
    Db = np.array(Db); s = Db.std(0, ddof=1); cen = np.median(Db, 0)
    c = np.quantile(np.max(np.abs(Db - cen) / s, 1), 0.95, method="higher")
    lab = np.where(np.abs(dv) - c * s >= YARD, np.sign(dv), 0).astype(int)
    print(f"부트스트랩 B={B}: 가족 임계값 c = {c:.2f} (16칸 동시)")
    for i, (gg, w) in enumerate([(x, y) for x in GAM for y in W]):
        if w in (0.05, 0.20):
            print(f"  γ {gg:<3} w {int(w*100):>2}%: {dv[i]*100:+.2f} [{(dv[i]-c*s[i])*100:+.2f}, {(dv[i]+c*s[i])*100:+.2f}]  라벨 {lab[i]:+d}")
    print(f"라벨(개선 +1)이 붙은 칸: {int((lab == 1).sum())}/16, 악화 {int((lab == -1).sum())}/16")
