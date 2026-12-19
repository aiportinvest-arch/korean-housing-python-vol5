# ch08_real.py — 8장 실제 자료(1): q1a.EVENTS 의 한국 세 사건 창에 q1a.event_stats 를 그대로 돌리고
# 저장된 descriptive.json(묶음 1a)의 C08_events 와 대조한다. 덧붙여 걷어 낸(비평활화) 지수의 같은 창 낙폭도 잰다.
import json, os, sys
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("환경 변수 AIPORT_ROOT(앱 원본 루트)를 지정하세요."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1a as Q

FZ = ROOT / "book9_realestate/data9/frozen"
kr = pd.read_csv(FZ / "kr_m.csv", index_col=0, parse_dates=True)
kh = pd.read_csv(FZ / "kr_h_long.csv", index_col=0, parse_dates=True)
saved = json.loads((ROOT / "book9_realestate/results9_gcp/1a/results9/main_1a/descriptive.json").read_text(encoding="utf-8"))["C08_events"]
src = {"kr_house_only": (kh, ["H_CAP_APT"]), "kr_m": (kr, ["H_CAP_APT", "KR_EQ", "KR_BOND"])}
NAME = {"H_CAP_APT": "수도권 아파트", "KR_EQ": "코스피", "KR_BOND": "국고채"}
print(f"kr_m {kr.index[0]:%Y-%m}..{kr.index[-1]:%Y-%m} ({len(kr)}개월), kr_h_long {kh.index[0]:%Y-%m}..{kh.index[-1]:%Y-%m} ({len(kh)}개월)")
for ev in ("KR_1997", "KR_2008", "KR_2022"):
    s, a, b = Q.EVENTS[ev]
    dfe, cols = src[s]
    z = dfe.loc[a:b]
    out = Q.event_stats(dfe, cols, a, b)
    print(f"\n{ev}: 자료 {s}, 창 {a}..{b or '끝'} ({len(z)}개월)")
    for c in cols:
        o, sv = out[c], saved[ev][c]
        same = (abs(o["maxdd"] - sv["maxdd"]) < 1e-12 and o["periods_to_trough"] == sv["periods_to_trough"]
                and o["periods_trough_to_recover"] == sv["periods_trough_to_recover"])
        w = np.cumprod(1 + z[c].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
        it = int(np.argmin(w / pk - 1)); ip = int(np.argmax(w[: it + 1] >= pk[it] - 1e-15)) if pk[it] > 1 else -1
        peak = z.index[ip].strftime("%Y-%m") if ip >= 0 else "창 시작"
        rec = o["periods_trough_to_recover"]
        print(f"  {NAME[c]:<8} 낙폭 {o['maxdd']*100:6.1f}%  창 시작→저점 {o['periods_to_trough']:>3}개월 (고점 {peak}, 저점 {z.index[it]:%Y-%m})  "
              f"저점→회복 {('창 안 미회복' if rec is None else f'{rec}개월'):>8}  저장값과 같음 {same}")

# 걷어 낸 지수로 본 같은 창(φ 는 각 계열 전체 표본에서 추정)
print("\n걷어 낸 수도권 아파트 지수의 같은 창 낙폭(명목):")
for ev, (s, a, b) in [(e, Q.EVENTS[e]) for e in ("KR_1997", "KR_2008", "KR_2022")]:
    base = kh if s == "kr_house_only" else kr
    r = base["H_CAP_APT"].values
    ds, phi = K.desmooth(r)
    sd = pd.Series(ds, index=base.index[1:])
    w = np.cumprod(1 + sd.loc[a:b].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
    print(f"  {ev}: φ̂ = {float(phi):.3f}, 원 지수 {saved[ev]['H_CAP_APT']['maxdd']*100:.1f}% → 걷어 낸 지수 {(w/pk-1).min()*100:.1f}%")
