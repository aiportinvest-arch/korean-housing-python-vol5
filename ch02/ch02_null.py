"""2장 판정 방법 시험 — C01 가족의 T2a(열 정렬)·T2n(근접 귀무) 귀무 시험을 등록된 크기(R=500, B=999)로 다시 돌린다.

run9.run_task 의 T2a·T2n 갈래와 같은 순서(근 찾기 -> 모집단 확인 -> null_run)를 엔진 함수로 밟는다.
저장된 결과(1a/C01_kr/T2a.json: 52/500, T2n.json: 23/500)와 대조한다. 몇 분 걸린다.
"""
import json
import os
import sys
import time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 먼저 지정하세요."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np                 # noqa: E402
import pandas as pd                # noqa: E402
from scipy.optimize import brentq  # noqa: E402
import core9 as K                  # noqa: E402
import q1a as Q                    # noqa: E402

RES = B9 / "results9_gcp/1a/results9/main_1a/C01_kr"
R = int(os.environ.get("CH02_R", K.R_NULL))
B = int(os.environ.get("CH02_B", K.B_NULL))
kr = pd.read_csv(B9 / "data9/frozen/kr_m.csv", index_col=0, parse_dates=True)
f = Q.make_c01("C01_kr", 41, 1, kr[["KR_EQ", "KR_BOND", "CASH", "CPI", "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]].values, 3, 3, 12, 12.0)
print(f"세계 수 R = {R}, 세계 안 가상 역사 B = {B} (등록값 R=500, B=999)")

# T2a: 모든 열의 실질 로그 평균을 맞추고 집에 δ 를 더해 아홉 칸 모집단 d 를 모두 +잣대(0.005)로
t0 = time.time()
th = brentq(lambda t: f.pop_d({"a": t})[0] - f.yard[0], -0.2, 0.2, xtol=1e-14, rtol=1e-13, maxiter=500)
pop = f.pop_d({"a": th})
print(f"\n[T2a 열 정렬] θ_a = {th:.6e} (저장 {json.loads((RES / 'T2a.json').read_text())['theta']['a']:.6e})")
print(f"  모집단 d 아홉 칸 범위 [{pop.min():.12f}, {pop.max():.12f}] -> 모두 잣대 위 경계")
out = f.null_run({"a": th}, pop, R, B, tag=900)
sv = json.loads((RES / "T2a.json").read_text(encoding="utf-8"))
print(f"  가족 거짓 라벨 세계 {out['events']}/{R} = {out['rate']:.3f}, CP95 [{out['cp95'][0]:.3f}, {out['cp95'][1]:.3f}], "
      f"반대 방향 {out['wrong_direction']}, 이상 징후 {out['flag_anomaly']}  ({time.time() - t0:.0f}초)")
print(f"  저장값: {sv['events']}/{sv['R']} = {sv['rate']}, 반대 방향 {sv['wrong_direction']}, 이상 징후 {sv['flag_anomaly']}")

# T2n: 집 = 집0 + 잡음, 비교 자산 = 집0 + δ + 잡음. 가족 max|모집단 d| = 잣대가 되는 δ 를 찾는다.
t0 = time.time()
grid = np.linspace(-0.05, 0.05, 121)
mx = np.array([np.max(np.abs(f.pop_d({"n": t}))) for t in grid]); i0 = int(np.argmin(mx))
j = next(k for k in range(i0, len(grid)) if mx[k] > f.yard.min())
thn = brentq(lambda t: np.max(np.abs(f.pop_d({"n": t}))) - f.yard.min(), grid[i0], grid[j], xtol=1e-14, rtol=1e-13, maxiter=500)
popn = f.pop_d({"n": thn})
print(f"\n[T2n 근접 귀무] 격자 최소 max|d|/잣대 = {mx[i0] / f.yard.max():.4f}, θ_n = {thn:.6e}")
print("  모집단 d(%p):", np.round(popn * 100, 3).tolist())
outn = f.null_run({"n": thn}, popn, R, B, tag=950)
svn = json.loads((RES / "T2n.json").read_text(encoding="utf-8"))
print(f"  가족 거짓 라벨 세계 {outn['events']}/{R} = {outn['rate']:.3f}, 반대 방향 {outn['wrong_direction']}  ({time.time() - t0:.0f}초)")
print(f"  저장값: {svn['events']}/{svn['R']} = {svn['rate']}, 반대 방향 {svn['wrong_direction']}")
print(f"\n이상 징후 기준: 500개 중 33개 초과(core9.null_summary). T2a 는 {out['events']} > 33 -> 표시, 판정은 유지(1a 규칙)")
