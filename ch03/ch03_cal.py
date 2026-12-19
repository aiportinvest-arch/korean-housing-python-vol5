"""3장 보정 임계값 — C02 중간/중간 가족의 c_cal 을 열 정렬 생성기에서 다시 구하고(보정 세계 500개, 시드 2000),
다른 시드(3000)의 세계 500개로 검증한다. run9b.run_task 의 T2cal 갈래와 같은 순서다.
저장값(T2cal.json: c_cal 2.2105, 검증 26/500)과 대조한다. 몇 분 걸린다. CH03_R 로 세계 수를 줄일 수 있다.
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
import core9b as KB                # noqa: E402
import q1b_i as Q                  # noqa: E402

R = int(os.environ.get("CH03_R", KB.R_CAL)); B = K.B_NULL
df = pd.read_csv(B9 / "data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
f = Q.make_c02(df, "kr", 1, 1)
sv = json.loads((B9 / "results9_gcp/1b_i_a/results9/main_1b_i_a/C02_kr_r1_c1/T2cal.json").read_text(encoding="utf-8"))
print(f"가족 {f.name}, 칸 {f.cells}, 잣대 {f.yard.tolist()}, 보정·검증 세계 {R}개씩, 세계 안 B = {B}")

t0 = time.time()
th = brentq(lambda t: f.pop_d({"a": t})[0] - f.yard[0], -0.2, 0.2, xtol=1e-14, rtol=1e-13, maxiter=500)
pop, chk = f.pop_check({"a": th})
print(f"[생성기] 열 정렬 θ_a = {th:.6e} (저장 {sv['theta']['a']:.6e}), 모집단 d = {np.round(pop, 12).tolist()}, {chk['method']}")

S, ni = KB.cal_worlds(f, {"a": th}, pop, 0, R, B)
c_cal, info = KB.cal_quantile(S, ni)
S = np.array(S)
print(f"[보정] 세계별 S_r = max_i (|d_i| - 잣대)/s_i : 중앙값 {info['q50']:.4f} (저장 {sv['cal_info']['q50']:.4f}), "
      f"95% 분위(higher) c_cal = {c_cal:.4f} (저장 {sv['c_cal']:.4f})  ({time.time() - t0:.0f}초)")
print(f"       S_r > 0 인 세계(부트스트랩 없이 점추정만으로 잣대를 넘은 세계) {np.mean(S > 0):.1%}")
for q in (0.5, 0.8, 0.9, 0.95, 0.99):
    print(f"       분위 {q:.2f}: {np.quantile(S, q, method='higher'):.4f}")

t0 = time.time()
ev, wrong = KB.val_worlds(f, {"a": th}, pop, c_cal, 0, R, B)
v = KB.val_summary(ev, wrong, R)
print(f"[검증] 시드 3000 세계 {R}개: 거짓 라벨 {v['events']}/{R} = {v['rate']:.3f}, CP95 [{v['cp95'][0]:.3f}, {v['cp95'][1]:.3f}], "
      f"반대 방향 {v['wrong_direction']}, 이상 징후 {v['flag_anomaly']}  ({time.time() - t0:.0f}초)")
print(f"       저장값: {sv['validation']['events']}/{sv['validation']['R']} = {sv['validation']['rate']}, 반대 방향 {sv['validation']['wrong_direction']}")

# 같은 검증 세계에서 보정 없이(c = c_boot 만) 판정했다면
ev0, w0 = KB.val_worlds(f, {"a": th}, pop, 0.0, 0, R, B)
print(f"[비교] 같은 세계에서 c_floor = 0(부트스트랩 임계값만): 거짓 라벨 {ev0}/{R} = {ev0 / R:.3f}")
