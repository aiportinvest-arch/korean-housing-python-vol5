"""14장 실제 자료 — 엔진 q1b_ii·q1b_ii2 의 numba 세금 함수와 K4Fam 을 읽기 전용으로 불러
(1) ch14_try.py 의 손 옮김과 세액을 대조하고 (2) 동결 자료 kr_1bii.csv 로 표 14-1 의 9칸(본 6 + 감도 3)을 다시 계산해
저장된 B 정정 결과(results9_gcp/bfix/.../bfix_1b_ii_v2)와 대조한다. 절차는 run9c2.run_task 'rulecalc' 와 같다(B 999, 시드 rng_for(64, 0))."""
import json
import os
import sys
import time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하고 다시 실행하십시오."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"]); B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd   # noqa: E402
import core9 as K                  # noqa: E402
import core9b as KB                # noqa: E402
import q1b_ii as L                 # noqa: E402
import q1b_ii2 as L2               # noqa: E402

EOK = L.EOK
PBR, PRT = L.PROP_BR, L.PROP_RT; CBR, CRT = L.CPT_BR, L.CPT_RT
c = L.consts()      # [공시비율, FMV1, FMVN, FMVC, 공제1, 공제N, 고가 기준, 분리세율, 필요경비, 공제, 2천만, 한계세율, 중과, 기본공제, 취득 8%, 지방세]

# ---- 1. 세금 함수 직접 호출 (엔진의 numba 함수)
print("[1] 엔진 함수로 세액")
print("  _acq1:", ", ".join(f"{p:g}억 {L._acq1(p * EOK):.2%}" for p in (5, 6, 7.5, 9, 12)))
for P in (6, 12, 20):
    h1 = L2._hold_tax2(P * EOK, P * EOK, 1, c[0], c[2], c[3], c[4], c[5], PBR, PRT, CBR, CRT)
    h2 = L2._hold_tax2(P * EOK, P * EOK, 2, c[0], c[2], c[3], c[4], c[5], PBR, PRT, CBR, CRT)
    print(f"  _hold_tax2 {P}억: reg1 {h1:,.0f}원, reg2 {h2:,.0f}원")
for y in (1.8e7, 2.0e7, 2.0001e7, 2.5e7):
    print(f"  _rent_tax {y / 1e4:,.1f}만: {L2._rent_tax(y, c[7], c[8], L2.RENT_DED_V2, c[10], c[11], c[15]):,.0f}원")
print("  _ltd(10,0,F) {:.2f}  _ltd(10,10,T) {:.2f}  _ltd(10,2,T) {:.2f}".format(L2._ltd(10, 0, False), L2._ltd(10, 10, True), L2._ltd(10, 2, True)))
print("  ADJ(조정대상지역 가정):", L2.ADJ)

# ---- 2. 표 14-1: K4 v2 9칸
df = pd.read_csv(B9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"\n[2] 자료 kr_1bii {df.index[0]:%Y-%m}~{df.index[-1]:%Y-%m} {len(df)}개월 → 10년 창 {len(df) - 1 - 120}개")
bf = B9 / "results9_gcp" / "bfix" / "results9" / "bfix_1b_ii_v2"
B = 999
NAMES = {"H_CAP_APT": "수도권", "H_NONCAP_APT": "지방"}
rows = []
t0 = time.time()
for h, adj0 in (("H_CAP_APT", False), ("H_NONCAP_APT", False), ("H_CAP_APT", True)):
    for P in (6, 12, 20):
        f = L2.K4Fam(h, P * EOK, df)
        if adj0:
            f.adj = 0                                  # 감도: 수도권을 조정대상지역 아님으로
        g = K.rng_for(f.q, 0)
        d = f.stat(f.X)
        D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
        J = KB.judge_c(d, D, f.yard, 0.0)
        tag = f"K4v2{'s' if adj0 else ''}_{h}_{P}{'_adj0' if adj0 else ''}"
        S = json.loads((bf / tag / "rulecalc.json").read_text(encoding="utf-8"))
        fl = f.flags()
        rows.append((("(감도)" if adj0 else "") + NAMES[h], P, J, S, fl))
print(f"  계산 {time.time() - t0:.1f}초 (9칸 × 부트스트랩 {B}개 × 두 원장)")
print(f"  {'칸':<10}{'d(%p)':>8}{'구간':>18}{'판정':>22}  | 저장 d·구간·판정 일치")
for nm, P, J, S, fl in rows:
    same = (abs(J["d"][0] - S["d"][0]) < 1e-12 and abs(J["lo"][0] - S["lo"][0]) < 1e-12 and J["code"] == S["code"])
    print(f"  {nm + ' ' + str(P) + '억':<10}{J['d'][0] * 100:>8.2f}  [{J['lo'][0] * 100:+.2f}, {J['hi'][0] * 100:+.2f}]"
          f"{J['code'][0]:>22}  | {'예' if same else '아니오'}")
print("\n[3] 원장 보고(실제 표본, 10년 창 중앙 실질 MIRR)")
for nm, P, J, S, fl in rows:
    a, b = fl["one_house_rented"], fl["second_house"]
    print(f"  {nm} {P}억: 유일한 집 {a['mirr_q50']:+.2%} (하위10% {a['mirr_q10']:+.2%}) / 두 번째 집 {b['mirr_q50']:+.2%}"
          f" (하위10% {b['mirr_q10']:+.2%}), 손실 경로 {a['loss_paths']}·{b['loss_paths']}")
