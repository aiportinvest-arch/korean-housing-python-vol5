"""11장 실제 자료: 경계 시험의 '모집단 값'을 긴 경로 두 개로 구했을 때 두 값이 얼마나 다른지(잣대 대비) 다시 잰다.
v1 = 긴 경로 120만 개월(q1b_ii.make_k1), v2 = 480만 개월(q1b_ii2.make_k1_x4). θ(가격 이동 h)는 저장된 경계 시험 JSON 의 값을 그대로 쓴다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch11_long.py"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L
import q1b_ii2 as L2

BF = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9"
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
TOL = 0.25                                       # run9b.CE_POP_TOL: 두 경로 차 ≤ 잣대 × 0.25 면 '정밀'
print(f"긴 경로 길이: v1 {K.LONG:,}개월, v2 {4 * K.LONG:,}개월 / 허용 두 경로 차 = 잣대 × {TOL}")

for h, nm in (("H_CAP_APT", "수도권 아파트"), ("H_NONCAP_APT", "지방 아파트")):
    f1 = L.make_k1(df, h)
    f2 = L2.make_k1_x4(df, h)
    print(f"\n=== {nm}")
    print("  시험   θ(월 가격 이동)   v1: 모집단 d (경로0, 경로1)  차/잣대 | v2: 모집단 d (경로0, 경로1)  차/잣대 | 저장 v1·v2")
    for kind in ("T0", "T1p", "T1m"):
        s1 = json.loads((BF / "bfix_1b_ii" / f"K1_{h}" / f"{kind}_0.json").read_text(encoding="utf-8"))
        s2 = json.loads((BF / "bfix_1b_ii_v2" / f"K1v2_{h}" / f"{kind}_0.json").read_text(encoding="utf-8"))
        row = f"  {kind:4s}"
        for f, s in ((f1, s1), (f2, s2)):
            t0 = time.time()
            th = s["theta"]["h"]
            a = f.pop_d({"h": th}, 0)[0]; b = f.pop_d({"h": th}, 1)[0]
            dev = abs(a - b) / f.yard[0]
            row += f"  {th:+.6f}  ({a:+.4f}, {b:+.4f})  {dev:.3f}{'*' if dev > TOL else ' '}"
        row += f" | {s1['pop_check']['two_path_maxdiff_over_yard']:.3f}·{s2['pop_check']['two_path_maxdiff_over_yard']:.3f}"
        print(row)
    print("  (* = 허용치 0.25 초과 → v1 에서 '모집단 부정확' 표시)")
    # 시험의 목표: T0 은 d = 0, T1p 는 d = +잣대, T1m 은 d = −잣대가 되도록 h 를 맞춘 세계
print("\n경로 길이를 4배로 하면 몬테카를로 오차는 대략 1/2 로 준다(√4).")
