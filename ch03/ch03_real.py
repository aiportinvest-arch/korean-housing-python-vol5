"""3장 실제 자료 — 동결 패널 kr_1bi 로 임대수익률 수준, 총수익 분해, C02 아홉 가족의 본 판정을 다시 계산한다.

본 판정은 run9b.run_task 의 main 갈래와 같다: rng_for(42, 0), B_MAIN, judge_c(d, D, 잣대, c_cal).
c_cal 은 저장된 T2cal.json 값을 읽어 쓴다(다시 구하는 것은 ch03_cal.py). B = 4,999(정정 뒤 등록값)와 1,999(정정 전)를 둘 다 돌려
bfix 결과(bfixr_1b_i_a)와 원 결과(1b_i_a)에 각각 대조한다. 환경 변수: AIPORT_ROOT, PYTHONDONTWRITEBYTECODE=1, NUMBA_CACHE_DIR.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 먼저 지정하세요."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np    # noqa: E402
import pandas as pd   # noqa: E402
import core9 as K     # noqa: E402
import core9b as KB   # noqa: E402
import q1b_i as Q     # noqa: E402

G = B9 / "results9_gcp"
df = pd.read_csv(B9 / "data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)   # run9b.panels 와 같은 읽기
M = Q.meta()["kr"]
HS = ("H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"); NM = ("수도권 아파트", "지방 아파트", "단독주택")
print(f"[패널] kr_1bi {df.index[0]:%Y-%m}~{df.index[-1]:%Y-%m}, {len(df)}개월")

# 1) 임대수익률 RY 의 평균 수준 × 배수 k (원고: 수도권 3.0·3.4·4.6 / 지방 3.9·4.3·5.7 / 단독 3.2·3.7·4.2)
for h, nm in zip(HS, NM):
    ry = df[f"RY_{h}"]; obs = ry.loc["2012-01":]
    ks = (M[h]["k_low"], 1.0, M[h]["k_high"])
    pre = ry.loc[:"2011-12"]
    print(f"  {nm:<8} 관측(2012-01~) 평균 {obs.mean() * 100:.2f}% -> 낮음·중간·높음 " + " · ".join(f"{obs.mean() * k * 100:.1f}" for k in ks)
          + f" | k = 10·90분위/중앙값 {obs.quantile(.1) / obs.median():.4f}·{obs.quantile(.9) / obs.median():.4f} (meta {ks[0]:.4f}·{ks[2]:.4f})")
    print(f"  {'':<8} 전 기간 평균 {ry.mean() * 100:.2f}% | 2012년 이전 {len(pre)}개월은 한 값 {pre.iloc[0] * 100:.2f}% "
          f"(2012~2014 평균 {ry.loc['2012-01':'2014-12'].mean() * 100:.2f}%)")

# 2) 총수익 분해 — 가격만 / 가격 + 가산분 (기하 실질 연)
cpi = np.log1p(df["CPI"].values)
def geo(x):
    return np.expm1(12 * (np.log1p(x) - cpi).mean())
print("\n[총수익 분해] 기하 실질 연 (비용 중간)")
for h, nm in zip(HS, NM):
    p = df[f"P_{h}"].values
    tots = [geo(p + Q.add_on(df, "kr", h, r, 1)) for r in range(3)]
    print(f"  {nm:<8} 가격만 {geo(p) * 100:+.2f}% | 임대 낮음·중간·높음 총수익 " + " · ".join(f"{t * 100:+.2f}" for t in tots)
          + f" | 중간에서 가격 몫 {geo(p) / tots[1]:.0%}")
print(f"  코스피 {geo(df['KR_EQ'].values) * 100:+.2f}%")

# 3) C02 아홉 가족 본 판정 — 저장 c_cal 사용
def main(f, B, cc):
    g = K.rng_for(f.q, 0)
    d = f.stat(f.X); D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    return KB.judge_c(d, D, f.yard, cc)

print("\n[C02 본 판정, B = 4,999] 칸 = 수도권 / 지방 / 단독, 단위 %p")
worst = 0.0; allc = []
for r in range(3):
    for c in range(3):
        nm = f"C02_kr_r{r}_c{c}"
        f = Q.make_c02(df, "kr", r, c)
        cc = json.loads((G / f"bfix/results9/bfixr_1b_i_a/{nm}/T2cal.json").read_text())["c_cal"]
        J = main(f, 4999, cc)
        sv = json.loads((G / f"bfix/results9/bfixr_1b_i_a/{nm}/main.json").read_text())
        worst = max(worst, max(abs(a - b) for k in ("lo", "hi") for a, b in zip(J[k], sv[k])))
        allc += J["code"]
        print(f"  임대{'LMH'[r]}·비용{'LMH'[c]} c_boot {J['c_boot']:.3f} c_cal {cc:.3f} | " +
              " | ".join(f"{J['d'][i] * 100:+5.1f} [{J['lo'][i] * 100:+5.1f}, {J['hi'][i] * 100:+4.1f}]" for i in range(3)))
print(f"  저장된 bfixr main.json 과 lo·hi 최대 차이 {worst:.2e}; 27칸 코드 종류 {sorted(set(allc))}")

f = Q.make_c02(df, "kr", 1, 1)
cc = json.loads((G / "1b_i_a/results9/main_1b_i_a/C02_kr_r1_c1/T2cal.json").read_text())["c_cal"]
J = main(f, 1999, cc)
sv = json.loads((G / "1b_i_a/results9/main_1b_i_a/C02_kr_r1_c1/main.json").read_text())
print(f"\n[정정 전 B = 1,999, 중간/중간] 수도권 [{J['lo'][0] * 100:+.1f}, {J['hi'][0] * 100:+.1f}] (저장 [{sv['lo'][0] * 100:+.1f}, {sv['hi'][0] * 100:+.1f}]), "
      f"c_boot {J['c_boot']:.3f}, c_used {J['c_used']:.3f}, 코드 같음 {J['code'] == sv['code']}")

# 4) 봉인 확인 — 1b-i-a 와 bfix 묶음의 파일 지문을 지금 파일로 다시 계산(읽기만)
import hashlib  # noqa: E402
for b in ("1b_i_a", "bfix"):
    rec = json.loads((B9 / f"prereg9/SEAL_{b}_v1.json").read_text(encoding="utf-8"))
    now = {rel: hashlib.sha256(((B9.parent / rel) if rel.startswith("book8_") else (B9 / rel)).read_bytes()).hexdigest() for rel in rec["files"]}
    bad = [k for k in rec["files"] if rec["files"][k] != now[k]]
    canon = "\n".join(f"{v}  {k}" for k, v in sorted(now.items()))
    print(f"[봉인 {b}] {rec['sealed_utc']}, 파일 {len(now)}개, 다른 파일 {bad or '없음'}, 묶음 지문 앞 16자리 "
          f"{hashlib.sha256(canon.encode()).hexdigest()[:16]} (기록 {rec['seal_sha256'][:16]})")
