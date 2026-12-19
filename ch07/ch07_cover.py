# ch07_cover.py — 7장 실제 자료: 후회 상한(regret_bound)과 그 포함률 점검(regret_coverage)을 줄여서 다시 돌린다.
# 본 계산: regret_bound B=4,999, regret_coverage R=500 세계 × B=999. 여기서는 B=199, R=40 × B=99 로 줄였다.
# 줄인 만큼 숫자는 흔들린다. 저장된 값(bfix regret.json)과 나란히 찍어 크기만 견준다.
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("환경 변수 AIPORT_ROOT(앱 원본 루트)를 지정하세요."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_i as Q

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
rs = json.loads((ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_a/C06r_kr/regret.json").read_text(encoding="utf-8"))
fr = Q.make_c06(df, "kr", regret=True)

t0 = time.time()
r, U, c = Q.regret_bound(fr, B=199)
print(f"regret_bound B=199: c_up = {c:.3f} (저장 {rs['c_up']:.3f}), {time.time() - t0:.1f}초")
print(f"  상한 < 잣대 칸 {int((U < fr.yard).sum())}/75 (저장 {int((np.array(rs['upper']) < 0.0025).sum())}/75)")
i = fr.cells.index("g6.5-w0.2")
print(f"  가장 낮은 상한 칸 γ6.5·20%: 후회 {r[i]*100:.2f}, 상한 {U[i]*100:.2f}%p (저장 {rs['upper'][i]*100:.2f})")

t0 = time.time()
p0 = fr.pop_d({}, 0); p1 = fr.pop_d({}, 1)
print(f"모집단 후회(긴 경로 {K.LONG:,}개월 × 2): 두 경로 최대 차이 / 잣대 = {np.max(np.abs(p0 - p1)) / 0.0025:.3f} "
      f"(저장 {rs['coverage']['two_path_maxdiff_over_yard']:.3f}), {time.time() - t0:.1f}초")
pop = (p0 + p1) / 2
for gg in ("1.0", "4.0", "6.5"):
    row = [pop[fr.cells.index(f'g{gg}-w{w}')] * 100 for w in ("0.0", "0.05", "0.1", "0.15", "0.2")]
    print(f"  γ {gg}: 모집단 후회 " + " ".join(f"{x:.2f}" for x in row))

t0 = time.time()
cv = Q.regret_coverage(fr, R=40, B=99)
print(f"regret_coverage R=40, B=99: 포함률 {cv['cover_rate']:.3f}, CP95(놓침) [{cv['cp95_miss'][0]:.3f}, {cv['cp95_miss'][1]:.3f}], "
      f"γ 구간별 {cv['cover_rate_by_gamma']}, {time.time() - t0:.1f}초")
print(f"저장(R=500, B=999): 포함률 {rs['coverage']['cover_rate']:.3f}, 기준 0.95 → '허용 손실 이내' 게재 {rs['verdict_valid']}")
