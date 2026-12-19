# ch07_real.py — 7장 실제 자료: q1b_i.make_c06(CEFam) 을 읽기 전용으로 불러 동결 자료 kr_1bi 로 돌린다.
# (1) 60칸 점추정 d 를 다시 계산해 저장된 bfix 결과(main.json)와 대조
# (2) 부트스트랩을 B=199 로 줄여(본 판정 4,999) 표준오차 s 를 얻고, 저장된 보정 임계값 c 로 구간·라벨을 다시 만든다
# (3) 후회 가족(regret=True)의 점추정과 저장된 상한(regret.json)으로 표 7-2 를 다시 짠다
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("환경 변수 AIPORT_ROOT(앱 원본 루트)를 지정하세요."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_i as Q

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
RES = ROOT / "book9_realestate/results9_gcp"
saved = json.loads((RES / "bfix/results9/bfix_1b_i_a/C06_kr/main.json").read_text(encoding="utf-8"))
f = Q.make_c06(df, "kr")
print(f"자료 {df.index[0]:%Y-%m}..{df.index[-1]:%Y-%m} ({len(df)}개월), 가족 {f.name}, 칸 {len(f.cells)}개, 덩어리 L={f.L}")
ph = K.phi_hat(df["P_H_CAP_APT"].values)
print(f"수도권 아파트 관측 지수 1차 자기상관 φ̂ = {ph:.3f}")

d = np.asarray(f.stat(f.X))
dif = np.max(np.abs(d - np.array(saved["d"])))
print(f"(1) 점추정 재계산 vs 저장값 최대 차이 = {dif:.2e}")

t0 = time.time(); B = 199
g = K.rng_for(f.q, 0)
D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)]))
s = D.std(0, ddof=1); s_saved = np.array(saved["s"])
c = saved["c_used"]
J = K.judge9(d, D, f.yard)
print(f"(2) B={B} 부트스트랩 {time.time() - t0:.1f}초. s 비율(재계산/저장) 중앙 {np.median(s / s_saved):.3f}, 범위 {np.min(s / s_saved):.3f}~{np.max(s / s_saved):.3f}")
print(f"    저장된 c: c_boot {saved['c_boot']:.3f}, c_cal {saved['c_cal']:.3f}, 사용 {c:.3f} / 이번 B={B} c_boot {J['c']:.3f}")
print("    γ    w     d(%p)   구간(저장 c × 새 s)      저장 구간               라벨(새)")
for gg in ("1.0", "2.0", "4.0", "6.5"):
    for w in ("0.05", "0.2"):
        i = f.cells.index(f"g{gg}-w{w}")
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        lab = "개선" if lo >= f.yard[i] else "악화" if hi <= -f.yard[i] else "불확실"
        print(f"    {gg:<4} {float(w)*100:>3.0f}%  {d[i]*100:+.2f}   [{lo*100:+.2f}, {hi*100:+.2f}]           "
              f"[{saved['lo'][i]*100:+.2f}, {saved['hi'][i]*100:+.2f}]   {lab}")
codes = {}
for k in J["code"]:
    codes[k] = codes.get(k, 0) + 1
print(f"    B={B} 자체 c 로 본 60칸 코드: {codes} / 저장 코드: {set(saved['code'])}")

fr = Q.make_c06(df, "kr", regret=True)
r = np.asarray(fr.stat(fr.X))
rs = json.loads((RES / "bfix/results9/bfix_1b_i_a/C06r_kr/regret.json").read_text(encoding="utf-8"))
print(f"(3) 후회 가족 {len(fr.cells)}칸, 점추정 재계산 vs 저장 최대 차이 {np.max(np.abs(r - np.array(rs['regret']))):.2e}")
print(f"    저장 c_up = {rs['c_up']:.3f}, 포함률 {rs['coverage']['cover_rate']:.3f} (γ 구간별 {rs['coverage']['cover_rate_by_gamma']}), 게재 가능 {rs['verdict_valid']}")
print("    표 7-2 다시 짜기: 후회 점추정 / 상한 U (연 %p)")
print("    γ     " + "".join(f"{w:>14}" for w in ("0%", "5%", "10%", "15%", "20%")))
for gg in ("1.0", "2.0", "4.0", "6.5"):
    row = []
    for w in ("0.0", "0.05", "0.1", "0.15", "0.2"):
        i = fr.cells.index(f"g{gg}-w{w}")
        row.append(f"{r[i]*100:5.2f}/{rs['upper'][i]*100:5.2f}")
    print(f"    {gg:<5}" + "".join(f"{x:>14}" for x in row))
U = np.array(rs["upper"])
print(f"    상한 < 잣대 0.25%p 인 칸: {int((U < 0.0025).sum())}/75, 상한 최솟값 {U.min()*100:.2f}%p")
