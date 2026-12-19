"""6장: v1(q1b_ii) 과 v2(q1b_ii2) 세금 함수를 같은 입력에 넣어 무엇이 바뀌었는지 숫자로 본다(엔진은 읽기 전용 import).
① 장기보유특별공제: v1 '보유 연수 × 8%, 최대 80%' vs v2 표1·표2  ② 1주택 보유세 v1·v2  ③ 임대소득세 v2 공통 함수
④ 같은 가격 경로(10년 뒤 1.5배)에서 거주 0·24개월, 조정대상지역 0·1 의 세후 MIRR 과 양도세(v2 원장).
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch06_tax.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book9_realestate" / "engine9"))
import numpy as np
import q1b_ii as L
import q1b_ii2 as L2

# ①
print("① 장기보유특별공제율(%)        보유 3년  5년  10년  15년  20년")
v1 = [min(0.08 * h, 0.8) if h >= 3 else 0.0 for h in (3, 5, 10, 15, 20)]
print("   v1 (보유×8%, 최대 80%)        " + "  ".join(f"{100 * x:4.0f}" for x in v1))
print("   v2 표1 (거주 없음)            " + "  ".join(f"{100 * L2._ltd(h, 0, False):4.0f}" for h in (3, 5, 10, 15, 20)))
print("   v2 표2 (거주 2년)             " + "  ".join(f"{100 * L2._ltd(h, 2, True):4.0f}" for h in (3, 5, 10, 15, 20)))
print("   v2 표2 (보유 내내 거주)       " + "  ".join(f"{100 * L2._ltd(h, h, True):4.0f}" for h in (3, 5, 10, 15, 20)))

# ②
PBR, PRT, CBR, CRT = L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT
print("\n② 1주택 연 보유세(원)   v1 _hold_tax      v2 _hold_tax2     C03 단순 가정(0.2%)")
for P in (3e8, 6e8, 12e8, 20e8):
    a = L._hold_tax(P, P, 1, L.PUB_RATIO, L.FMV_PROP_1, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N, PBR, PRT, CBR, CRT)
    b = L2._hold_tax2(P, P, 1, L.PUB_RATIO, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N, PBR, PRT, CBR, CRT)
    print(f"   {P / 1e8:4.0f}억     {a:12,.0f}     {b:12,.0f}     {P * L.HTAX_SIMPLE:12,.0f}")

# ③
print("\n③ 임대소득세 v2(지방세 포함, 기본공제 0)")
for y in (1.0e7, 2.0e7, 2.1e7, 3.0e7):
    print(f"   연 총수입 {y / 1e4:5.0f}만 원 → {L2._rent_tax(y, L.RENT_SEP_RATE, L.RENT_EXP, 0.0, L.RENT_SEP_CAP, L.RENT_OVER_RATE, L.LOCAL):10,.0f}원")

# ④ 10년 뒤 1.5배(물가·예금 0, 임대 0, 비용 0): 양도세 차이만 남김
n = 200; z = np.zeros(n)
cols = {"p": np.full(n, 1.5 ** (1 / 120) - 1), "ry": z.copy(), "cash": z.copy(), "cpi": np.zeros(n + 1), "rate": z.copy(), "jr": z.copy()}
base = dict(acq_rt=0, sale_rt=0, maint=0, vac=0, mgmt=0)
print("\n④ 10년 보유, 값 1.5배(그 밖의 흐름 0): 세후 연 MIRR")
for P0 in (6e8, 10e8):
    for adj in (0, 1):
        row = []
        for rm in (0, 24):
            x = L2.windows2(cols, 120, P0=P0, adj=adj, res_m=rm, **base)[0][0]
            row.append(x)
        print(f"   {P0 / 1e8:3.0f}억 조정대상지역 {adj}: 전 기간 임대 {100 * row[0]:.3f}% / 2년 거주 {100 * row[1]:.3f}%"
              f"  (세금 없을 때 {100 * (1.5 ** 0.1 - 1):.3f}% 에서 취득세·보유세·양도세 차감)")
