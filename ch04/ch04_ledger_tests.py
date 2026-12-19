"""4장: 원장 커널 q1b_ii.windows/_win 을 닫힌 해가 있는 경로에 넣어 손계산과 맞는지 본다(run9c.py tests() 272~305행의 점검을
값을 찍어 보이도록 옮김). 원 엔진은 읽기 전용으로 import 만 한다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch04_ledger_tests.py"""
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book9_realestate" / "engine9"))
import numpy as np
import q1b_ii as L

n = 300; z = np.zeros(n)
base = dict(acq_rt=0, sale_rt=0, maint=0, htax=0, vac=0, mgmt=0)
cols = {"p": z.copy(), "ry": z.copy(), "cash": z.copy(), "cpi": np.zeros(n + 1), "rate": z.copy(), "jr": z.copy()}


def show(name, got, want):
    print(f"{name:34s} 원장 {got:+.10f}  손계산 {want:+.10f}  차이 {abs(got - want):.1e}")


# ① 아무것도 변하지 않으면 MIRR 0, 창 수 = n − H
x = L.windows(cols, **base)[0]
print(f"창 수 {len(x)} (n {n} − H 120), 최대 |MIRR| {np.abs(x).max():.1e}")
# ② 매달 0.4% 성장, 비용 0 → (1.004)^12 − 1
g = 0.004; c2 = dict(cols, p=np.full(n, g))
show("② 일정 성장", L.windows(c2, **base)[0][0], (1 + g) ** 12 - 1)
# ③ 금리 거의 0, LTV 60% → 원금 상환이 추가 납입으로 들어감
c3 = dict(c2, rate=np.full(n, 1e-9))
VT = (1 + g) ** 120; DT = 0.6 * (1 - 120 / 360)
show("③ 금리 0, LTV 60%", L.windows(c3, ltv=0.6, **base)[0][0], ((VT - DT) / (0.4 + 0.6 * 120 / 360)) ** 0.1 - 1)
# ④ 거래비용만: 살 때 2%, 팔 때 1%
show("④ 거래비용 1회", L.windows(cols, acq_rt=0.02, sale_rt=0.01, maint=0, htax=0, vac=0, mgmt=0)[0][0], (0.99 / 1.02) ** 0.1 - 1)
# ⑤ 보증금은 수익이 아님(전세 끼고 사기 mode 1, 가격·전세가율 불변)
c4 = dict(cols, jr=np.full(n, 0.6))
print(f"{'⑤ 보증금 불변 → MIRR':34s} {np.abs(L.windows(c4, mode=1, **base)[0]).max():.1e}")
# ⑥ 대출 1회 원리금: 1억, 연 4%, 30년
i = 4.0 / 1200; pmt = 1e8 * i / (1 - (1 + i) ** -360)
print(f"⑥ 1억·연 4%·30년 첫 달 원리금 {pmt:,.0f}원, 그중 원금 {pmt - 1e8 * i:,.0f}원")
# ⑦ 1주택 취득세율(본세)과 보유세(재산세 + 종부세) 한 해 몫
for P in (6e8, 7.5e8, 12e8, 20e8):
    ht = L._hold_tax(P, P, 1, L.PUB_RATIO, L.FMV_PROP_1, L.FMV_PROP_N, L.FMV_CPT, L.CPT_DED_1, L.CPT_DED_N,
                     L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT)
    print(f"⑦ {P / 1e8:4.1f}억: 취득세율 {100 * L._acq1(P):.2f}%, 연 보유세(v1 조문) {ht:,.0f}원 = 가격의 {100 * ht / P:.3f}%")
# ⑧ 같은 가격 경로에서 대출 비율만 바꿀 때(임대 3%, 예금 연 2.4%, 금리 연 4%) — 레버리지 방향
c5 = dict(c2, ry=np.full(n, 0.03), cash=np.full(n, 0.002), rate=np.full(n, 4.0))
for gg in (0.001, 0.004):
    c6 = dict(c5, p=np.full(n, gg))
    row = [L.windows(c6, ltv=l)[0][0] for l in (0.0, 0.4, 0.7)]
    print(f"⑧ 월 성장 {100 * gg:.1f}%: LTV 0/40/70% MIRR " + " / ".join(f"{100 * v:+.2f}%" for v in row))
print("모든 점검 끝")
