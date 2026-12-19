"""11장 직접 해 볼 것(합성 자료): mode 1(전세 끼고 사기)의 '2년마다 보증금 다시 정하기' 규칙을
가짜 집값·전세가율 경로에 돌려 보증금 감소 창과 준비금 부족 창을 센다. numpy 와 표준 라이브러리만 쓴다. 숫자는 실제 시장이 아니다."""
import numpy as np

EOK = 1e8
P0, ACQ = 6 * EOK, 0.02


def first_cash(V, jr, acq=ACQ):
    return V * (1 + acq) - jr * V


# 1) 손으로 따라가는 예(원래 책 11.1a 의 숫자)
out0 = first_cash(P0, 0.60)
print(f"6억 원, 전세가율 60%, 취득 쪽 거래비용 2% → 처음 내 돈 {out0 / EOK:.2f}억 원 (대출 없이 사면 {P0 * 1.02 / EOK:.2f}억 원, {P0 * 1.02 / out0:.1f}배)")
for lab, dv, jr in (("집값 +5%, 전세가율 60% 그대로", 0.05, 0.60), ("집값 −10%, 전세가율 55%", -0.10, 0.55)):
    Bn = P0 * (1 + dv) * jr; diff = Bn - P0 * 0.60
    print(f"  2년 뒤 {lab}: 새 보증금 {Bn / EOK:.2f}억, 차 {diff / EOK:+.3f}억 = 처음 낸 돈의 {diff / out0 * 100:+.0f}%")

# 2) 가짜 경로: 306개월(실제 패널과 같은 길이), 집값 월수익과 전세가율(평균 회귀)
def make(seed, n=306, jr_sd=0.006):
    g = np.random.default_rng(seed)
    p = g.normal(0.003, 0.015, n)
    for t in range(1, n):                       # 집값 월수익에 자기상관(관측 지수처럼 굼뜸)
        p[t] = 0.8 * p[t - 1] + 0.2 * p[t]
    jr = np.empty(n); jr[0] = 0.65
    for t in range(1, n):                       # 전세가율: 0.65 로 천천히 돌아가는 흔들림, 집값이 뛰면 떨어짐
        jr[t] = jr[t - 1] + 0.02 * (0.65 - jr[t - 1]) - 1.0 * (p[t] - 0.003) + g.normal(0, jr_sd)
    return p, np.clip(jr, 0.35, 0.85)


def count(p, jr, H=120):
    n = len(p); down = 0; mx_all = []
    for s in range(n - H):
        V = P0; B = jr[s] * V; o = first_cash(V, jr[s]); mx = 0.0; hit = False
        for k in range(H):
            t = s + k; V *= 1 + p[t]
            if k % 24 == 23 and k < H - 1:
                Bn = jr[t] * V
                if Bn < B:
                    hit = True; mx = max(mx, (B - Bn) / o)
                B = Bn
        down += hit; mx_all.append(mx)
    mx_all = np.array(mx_all)
    return n - H, down, [(mx_all > r).sum() for r in (0.10, 0.25, 0.50)], mx_all.max()


for sd in (0.003, 0.006):
    w, d, sh, mx = count(*make(7, jr_sd=sd))
    print(f"\n가짜 경로(전세가율 월 흔들림 {sd}): 10년 창 {w}개 중 보증금이 한 번이라도 내려간 창 {d}개 ({d / w:.0%})")
    print(f"  한 번에 낸 차액 > 처음 자기자본 10% / 25% / 50%: {sh[0]} / {sh[1]} / {sh[2]} 창, 최댓값 {mx:.0%}")
print("\n(실제 자료 수도권: 185개 중 115개, 53 / 30 / 13, 최댓값 64% — ch11_real.py)")

# 3) 경로 50개로: 같은 규칙이라도 경로에 따라 사건 수가 크게 흔들린다
D, S = [], []
for seed in range(50):
    w, d, sh, mx = count(*make(1000 + seed))
    D.append(d / w); S.append(sh[1] / w)
print(f"\n경로 50개: 보증금 감소 창 비율 중앙 {np.median(D):.0%} (최소 {min(D):.0%}, 최대 {max(D):.0%}),"
      f" 25% 초과 창 비율 중앙 {np.median(S):.0%} (최대 {max(S):.0%})")
