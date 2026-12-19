"""11장 실제 자료: q1b_ii 의 K1 가족(전세 끼고 사기 − 대출 없이 월세)을 동결 패널 kr_1bii 로 돌리고 저장 결과와 대조한다.
본 판정 B 는 999. 인자 없이 돌리면 B=399 로 줄여 돌린다(구간이 조금 다르다). 인자 999 를 주면 저장 값과 같아야 한다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch11_real.py [B]"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L

B = int(sys.argv[1]) if len(sys.argv) > 1 else 399
SAVED = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_ii"
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"kr_1bii: {len(df)}개월 {df.index[0]:%Y-%m} ~ {df.index[-1]:%Y-%m}")

for h, nm in (("H_CAP_APT", "수도권 아파트"), ("H_NONCAP_APT", "지방 아파트")):
    f = L.make_k1(df, h)
    sv = json.loads((SAVED / f"K1_{h}" / "main.json").read_text(encoding="utf-8"))
    print(f"\n=== {nm} ({f.name}, q={f.q}, 잣대 {f.yard[0]}, 칸 {f.cells})")
    # 1) 두 원장을 따로 돌려 위험당 수익(평균/표준편차)을 본다
    cols, sp = L._cols(f.X, None)
    xb, _ = L.windows(cols, 120, **f.base)
    xg, _ = L.windows(cols, 120, **f.cases[0][1])
    jr0 = cols["jr"]
    print(f"  창 수 {len(xb)} (첫 창 시작 {df.index[1]:%Y-%m}, 마지막 창 시작 {df.index[len(xb)]:%Y-%m}), 전세가율 범위 {jr0.min():.3f}~{jr0.max():.3f}")
    for lab, x in (("대출 없이 월세", xb), ("전세 끼고 사기", xg)):
        print(f"  {lab}: 10년 실질 MIRR 평균 {x.mean() * 100:+.2f}%  표준편차 {x.std(ddof=1) * 100:.2f}%  비율 {L._ratio(x):+.3f}"
              f"  하위 10% {np.quantile(x, .1) * 100:+.2f}%  최저 {x.min() * 100:+.2f}%")
    # '무이자'의 값: 전세로 놓으면 포기하는 순월세(공실·관리 뒤) ÷ 보증금 = 보증금의 암묵 금리(연)
    imp = cols["ry"] * (1 - L.VAC[1]) * (1 - L.MGMT[1]) / cols["jr"]
    dep = (1 + cols["cash"]) ** 12 - 1
    print(f"  포기한 순월세/보증금(연): 평균 {imp.mean() * 100:.2f}% (범위 {imp.min() * 100:.2f}~{imp.max() * 100:.2f}%)"
          f" / 같은 기간 예금 연 {dep.mean() * 100:.2f}%, 주담대 금리 평균 {cols['rate'].mean():.2f}%")
    d = f.stat(f.X)
    print(f"  d = 비율 차 {d[0]:+.4f} (저장 {sv['d'][0]:+.4f})")
    # 2) 부트스트랩 동시 구간(칸 하나 → 보정 없이 부트스트랩 임계값)
    g = K.rng_for(f.q, 0)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    J = K.judge9(d, D, f.yard)
    print(f"  B={B}: c={J['c']:.3f} 구간 [{J['lo'][0]:+.3f}, {J['hi'][0]:+.3f}] → {J['code'][0]}")
    print(f"  저장(B={sv['B']}): c={sv['c']:.3f} 구간 [{sv['lo'][0]:+.3f}, {sv['hi'][0]:+.3f}] → {sv['code'][0]}")
    # 3) 판정 없이 세는 사건(flags)
    rep = f.flags()
    for k, v in rep.items():
        q50, q90, mx = v["deposit_drop_over_equity_q50_q90_max"]
        print(f"  [{k}] 창 {v['windows']}, 손실 경로 {v['loss_paths']}, 보증금 감소 창 {v['deposit_down']}, "
              f"차액/자기자본 중앙 {q50:.3f}·90% {q90:.3f}·최대 {mx:.3f}, 준비금 10/25/50% 초과 "
              f"{'/'.join(str(v['shortfall_vs_reserve'][r]) for r in ('0.1', '0.25', '0.5'))}, MIRR 하위 10% {v['mirr_q10'] * 100:+.2f}%")
    same = rep == sv["ledger_report"]
    print(f"  flags 가 저장된 ledger_report 와 같은가: {same}")
