# ch09_real.py — 9장 실제 자료: q1b_ib.make_c09(HHFam) 아홉 가구를 동결 자료 kr_1bi 로 돌린다.
# (1) 가구마다 15칸 점추정 d 를 다시 계산해 저장된 bfix 결과와 대조, 하한(순자산 1%)에 닿은 창 수(floor_count)
# (2) 부트스트랩 B=199(본 판정 4,999)로 s 를 얻고 저장된 보정 임계값 c 로 위험회피 4 의 구간을 다시 만든다 → 표 9-1
# (3) 점추정이 플러스인 칸(표 9-2)과, 아홉 가구 전체 135칸의 부호
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("환경 변수 AIPORT_ROOT(앱 원본 루트)를 지정하세요."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_ib as QB

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
BF = ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_b"
MN = ROOT / "book9_realestate/results9_gcp/1b_ib_ii/results9/main_1b_i_b"
pos, allsign, t0 = [], [], time.time()
print("집  LTV  V/D/F            |d−저장| 최대  하한 창(저장)  c 사용  γ=4: 5% / 10% / 20%  [구간: 저장 c × B=199 s]")
for hs in QB.HS:
    for ltv in QB.LTV:
        f = QB.make_c09(df, "kr", hs, ltv)
        tag = f"C09_kr_h{int(hs*100)}_l{int(ltv*100)}"
        sv = json.loads((BF / tag / "main.json").read_text(encoding="utf-8"))
        fl_saved = json.loads((MN / tag / "main.json").read_text(encoding="utf-8")).get("nw_floor_windows")
        d = np.asarray(f.stat(f.X))
        D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), 199, f.L, K.rng_for(f.q, 0))]))
        s = D.std(0, ddof=1); c = sv["c_used"]
        cells = []
        for w in QB.W3:
            i = f.cells.index(f"g4.0-w{w}")
            cells.append(f"{d[i]*100:+.2f}[{(d[i]-c*s[i])*100:+.2f},{(d[i]+c*s[i])*100:+.2f}]")
        print(f"{hs:.0%} {ltv:>3.0%}  {f.V:.2f}/{f.D:.2f}/{f.F:.2f}   {np.max(np.abs(d-np.array(sv['d']))):.1e}       "
              f"{f.floor_count()}({fl_saved})        {c:.3f}  " + " ".join(cells))
        lab = [("개선" if d[i] - c * s[i] >= 0.0025 else "악화" if d[i] + c * s[i] <= -0.0025 else "불확실") for i in range(15)]
        assert set(sv["code"]) == {"uncertain_zero_in"} and set(lab) == {"불확실"}
        for i, cname in enumerate(f.cells):
            allsign.append(np.sign(d[i]))
            if d[i] > 0:
                pos.append((hs, ltv, cname, d[i]))
print(f"\n아홉 가구 × 15칸 = {len(allsign)}칸 모두 '불확실'(저장 코드와 재계산 라벨 모두). 계산 {time.time()-t0:.1f}초")
print(f"점추정 플러스 칸 {len(pos)}개 (표 9-2):")
for hs, ltv, cname, v in pos:
    print(f"  집 {hs:.0%}·LTV {ltv:.0%}  {cname}  {v*100:+.3f}%p")
f = QB.make_c09(df, "kr", 0.7, 0.6)
print(f"집 70%·LTV 60%: 집 시세 V = {f.V:.2f}, 금융 F = {f.F:.2f} → 계좌 부동산 10% 를 더한 노출 {f.V + 0.1 * f.F:.3f} (= {(f.V + 0.1 * f.F)*100:.1f}%)")
Hd, phi = K.desmooth(f.X[:, 3])
r6040 = 0.6 * f.X[1:, 0] + 0.4 * f.X[1:, 1]
print(f"참고: 걷어 낸 수도권 아파트(φ̂ {float(phi):.3f}) 월 수익과 60/40 월 수익의 상관 = {np.corrcoef(Hd, r6040)[0, 1]:+.3f}")
