"""5장 실제 자료: q1a.c04_describe 와 core9.phi_hat/desmooth 를 읽기 전용으로 불러 동결 패널 kr_m 으로 표 5-1 을 다시 내고
저장된 descriptive.json(묶음 1a 본 실행)과 대조한다. 이어서 φ̂ 의 표본 불확실성을 정상 블록 부트스트랩(B=499, 저자 시드)으로 보고,
두 패널(kr_m 307개월, kr_1bii 306개월)의 φ̂·창 수 차이를 확인한다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch05_real.py"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1a as Q

R9 = ROOT / "book9_realestate"
kr = pd.read_csv(R9 / "data9" / "frozen" / "kr_m.csv", index_col=0, parse_dates=True)
saved = json.loads((R9 / "results9_gcp" / "1a" / "results9" / "main_1a" / "descriptive.json").read_text(encoding="utf-8"))["C04"]
print(f"kr_m: {len(kr)}개월 {kr.index[0]:%Y-%m} ~ {kr.index[-1]:%Y-%m}")
NAME = {"H_CAP_APT": "수도권 아파트", "H_NONCAP_APT": "지방 아파트", "H_DETACHED": "단독주택"}

worst = 0.0
for c in NAME:
    o = Q.c04_describe(kr[c], kr["KR_EQ"], 12); s = saved[f"kr_{c}"]
    print(f"\n{NAME[c]}: φ̂ {o['phi_hat']:.4f} (저장 {s['phi_hat']:.4f}), 표준오차 {o['phi_se']:.4f}, n {o['n']}")
    print("  수준     φ 사용   연 변동성  코스피 상관  걷은 뒤 자기상관  최대 낙폭  하한 닿은 달")
    for lab in ("phi0", "half", "hat", "upper95"):
        a = o[lab]
        print(f"  {lab:8s} {a['phi_used']:.3f}   {100 * a['vol_ann']:6.2f}%   {a['corr_eq']:+.3f}      {a['ac1_after']:+.3f}         "
              f"{100 * a['maxdd']:+6.1f}%   {a['n_floor']}")
        for k in ("vol_ann", "corr_eq", "maxdd"):
            worst = max(worst, abs(a[k] - s[lab][k]))
    print(f"  변동성 배수(φ̂/φ=0) {o['vol_ratio_hat']:.3f}, 95% 상한/φ̂ {o['upper95']['vol_ann'] / o['hat']['vol_ann']:.3f}")
print(f"\n저장값과의 최대 차이(변동성·상관·낙폭) {worst:.1e}")

# 손계산 하나: 실제 수도권 지수의 첫 몇 달을 φ̂ 로 걷기
r = kr["H_CAP_APT"].values; ph = K.phi_hat(r)
ds, _ = K.desmooth(r[:4], ph)
print("\n수도권 2001-01~04 지수 월 수익(%):", np.round(100 * r[:4], 3).tolist())
print("φ̂ 로 걷은 값(%, 2001-02~04):   ", np.round(100 * ds, 3).tolist())
print(f"손계산 2001-02: ({100 * r[1]:.3f} − {ph:.3f}×{100 * r[0]:.3f}) / {1 - ph:.3f} = {100 * (r[1] - ph * r[0]) / (1 - ph):.3f}")

# φ̂ 의 표본 불확실성: 정상 블록 부트스트랩(블록 평균 12개월). 이 스크립트의 시드(책 본 실행과 무관).
g = K.rng_for(905, 0)
idx = K.sb_index(len(r), 499, 12.0, g)
for c in NAME:
    x = kr[c].values
    pb = np.array([K.phi_hat(x[i]) for i in idx])
    q = np.quantile(pb, [0.025, 0.5, 0.975])
    print(f"φ̂ 부트스트랩 {NAME[c]:7s}: 2.5% {q[0]:.3f}  중앙 {q[1]:.3f}  97.5% {q[2]:.3f}  (해석적 95% 상한 {K.phi_hat(x) + 1.96 * np.sqrt((1 - K.phi_hat(x) ** 2) / len(x)):.3f})")

# 두 패널: 시작 달 하나 차이 → φ̂ 와 10년 창 수
b2 = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
for c in NAME:
    print(f"{NAME[c]:7s} φ̂: kr_m {K.phi_hat(kr[c].values):.4f} / kr_1bii {K.phi_hat(b2['P_' + c].values):.4f}")
print(f"10년 창: kr_m 원 지수 rolling {len(kr) - 120 + 1}개(2장) / kr_1bii 걷은 뒤 {len(b2) - 1}개월 → range(0, n−H) {len(b2) - 1 - 120}개(4장)")
