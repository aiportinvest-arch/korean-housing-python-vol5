"""4장 실제 자료: q1b_ii 원장 커널(_win)을 읽기 전용으로 불러 동결 패널 kr_1bii 로 C03(대출 6칸)을 다시 계산한다.
① 창 수·평균·표준편차·위험당 수익(표 4-2) ② 점추정 d ③ 같은 시드로 B=399(처음 실행)와 B=999(bfix 정정) 판정을 각각 다시 돌려
   저장된 main.json(원 실행·bfix 실행)과 임계값 c·구간·라벨을 대조 ④ φ̂ 고정 감도에 본 가족 임계값 하한을 적용한 라벨.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch04_real.py"""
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
import core9b as KB
import q1b_ii as L

R9 = ROOT / "book9_realestate"
ORIG = R9 / "results9_gcp" / "1b_ib_ii" / "results9" / "main_1b_ii"
BFIX = R9 / "results9_gcp" / "bfix" / "results9" / "bfixr_1b_ii"
df = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"kr_1bii: {len(df)}개월 {df.index[0]:%Y-%m} ~ {df.index[-1]:%Y-%m}")

f = L.make_c03(df)                                    # 수도권 아파트, 중간 비용, φ 세계별 재추정
cols, sp = L._cols(f.X, f.phi)
print(f"비평활화 뒤 길이 {len(cols['p'])}개월, 가산금리 열 = {sp}, 10년 창 수 = {len(range(0, len(cols['p']) - 120))}")

# ① 표 4-2: 칸별 실질 MIRR 평균·표준편차(연 %)와 위험당 수익
print("\n칸            평균    표준편차  평균/표준편차  하위10%   깡통 창")
rows = [("대출 없음", f.base)] + f.cases
ratio = {}
for nm, kw in rows:
    x, fl = L.windows(cols, 120, **kw)
    ratio[nm] = L._ratio(x)
    print(f"{nm:12s} {100 * x.mean():+6.2f}   {100 * x.std(ddof=1):5.2f}     {ratio[nm]:+6.3f}      {100 * np.quantile(x, .1):+5.2f}   {int((fl & 1).sum())}")

# ② 점추정 d = 칸 위험당 수익 − 대출 없음 위험당 수익
d = f.stat(f.X)
saved_o = json.loads((ORIG / "C03_H_CAP_APT" / "main.json").read_text(encoding="utf-8"))
saved_b = json.loads((BFIX / "C03_H_CAP_APT" / "main.json").read_text(encoding="utf-8"))
c_cal = saved_b["c_cal"]
print("\n점추정 d  :", np.round(d, 4).tolist())
print("저장된 d  :", np.round(saved_b["d"], 4).tolist(), " 최대 차이", float(np.max(np.abs(d - np.array(saved_b["d"])))))
print(f"보정 임계값 c_cal(저장값, 가족 최불리 세계 500개) = {c_cal:.4f}")

# ③ 같은 시드(rng_for(43, 0))로 B 를 바꿔 본 판정
short = {"uncertain_below_yard": "잣대미달", "uncertain_zero_in": "0포함", "worsen": "악화", "improve": "개선"}
for B, saved, tag in ((399, saved_o, "처음 실행(B_MAIN 1999 // 5)"), (999, saved_b, "bfix(B9_BMAIN=4999 → 4999 // 5)")):
    t0 = time.time()
    g = K.rng_for(f.q, 0)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    J = KB.judge_c(d, D, f.yard, c_cal)
    print(f"\nB = {B}  [{tag}]  {time.time() - t0:.1f}초")
    print(f"  c_boot = {J['c_boot']:.4f} (저장 {saved['c_boot']:.4f}),  c_used = {J['c_used']:.4f}")
    for i, nm in enumerate(f.cells):
        print(f"  {nm:10s} d {d[i]:+.3f}  s {J['s'][i]:.3f}  [{J['lo'][i]:+.3f}, {J['hi'][i]:+.3f}]  {short[J['code'][i]]:4s} (저장 {short[saved['code'][i]]})")

# ④ φ̂ 고정 감도: d 는 같고 가상 역사에서 φ 를 다시 추정하지 않는다
fs = L.make_c03(df); fs.phi = K.phi_hat(df["P_H_CAP_APT"].values)
ds = fs.stat(fs.X)
Ds = fs.stat(fs.X[K.sb_index(len(fs.X), 999, fs.L, K.rng_for(fs.q, 0))])
Js = KB.judge_c(ds, Ds, fs.yard, 0.0)
c_main = float(saved_b["c_used"])
lab_floor = ["악화" if abs(ds[i]) - c_main * Js["s"][i] >= fs.yard[i] else "불확실" for i in range(6)]
print(f"\nφ̂ 고정 감도(φ = {fs.phi:.4f}): d 최대 차이(본 가족 대비) {float(np.max(np.abs(ds - d))):.1e}")
print(f"  감도 자체 c_boot = {Js['c_boot']:.4f}: 라벨", [short[c] for c in Js["code"]])
print(f"  본 가족 c = {c_main:.4f} 를 하한으로: 라벨", lab_floor)
print("  칸 순서:", fs.cells)
