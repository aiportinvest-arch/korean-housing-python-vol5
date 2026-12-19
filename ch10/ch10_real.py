"""10장 실제 자료: q1b_ib.IlliqFam(C10)을 읽기 전용으로 불러 동결 패널 kr_1bi 로 돌리고 저장된 결과와 대조한다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch10_real.py
본 판정의 부트스트랩 B 는 4,999. 인자 없이 돌리면 B=399 로 줄여 돌린다(구간·상한이 조금 다르다). 인자 4999 를 주면 저장 값과 같아진다."""
import json, os, sys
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

FROZ = ROOT / "book9_realestate" / "data9" / "frozen"
SAVED = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_i_b"
B_SMALL = int(sys.argv[1]) if len(sys.argv) > 1 else 399

df = pd.read_csv(FROZ / "kr_1bi.csv", index_col=0, parse_dates=True)
print(f"kr_1bi: {len(df)}개월 {df.index[0]:%Y-%m} ~ {df.index[-1]:%Y-%m}")
f = QB.make_c10(df, "kr")
print("가족", f.name, "질문 번호 q =", f.q, "칸", f.cells, "잣대", f.yard[0], "블록 길이 L =", f.L)
phi = K.phi_hat(f.X[:, 3])
print(f"관측 지수 1차 자기상관 φ = {phi:.3f} (비평활화에 그대로 씀)")

# 1) 점추정: CE(즉시) − CE(마찰), %p
d = f.stat(f.X)
saved = json.loads((SAVED / "C10_kr" / "main.json").read_text(encoding="utf-8"))
print("\n[1] 점추정 d (연 %p) — 다시 계산 vs 저장(main.json)")
for c, a, b in zip(f.cells, d, saved["d"]):
    print(f"  {c:8s} {a * 100:+.5f}  {b * 100:+.5f}  차 {abs(a - b):.1e}")

# 2) 마찰 사건 수(12개 시작 달 합, 안 1 = 지연 6·할인 0)
ev_kr = f.friction_events()
dfu = pd.read_csv(FROZ / "us_1bi.csv", index_col=0, parse_dates=True)
ev_us = QB.make_c10(dfu, "us").friction_events()
fin = json.loads((SAVED / "C10_kr" / "c10final.json").read_text(encoding="utf-8"))
print(f"\n[2] 마찰 사건: 한국 {ev_kr}번(저장 {fin['friction_events_sample']}), 미국 {ev_us}번")

# 3) 줄인 부트스트랩(B=399)으로 동시 구간과 한쪽 상한
g = K.rng_for(f.q, 0)
D = f.stat(f.X[K.sb_index(len(f.X), B_SMALL, f.L, g)])
J = K.judge9(d, D, f.yard)
_, U, c_up = Q.regret_bound(f, B=B_SMALL)
print(f"\n[3] B={B_SMALL}: 동시 임계값 c = {J['c']:.3f} (저장 B=4999: {saved['c']:.3f}), 상한 c_up = {c_up:.3f} (저장 {saved['c_up']:.3f})")
print(f"  칸       구간(B={B_SMALL})            구간(저장)             상한(B={B_SMALL}) 상한(저장)  라벨")
for i, c in enumerate(f.cells):
    print(f"  {c:8s} [{J['lo'][i]*100:+.3f}, {J['hi'][i]*100:+.3f}]   [{saved['lo'][i]*100:+.3f}, {saved['hi'][i]*100:+.3f}]"
          f"   {U[i]*100:.4f}     {saved['upper'][i]*100:.4f}    {J['code'][i]}")
print(f"  상한 최댓값 / 잣대 = {max(saved['upper']) / f.yard[0]:.3f} (저장 값 기준)")

# 4) '손실 작음' 게시 게이트: 포함률 두 개가 모두 95% 이상이어야 열린다
c0 = json.loads((SAVED / "C10_kr" / "cov0.json").read_text(encoding="utf-8"))
cs = json.loads((SAVED / "C10_kr" / "covstar.json").read_text(encoding="utf-8"))
gate = ev_kr > 0 and c0["cover_rate"] >= 0.95 and cs["cover_rate"] >= 0.95
print(f"\n[4] 포함률 θ=0: {c0['cover_rate']:.3f} (R={c0['R']}), x*={cs['theta']['x']:.4f}: {cs['cover_rate']:.3f}"
      f" → 게이트 {'열림' if gate else '닫힘'} (저장 gate_open={fin['gate_open']})")
print(f"  x* 세계의 모집단 손실(연 %p): {[round(p * 100, 4) for p in cs['pop']]}")
print(f"  x* 세계에서 '작다'를 잘못 낼 뻔한 세계: {cs['false_small_events']}/{cs['R']}")
