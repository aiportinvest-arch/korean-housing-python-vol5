"""10장 실제 자료: _sim 을 순수 파이썬으로 다시 써서 (1) numba 커널과 같은 값을 내는지 확인하고
(2) 마찰이 걸린 10번이 언제였는지 날짜와 그때의 상태(비중·직전 12개월 지수 변화)를 찍는다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch10_events.py"""
import math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ib as QB


def sim_py(R, P, w, dl, dc, o, log=None, dates=None):
    """_sim 의 한 시작 달 o, 한 안(dl, dc)을 그대로 옮긴 것. 연 실질 로그 성장 목록을 돌려준다."""
    n = R.shape[0]; ny = (n - o) // 12
    e, bd, h = (1 - w) * 0.6, (1 - w) * 0.4, w
    Wp, pend, out = 1.0, -1, []
    for k in range(ny * 12):
        m = o + k
        if k > 0 and k % 12 == 0:
            Wt = e + bd + h; out.append(math.log(Wt / Wp))
            e, bd, h, Wp = e / Wt, bd / Wt, h / Wt, 1.0
        if pend == m:                                   # 예약한 달: 그때의 초과분을 할인해 판다
            Wt = e + bd + h; ex = h - w * Wt
            if ex > 0:
                h -= ex; f = e + bd + ex * (1 - dc); e, bd = 0.6 * f, 0.4 * f
            pend = -1
        if k % 12 == 0:
            Wt = e + bd + h
            s12 = sum(math.log1p(P[j]) for j in range(m - 12, m)) if m >= 12 else 0.0
            fall = m >= 12 and s12 < 0
            over = h > w * Wt * (1 + 1e-12)
            if dl == 0 and dc == 0.0 or not (over and fall):
                if pend < 0:
                    e, bd, h = (1 - w) * 0.6 * Wt, (1 - w) * 0.4 * Wt, w * Wt
            else:
                if log is not None:
                    log.append((dates[m], o, h / Wt, s12))
                f = e + bd; e, bd = 0.6 * f, 0.4 * f
                if dl == 0:
                    ex = h - w * Wt; h -= ex; f = e + bd + ex * (1 - dc); e, bd = 0.6 * f, 0.4 * f
                elif pend < 0:
                    pend = m + dl
        e *= 1 + R[m, 0]; bd *= 1 + R[m, 1]; h *= 1 + R[m, 2]
    if ny > 0:
        out.append(math.log((e + bd + h) / Wp))
    return out


df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bi.csv", index_col=0, parse_dates=True)
f = QB.make_c10(df, "kr")
Z = f.X
Hd, phi = K.desmooth(Z[:, 3])
R = np.stack([Z[1:, 0], Z[1:, 1], Hd + Z[1:, 4]], -1)
R = (1 + R) / (1 + Z[1:, 2])[:, None] - 1               # 실질 월수익(주식·채권·집)
P = Z[1:, 3]                                              # 관측 지수(비평활화 전) — 하락 판단용
dates = df.index[1:]
print(f"φ = {float(phi):.3f}, 월 수 n = {len(R)}, 첫 달 {dates[0]:%Y-%m}")

# (1) numba 커널과 대조: 7안 × 12 시작 달의 연 로그 성장 전부
delays = np.array([0] + [d for d in QB.DELAY for _ in QB.DISC], np.int64)
discs = np.array([0.0] + [h for _ in QB.DELAY for h in QB.DISC])
n = len(R); ny = sum((n - o) // 12 for o in range(12))
out = np.zeros((1, len(delays), ny))
hits = QB._sim(np.ascontiguousarray(R[None]), np.ascontiguousarray(P[None]), f.w, delays, discs, 0.0, out)
mx = 0.0
for c in range(len(delays)):
    py = []
    for o in range(12):
        py += sim_py(R, P, f.w, int(delays[c]), float(discs[c]), o)
    mx = max(mx, float(np.max(np.abs(np.array(py) - out[0, c]))))
print(f"연 로그 성장 {ny}개 × 7안: 파이썬 재구현과 numba 의 최대 차 {mx:.1e}, 커널이 센 마찰 사건 {hits}")

# (2) 마찰 사건 목록(안 1 = 지연 6·할인 0)
log = []
for o in range(12):
    sim_py(R, P, f.w, 6, 0.0, o, log, dates)
print(f"\n마찰 사건 {len(log)}번: 리밸런싱 달, 시작 달 o, 그때 집 비중, 직전 12개월 관측 지수 로그 변화,"
      " 그리고 직전 12개월 실질 수익(주식·채권·집 = 걷어 낸 가격 + 임대 가산분)")
pos = {d: i for i, d in enumerate(dates)}
for dt, o, hw, s in sorted(log):
    m = pos[dt]; g12 = np.prod(1 + R[m - 12:m], 0) - 1
    print(f"  {dt:%Y-%m}  o={o:2d}  집 {hw * 100:5.1f}%  지수 {s * 100:+6.2f}%  | 주식 {g12[0] * 100:+6.1f}%  채권 {g12[1] * 100:+5.1f}%  집 {g12[2] * 100:+5.1f}%")

# (3) 하락한 해 전체와 비교: 리밸런싱 달마다 직전 12개월이 내린 경우는 몇 번이었나
falls = sum(1 for m in range(12, n) if sum(math.log1p(P[j]) for j in range(m - 12, m)) < 0)
print(f"\n직전 12개월 관측 지수가 내린 달: 전체 {n - 12}개월 중 {falls}개월")
yrs = sorted({d.year for d, *_ in log})
print("마찰이 걸린 해:", yrs)

# (4) CE 손실을 손으로: 위험회피 4, 7안
lg = out[0]
ce = np.expm1(np.log(np.mean(np.exp((1 - 4.0) * lg), -1)) / (1 - 4.0))
for c in range(1, 7):
    print(f"  안 {c} (지연 {delays[c]:2d}·할인 {discs[c]:.0%}): CE 손실 {(ce[0] - ce[c]) * 100:+.5f}%p")
