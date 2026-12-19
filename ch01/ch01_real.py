"""1장 실제 엔진 — core9(봉인 판정기)를 읽기 전용으로 불러 시드 대역과 C01 본 판정을 실제 동결 자료로 다시 돌린다.

실행 전 환경 변수: AIPORT_ROOT(앱 루트), PYTHONDONTWRITEBYTECODE=1, NUMBA_CACHE_DIR(임시 폴더).
엔진 폴더에는 아무것도 쓰지 않는다. 저장된 결과(results9_gcp/1a/.../C01_kr/main.json)와 숫자를 대조한다.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 먼저 지정하세요."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))

import hashlib       # noqa: E402
import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402
import core9 as K    # noqa: E402  (core8 은 core9 가 스스로 불러온다)
import q1a as Q      # noqa: E402

print("상수: BASE_SEED", K.BASE_SEED, "| B_MAIN", K.B_MAIN, "| B_NULL", K.B_NULL, "| R_NULL", K.R_NULL, "| LONG", K.LONG)
print("상수: PHI_CAP", K.PHI_CAP, "| R_FLOOR", K.R_FLOOR, "| SEED_NULL", K.SEED_NULL, "| SEED_LONG", K.SEED_LONG)

# 1) 시드 대역: 같은 질문 번호 q=41 이라도 표본 s 가 다르면 서로 다른 난수열
print("\n[시드] rng_for(q, s, world, rep) 의 첫 난수 세 개")
for lab, args in (("본 판정 s=0", (41, 0)), ("귀무 T0 칸0 (1000+100)", (41, 1100, 0, 0)),
                  ("보정 c_cal (2000)", (41, 2000, 0, 0)), ("검증 (3000)", (41, 3000, 0, 0)), ("긴 경로 (9000)", (41, 9000))):
    print(f"  {lab:<24}", np.round(K.rng_for(*args).random(3), 6).tolist())
print("  같은 인자로 다시 부르면 같은 값:", np.allclose(K.rng_for(41, 0).random(3), K.rng_for(41, 0).random(3)))

# 2) 정상 부트스트랩 지수의 성질(307개월, L=12)
idx = K.sb_index(307, 1999, 12.0, K.rng_for(41, 0))
cont = (np.diff(idx, axis=1) == 1) | ((idx[:, :-1] == 306) & (idx[:, 1:] == 0))
print(f"\n[sb_index] 모양 {idx.shape}, 이어지는 달 비율 {cont.mean():.4f} (기대 1 - 1/12 = {1 - 1 / 12:.4f} 근처)")

# 3) C01 본 판정 재현 — run9.families_1a 의 한 줄과 같은 인자
kr = pd.read_csv(B9 / "data9" / "frozen" / "kr_m.csv", index_col=0, parse_dates=True)   # data9.load 와 같은 읽기
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI", "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
print(f"\n[C01_kr] 표본 {kr.index[0]:%Y-%m} ~ {kr.index[-1]:%Y-%m}, {len(kr)}개월, 칸 {len(f.cells)}개, 잣대 {f.yard[0]}")
J = f.main(B=K.B_MAIN, s=0)
saved = json.loads((B9 / "results9_gcp/1a/results9/main_1a/C01_kr/main.json").read_text(encoding="utf-8"))
names = [f"{h}-{a}" for h in ("수도권", "지방", "단독") for a in ("코스피", "국고채", "예금")]
for i, nm in enumerate(names):
    print(f"  {nm:<10} d {J['d'][i] * 100:+6.2f}  [{J['lo'][i] * 100:+6.2f}, {J['hi'][i] * 100:+6.2f}]  {J['code'][i]}")
print(f"  가족 임계값 c = {J['c']:.4f}  (저장값 {saved['c']:.4f})")
dif = max(abs(a - b) for k in ("d", "s", "lo", "hi") for a, b in zip(J[k], saved[k]))
print(f"  저장된 main.json 과 d·s·lo·hi 최대 차이 {dif:.2e}, 코드 일치 {J['code'] == saved['code']}")

# 4) 봉인 확인 — seal9.verify 와 같은 일을 읽기만 하며 한다: 봉인 기록의 파일 지문을 지금 파일로 다시 계산
rec = json.loads((B9 / "prereg9/SEAL_1a_v1.json").read_text(encoding="utf-8"))
now = {}
for rel in rec["files"]:
    p = B9.parent / rel if rel.startswith("book8_") else B9 / rel        # seal9._path 와 같은 규칙
    now[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
bad = [k for k in rec["files"] if rec["files"][k] != now[k]]
canon = "\n".join(f"{v}  {k}" for k, v in sorted(now.items()))
print(f"\n[봉인 1a] 기록 시각 {rec['sealed_utc']}, 파일 {len(rec['files'])}개, 지문이 다른 파일 {bad or '없음'}")
print(f"  묶음 지문 다시 계산 {hashlib.sha256(canon.encode()).hexdigest()[:16]}… / 기록 {rec['seal_sha256'][:16]}…")
