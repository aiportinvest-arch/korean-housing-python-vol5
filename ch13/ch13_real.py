"""13장 실제 자료 — 엔진 q1a.make_k3 · core9.Family 를 읽기 전용으로 불러 동결 자료 kr_m.csv 로 K3 를 다시 계산하고
저장된 결과(results9_gcp/1a/.../main_1a/K3, descriptive.json)와 대조한다. 귀무 시험은 R·B 를 줄여 돌린다(원 실행 R 500·B 999)."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하고 다시 실행하십시오."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"]); B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd  # noqa: E402
import core9 as K                 # noqa: E402
import q1a as Q                   # noqa: E402

kr = pd.read_csv(B9 / "data9" / "frozen" / "kr_m.csv", index_col=0, parse_dates=True)
cols = ["H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
H = kr[cols]
print(f"표본 {H.index[0]:%Y-%m} ~ {H.index[-1]:%Y-%m}, {len(H)}개월")

# ---- 1. 본 판정(등록된 q 63, B 1,999, 블록 평균 12개월)
F = Q.make_k3(63, 1, H.values)
J = F.main(B=K.B_MAIN)
res = B9 / "results9_gcp" / "1a" / "results9" / "main_1a"
S = json.loads((res / "K3" / "main.json").read_text(encoding="utf-8"))
print("\n[1] K3 본 판정 (B 1,999)")
print(f"  d = {J['d'][0]:.6f}  구간 [{J['lo'][0]:.4f}, {J['hi'][0]:.4f}]  c = {J['c']:.4f}  판정 {J['code'][0]}")
print(f"  저장값 d = {S['d'][0]:.6f}  구간 [{S['lo'][0]:.4f}, {S['hi'][0]:.4f}]  판정 {S['code'][0]}"
      f"  → 차이 {abs(J['d'][0] - S['d'][0]):.1e} / {abs(J['lo'][0] - S['lo'][0]):.1e}")

# ---- 2. 서술: 걷어 낸 변동성·상관·하락기·이음매 전후 (run9.describe 와 같은 식)
Hd = pd.DataFrame(K.desmooth(H.values.T)[0].T, index=H.index[1:], columns=cols)
vol = Hd.std() * np.sqrt(12); ew = Hd.mean(1).std() * np.sqrt(12)
print("\n[2] 걷어 낸 연 변동성:", ", ".join(f"{c} {v:.2%}" for c, v in vol.items()))
print(f"  같은 비중 {ew:.2%}, 상관 1 가정(평균) {vol.mean():.2%}")
print(f"  감소: 실제 {1 - ew / vol.iloc[0]:.1%}, 상관 1 가정 {1 - vol.mean() / vol.iloc[0]:.1%}, "
      f"순수 분산 몫 {(vol.mean() - ew) / vol.iloc[0]:.1%}p")
down = (1 + H["H_CAP_APT"]).rolling(12).apply(np.prod, raw=True).reindex(Hd.index) < 1
D = json.loads((res / "descriptive.json").read_text(encoding="utf-8"))["K3_desc"]
for nm, M, Ms in (("전 기간", Hd.corr().values, D["corr_full"]), (f"하락기 {int(down.sum())}개월", Hd[down].corr().values, D["corr_down"])):
    iu = np.triu_indices(3, 1)
    print(f"  상관 {nm}: {np.round(M[iu], 3)}  저장값 {np.round(np.array(Ms)[iu], 3)}")
for nm, part in (("이음매 전(~2003-10)", Hd.loc[:"2003-10"]), ("이음매 뒤(2003-11~)", Hd.loc["2003-11":])):
    print(f"  {nm} {len(part)}개월: 감소 {1 - part.mean(1).std() / part['H_CAP_APT'].std():.1%}")

# ---- 3. 생성기 손잡이 k 와 긴 경로 모집단 점검(저장된 θ 로)
print("\n[3] 경계 세계: 저장된 θ(k) 에서 긴 경로 두 개(120만 개월)로 모집단 d")
for kind in ("T0_0", "T1p_0", "T1m_0"):
    T = json.loads((res / "K3" / f"{kind}.json").read_text(encoding="utf-8"))
    pop, chk = F.pop_check(T["theta"])
    print(f"  {kind}: k = {T['theta']['k']:.4f}  모집단 d = {pop[0]:+.5f} (목표 {T['target']:+.2f})  "
          f"두 경로 차/잣대 {chk['two_path_maxdiff_over_yard']:.4f} (저장 {T['pop_check']['two_path_maxdiff_over_yard']:.4f})"
          f"  저장 사건 {T['events']}/{T['R']}")

# ---- 4. 줄인 귀무 시험 한 번(T1p: 모집단 감소가 딱 +10% 인 세계)
T = json.loads((res / "K3" / "T1p_0.json").read_text(encoding="utf-8"))
pop, _ = F.pop_check(T["theta"])
R, B = 60, 199
out = F.null_run(T["theta"], pop, R=R, B=B, tag=200, cell=0)
print(f"\n[4] 줄인 귀무 시험 T1p (R {R}, B {B}; 원 실행 R 500, B 999)")
print(f"  모집단 |d| ≤ 잣대인데 '입증' 라벨이 붙은 세계 {out['events']}/{R} = {out['rate']:.1%}, CP95 [{out['cp95'][0]:.3f}, {out['cp95'][1]:.3f}]")
print(f"  원 실행 저장값: {T['events']}/{T['R']} = {T['rate']:.1%}")
