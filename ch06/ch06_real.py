"""6장 실제 자료: q1b_ii2.breakeven2(v2 원장 _win2)를 읽기 전용으로 불러 동결 패널 kr_1bii 로 C05v2 여섯 칸을 다시 계산한다.
run9c2.c05_main(64~76행)과 같은 입력·시드(rng_for(45, 2, 칸 번호))·반복 수(B=1,999)·본페로니(6칸)로 p(h), h*, 구간, 라벨을 내고
저장된 c05main.json(묶음 1b-ii v2 본 실행)과 대조한다. 실행기(run9c2)는 import 하지 않고 필요한 몇 줄만 옮겼다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch06_real.py [B]"""
import json, os, sys, time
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

B = int(sys.argv[1]) if len(sys.argv) > 1 else 1999
R9 = ROOT / "book9_realestate"
SAVED = R9 / "results9_gcp" / "1b_ii_v2" / "results9" / "main_1b_ii_v2"
df = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
n = len(df)
SERIES = ("H_CAP_APT", "H_NONCAP_APT", "H_DETACHED")
CELLS = [f"C05v2_{h}_{c}" for h in SERIES for c in L2.RES_CASES]       # run9c2.py 33행과 같은 순서
NB = len(CELLS)
NAME = {"H_CAP_APT": "수도권 아파트", "H_NONCAP_APT": "지방 아파트", "H_DETACHED": "단독주택"}


def c05_cols(h):                                       # run9c.py 116~119행
    return np.column_stack([df[f"P_{h}"], df[f"RY_{h}"], df["CASH"], df["CPI"], df["RATE"], np.zeros(n), np.zeros(n), np.zeros(n)])


def stat(Z, adj, res_m):                               # run9c2.py 55~57행(save 1)
    cols, _ = L._cols(Z, None)
    return L2.breakeven2(cols, adj, res_m)


def txt(h):
    return "20년 안 미교차" if h > L2.HMAX else f"{int(h)}년"


print(f"kr_1bii {n}개월, B = {B}, 본페로니 칸 {NB}, 분위 [{0.025 / NB:.5f}, {1 - 0.025 / NB:.5f}]")
lab_ko = {"shorter_than_5y": "5년보다 짧다", "longer_than_5y": "5년보다 길다", "uncertain": "불확실"}
for ci, name in enumerate(CELLS):
    t0 = time.time()
    h, case = name.split("_", 1)[1].rsplit("_", 1)
    adj, res_m = L2.ADJ[h], L2.RES_CASES[case]
    Z = c05_cols(h)
    hs, ps = stat(Z, adj, res_m)
    idx = K.sb_index(n, B, 12.0, K.rng_for(45, 2, ci))
    hb = np.array([stat(Z[i], adj, res_m)[0] for i in idx])
    lo, hi = np.quantile(hb, [0.025 / NB, 1 - 0.025 / NB], method="higher")
    lab = "shorter_than_5y" if hi < 5 else ("longer_than_5y" if lo > 5 else "uncertain")
    sv = json.loads((SAVED / name / "c05main.json").read_text(encoding="utf-8"))
    dp = float(np.nanmax(np.abs(ps - np.array(sv["p_by_h"], float))))
    print(f"\n{NAME[h]} · {'전 기간 월세' if res_m == 0 else '2년 거주 후 월세'} (조정대상지역 {adj})  {time.time() - t0:.1f}초")
    print("  p(h) " + " ".join(f"{h_}:{ps[h_ - 1]:.2f}" for h_ in (1, 2, 3, 4, 5, 7, 10, 15, 20)))
    print(f"  h* {txt(hs)} (저장 {sv['h_star']}), 구간 [{txt(lo)}, {txt(hi)}] (저장 {sv['interval']}), {lab_ko[lab]} (저장 {lab_ko[sv['label']]})")
    print(f"  가상 역사 중 20년 안 미교차 비율 {np.mean(hb > L2.HMAX):.3f} (저장 {sv['boot_share_not_crossing']:.3f}), p(h) 최대 차이 {dp:.1e}")
    vals, cnt = np.unique(hb, return_counts=True)
    print("  h* 분포(상위 6): " + ", ".join(f"{txt(v)} {c}" for v, c in sorted(zip(vals, cnt), key=lambda t: -t[1])[:6]))

nw = [len(range(0, n - 1 - 12 * k)) for k in (1, 5, 10, 15, 20)]
print(f"\n보유 기간별 창 수(1·5·10·15·20년): {nw}  (걷은 뒤 {n - 1}개월, 20년 창 시작점 {nw[-1]}개 = {nw[-1] / 12:.1f}년치)")
