"""10장 실제 자료: '손실이 작다'를 싣기 전에 하는 포함률 점검(cov0)을 줄여서 다시 돌린다.
등록 계산은 생성 역사 R=500, 세계마다 부트스트랩 B=999. 여기서는 R=100, B=199 로 줄였다(시드 대역 4000 은 같다).
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch10_cov.py [R] [B]"""
import json, os, sys, time
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ib as QB
import q1b_i as Q

R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
B = int(sys.argv[2]) if len(sys.argv) > 2 else 199
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bi.csv", index_col=0, parse_dates=True)
f = QB.make_c10(df, "kr")
t0 = time.time()

# 모집단 손실: 원 표본을 120만 개월 긴 경로 두 개로 늘려 평균(θ = 0, 마찰 그대로)
p0 = f.pop_d({}, 0); p1 = f.pop_d({}, 1); pop = (p0 + p1) / 2
print("모집단 손실(연 %p, 긴 경로 2개 평균):", np.round(pop * 100, 5))
print(f"두 경로 차 / 잣대 = {np.max(np.abs(p0 - p1)) / QB.YARD:.6f}  ({time.time() - t0:.0f}초)")

n = len(f.X); miss = 0; per_cell = np.zeros(len(f.cells), int); Us = []
for r in range(R):
    g = K.rng_for(f.q, 4000, 0, r)                          # 등록 계산과 같은 시드 대역
    Xr = f.X[K.sb_index(n, 1, f.L, g, total=n)[0]]          # 생성기에서 새 역사 하나(정상 부트스트랩)
    _, U, _ = Q._rb(f, Xr, B, g)                            # 그 역사에서 다시 구한 한쪽 동시 상한
    bad = pop > U + 1e-12
    miss += bool(bad.any()); per_cell += bad; Us.append(U)
Us = np.array(Us)
print(f"\nR={R}, B={B}: 상한이 모든 칸에서 모집단 손실을 덮은 세계 {R - miss}/{R} = {1 - miss / R:.3f}")
print("  칸별로 못 덮은 세계 수:", dict(zip(f.cells, per_cell.tolist())))
print("  세계별 상한(연 %p) 중앙값:", np.round(np.median(Us, 0) * 100, 4))
print("  세계별 상한(연 %p) 최솟값:", np.round(Us.min(0) * 100, 5))
saved = json.loads((ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_i_b" / "C10_kr" / "cov0.json").read_text(encoding="utf-8"))
print(f"저장(R=500, B=999): 포함률 {saved['cover_rate']:.3f}, 못 덮은 비율의 95% 구간 {np.round(saved['cp95_miss'], 3).tolist()}")
print(f"걸린 시간 {time.time() - t0:.0f}초")
