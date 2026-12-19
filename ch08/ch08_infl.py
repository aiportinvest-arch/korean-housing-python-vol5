# ch08_infl.py — 8장 실제 자료(2): q1b_ib.make_c08 로 물가 상위 25% 표시와 InflFam 통계를 동결 자료 kr_1bi 로 다시 만든다.
# 현금 열은 run9b2.cash 와 같은 방식(kr_m 의 CASH 를 kr_1bi 행에 맞춤)으로 읽는다(run9b2 를 import 하지 않고 같은 두 줄을 옮김).
# 통계가 표본 평균의 함수라 부트스트랩이 싸다: 본 판정과 같은 B=4,999 로 돌리고, 저장된 보정 임계값 c 로 구간을 만든다.
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("환경 변수 AIPORT_ROOT(앱 원본 루트)를 지정하세요."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_ib as QB

FZ = ROOT / "book9_realestate/data9/frozen"
df = pd.read_csv(FZ / "kr_1bi.csv", index_col=0, parse_dates=True)
cash = pd.read_csv(FZ / "kr_m.csv", index_col=0, parse_dates=True)["CASH"].reindex(df.index).values
BF = ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_b"
NAME = {"H_CAP_APT": "수도권 아파트", "H_NONCAP_APT": "지방 아파트", "H_DETACHED": "단독주택"}

X, hs, thr = QB.c08_X(df, "kr", cash)
flag = X[:, 0].astype(bool)
print(f"직전 12개월 물가 상승률 75분위 문턱 = {thr*100:.2f}%, 표시된 달 = {int(flag.sum())}개 / {len(df)}개월")
yrs = pd.Series(flag, index=df.index).groupby(df.index.year).sum()
print("연도별 표시 달 수: " + ", ".join(f"{y}:{int(n)}" for y, n in yrs.items() if n > 0))
runs, start = [], None
for t, (d, f_) in enumerate(zip(df.index, flag)):
    if f_ and start is None:
        start = d
    if (not f_ or t == len(df) - 1) and start is not None:
        end = d if f_ else df.index[t - 1]; runs.append((start, end)); start = None
print("연속 구간: " + "; ".join(f"{a:%Y-%m}~{b:%Y-%m}" for a, b in runs))

for kind in ("a", "b"):
    f = QB.make_c08(df, "kr", cash, kind)
    sv = json.loads((BF / f"C08{kind}_kr/main.json").read_text(encoding="utf-8"))
    d = np.asarray(f.stat(f.X))
    t0 = time.time(); B = 4999
    D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), B, f.L, K.rng_for(f.q, 0))]))
    J = K.judge9(d, D, f.yard)
    s = np.nanstd(D, 0, ddof=1); c = sv["c_used"]
    print(f"\nC08{kind}: 잣대 {f.yard[0]*100:.0f}%p, 정확 모집단 {f.exact}, B={B} {time.time()-t0:.1f}초, "
          f"이번 c_boot {J['c']:.3f} / 저장 c_boot {sv['c_boot']:.3f}, 저장 사용 c {c:.3f}")
    for i, h in enumerate(hs):
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        lab = "악화 입증" if hi <= -f.yard[i] and hi < 0 else "개선 입증" if lo >= f.yard[i] and lo > 0 else "불확실"
        print(f"  {NAME[h]:<7} d {d[i]*100:+6.2f}  구간 [{lo*100:+6.2f}, {hi*100:+6.2f}]  {lab:<5}  "
              f"저장 {sv['d'][i]*100:+6.2f} [{sv['lo'][i]*100:+6.2f}, {sv['hi'][i]*100:+6.2f}] {sv['code'][i]}")

mh, mc = QB.InflFam("x", 48, X, hs, "a")._m(X)
print(f"\n표시 달 평균 월 실질 로그: 집 {np.round(mh*100, 3)}%, 현금 {mc[0]*100:.3f}% → 연 현금 실질 {np.expm1(12*mc[0])*100:+.2f}%")
