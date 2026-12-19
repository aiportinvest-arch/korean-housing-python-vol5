"""2장 실제 자료 — 동결 패널 kr_m(2001-01~2026-07)로 서술 통계, 10년 창, C01 본 판정과 블록 길이 감도를 다시 계산한다.

엔진(core9, q1a)은 읽기 전용으로 불러온다. 저장된 결과(1a main.json, descriptive.json)와 대조한다.
환경 변수: AIPORT_ROOT, PYTHONDONTWRITEBYTECODE=1, NUMBA_CACHE_DIR.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 먼저 지정하세요."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402
import core9 as K    # noqa: E402
import q1a as Q      # noqa: E402

RES = B9 / "results9_gcp/1a/results9/main_1a"
kr = pd.read_csv(B9 / "data9/frozen/kr_m.csv", index_col=0, parse_dates=True)
NM = {"H_CAP_APT": "수도권 아파트", "H_NONCAP_APT": "지방 아파트", "H_DETACHED": "단독주택", "KR_EQ": "코스피", "KR_BOND": "국고채", "CASH": "예금"}

# 1) 전체 기간 연 기하 실질 수익(원고 2.1절: 2.3 / 1.0 / -0.7 / 9.5 / 2.2 / 0.6)
lr = np.log1p(kr[list(NM)]).sub(np.log1p(kr["CPI"]), axis=0)
full = np.expm1(12 * lr.mean())
print(f"[전체 기간] {kr.index[0]:%Y-%m}~{kr.index[-1]:%Y-%m}, {len(kr)}개월, 연 물가 {np.expm1(12 * np.log1p(kr['CPI']).mean()) * 100:.2f}%")
print("  " + " / ".join(f"{NM[c]} {full[c] * 100:+.2f}%" for c in NM))

# 2) 10년 창(run9.describe 의 계산과 같음) — descriptive.json 과 대조
desc = json.loads((RES / "descriptive.json").read_text(encoding="utf-8"))["C01_windows"]["kr_10y"]
roll = np.expm1(lr.rolling(120).mean().dropna() * 12)
print(f"\n[10년 창] 창 수 {len(roll)}, 첫 창 끝 {roll.index[0]:%Y-%m}, 마지막 창 끝 {roll.index[-1]:%Y-%m}")
for c in NM:
    r = roll[c]
    print(f"  {NM[c]:<8} 손실 창 {np.mean(r < 0) * 100:5.1f}% (저장 {desc[c]['neg_share'] * 100:5.1f}%)  10/50/90분위 "
          f"{r.quantile(.1) * 100:+.1f} / {r.median() * 100:+.1f} / {r.quantile(.9) * 100:+.1f}")

# 3) C01 본 판정(B = 1,999) — 저장값과 대조, 칸 하나 구간과 비교
f = Q.make_c01("C01_kr", 41, 1, kr[["KR_EQ", "KR_BOND", "CASH", "CPI", "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]].values, 3, 3, 12, 12.0)
J = f.main(B=K.B_MAIN, s=0)
sv = json.loads((RES / "C01_kr/main.json").read_text(encoding="utf-8"))
print(f"\n[C01 본 판정] c = {J['c']:.4f} (저장 {sv['c']:.4f}), 코드 일치 {J['code'] == sv['code']}")
d, s = np.array(J["d"]), np.array(J["s"])
print("  칸            d      s     가족 구간(c)        칸 하나 구간(1.96)")
for i, (h, a) in enumerate([(h, a) for h in ("수도권", "지방", "단독") for a in ("코스피", "국고채", "예금")]):
    print(f"  {h}-{a:<4} {d[i] * 100:+6.2f} {s[i] * 100:5.2f}  [{J['lo'][i] * 100:+6.1f}, {J['hi'][i] * 100:+5.1f}]   "
          f"[{(d[i] - 1.96 * s[i]) * 100:+6.1f}, {(d[i] + 1.96 * s[i]) * 100:+5.1f}]")
i = 8
print(f"  단독-예금: 위끝 {J['hi'][i] * 100:+.2f} > 잣대 -0.50 -> {J['code'][i]}; |d| - c*s = {(abs(d[i]) - J['c'] * s[i]) * 100:+.2f}%p (잣대 0.50 필요)")

# 4) 블록 길이 감도(PREREG: 6·24개월, 라벨 변화만 본다)
for Lb in (6.0, 24.0):
    f.L = Lb
    Jb = f.main(B=K.B_MAIN, s=0)
    ch = [k for k in range(9) if Jb["code"][k] != J["code"][k]]
    print(f"[블록 감도 L={Lb:.0f}] c = {Jb['c']:.3f}, 수도권-코스피 [{Jb['lo'][0] * 100:+.1f}, {Jb['hi'][0] * 100:+.1f}], 코드가 바뀐 칸 {ch}")
f.L = 12.0

# 5) 사이트 칸(cells.json 표 2-1)과 대조 — 원고 표 글자를 쪼갠 값이 엔진 값을 소수 한 자리로 반올림한 것과 같은가
cells = json.loads((B9.parent / "book9_web/data_housinglab/cells.json").read_text(encoding="utf-8"))["cells"]
t21 = [c for c in cells if c["ed"] == "ko" and c["table"] == "2-1"]
bad = []
for c in t21:
    i = 3 * (int(c["id"].split("-r")[1].split("c")[0]) - 1) + int(c["id"].split("c")[-1]) - 1
    eng = [round(v * 100, 1) for v in (J["d"][i], J["lo"][i], J["hi"][i])]
    if eng != [c["point"], c["lo"], c["hi"]]:
        bad.append((c["id"], [c["point"], c["lo"], c["hi"]], eng, round(J["d"][i] * 100, 4)))
print(f"\n[사이트 표 2-1] 칸 {len(t21)}개, 엔진 값(소수 한 자리)과 다른 칸 {len(bad)}개")
for b in bad:
    print("  ", b)
