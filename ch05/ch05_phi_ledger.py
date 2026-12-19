"""5장: φ 가정이 서술에서 끝나지 않고 원장(4·6장)으로 스미는 정도. q1b_ii(C03 가족)와 q1b_ii2.breakeven2 를 읽기 전용으로 불러
동결 패널 kr_1bii 에서 φ 를 0·절반·φ̂·95% 상한으로 바꿔 점추정만 다시 낸다(부트스트랩 없음, 판정 아님).
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch05_phi_ledger.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L
import q1b_ii2 as L2

df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
r = df["P_H_CAP_APT"].values; n = len(r)
ph = K.phi_hat(r); se = np.sqrt((1 - ph ** 2) / n)
levels = (("φ=0", 0.0), ("절반", ph / 2), ("φ̂", ph), ("상한95", ph + 1.96 * se))
print(f"수도권 아파트 kr_1bii: n {n}, φ̂ {ph:.4f}, 95% 상한 {ph + 1.96 * se:.4f}")

f = L.make_c03(df)
print("\n[C03] 10년 창 실질 MIRR 평균(연 %)과 위험당 수익 차이 d(칸 − 대출 없음)")
print("수준     대출없음 평균  70%고정 평균   d: " + "  ".join(c for c in f.cells))
for lab, p in levels:
    f.phi = p
    cols, _ = L._cols(f.X, f.phi)
    m0 = L.windows(cols, 120, **f.base)[0].mean()
    m7 = L.windows(cols, 120, **f.cases[5][1])[0].mean()
    d = f.stat(f.X)
    print(f"{lab:6s}  {100 * m0:+7.2f}      {100 * m7:+7.2f}     " + "  ".join(f"{v:+.3f}" for v in d))

print("\n[C05 v2] 수도권 아파트, 전 기간 월세(adj 1, 거주 0): 보유 기간별 예금 대비 우위 비율 p(h)와 h*")
Z = np.column_stack([df["P_H_CAP_APT"], df["RY_H_CAP_APT"], df["CASH"], df["CPI"], df["RATE"], np.zeros(n), np.zeros(n), np.zeros(n)])
for lab, p in levels:
    cols, _ = L._cols(Z, p)
    hs, ps = L2.breakeven2(cols, 1, 0)
    hs_txt = "20년 안 미교차" if hs > L2.HMAX else f"{hs}년"
    print(f"{lab:6s} h* {hs_txt:10s} p(1,3,5,10,15,20) = " + " ".join(f"{ps[h - 1]:.2f}" for h in (1, 3, 5, 10, 15, 20)))
cols, _ = L._cols(Z, None)
print(f"(φ 를 주지 않음 = 본 실행과 같은 '세계별 재추정': h* {L2.breakeven2(cols, 1, 0)[0]}, 21 = 20년 안 미교차)")
