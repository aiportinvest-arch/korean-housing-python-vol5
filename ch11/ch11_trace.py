"""11장 실제 자료: _win 의 mode 1(전세 끼고 사기)과 mode 0·LTV 0(대출 없이 월세)을 순수 파이썬으로 다시 써서
(1) numba 원장과 185개 창 전부에서 같은 MIRR 을 내는지 확인하고 (2) 차액이 가장 컸던 창을 날짜와 함께 한 달씩 따라간다.
실행: AIPORT_ROOT=<앱 루트> PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=<임시> python ch11_trace.py"""
import math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하세요."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import q1b_ii as L

EOK = 1e8
A = dict(P0=6 * EOK, acq=L.RT_KR[1] * 2 / 3, sale=L.RT_KR[1] / 3, maint=L.MAINT[1], vac=L.VAC[1], mgmt=L.MGMT[1], htax=L.HTAX_SIMPLE)


def win_py(c, s, mode, H=120, trace=None):
    """_win(reg 0, ltv 0) 한 창. 반환 (실질 MIRR, 최대 차액/처음 낸 돈)."""
    V = A["P0"]
    B = c["jr"][s] * V if mode == 1 else 0.0
    out0 = V * (1 + A["acq"]) - B                      # 처음 낸 돈 = 집값 × (1 + 취득 쪽 거래비용) − 보증금
    pv_neg, fv_pos, C, mx = out0, 0.0, 1.0, 0.0
    for k in range(H):
        t = s + k
        V *= 1 + c["p"][t]; C *= 1 + c["cash"][t]
        f = 0.0
        if mode == 0:                                     # 월세: 총임대료 × (1 − 공실) × (1 − 관리)
            f += V * c["ry"][t] / 12 * (1 - A["vac"]) * (1 - A["mgmt"])
        f -= V * A["maint"] / 12 + V * A["htax"] / 12      # 유지·보유세(둘 다 냄)
        if mode == 1 and k % 24 == 23 and k < H - 1:       # 2년마다 보증금 다시 정하기
            Bn = c["jr"][t] * V
            if Bn < B:
                mx = max(mx, (B - Bn) / out0)
            if trace is not None:
                trace.append((t, k, V, B, Bn, (Bn - B) / out0))
            f += Bn - B; B = Bn
        if f >= 0:
            fv_pos += f / C                               # 들어온 돈은 예금 금리로 끝까지 굴린다(할인해 두었다가 끝에 C 를 곱함)
        else:
            pv_neg += -f / C                              # 나간 돈은 예금 금리로 시작 시점에 묶어 둔 것으로 본다
    term = V * (1 - A["sale"]) - B                        # 팔 때: 매각비용 빼고, 마지막 보증금 돌려줌
    if term >= 0:
        fv_pos += term / C
    else:
        pv_neg += -term / C
    m = (fv_pos * C / pv_neg) ** (1 / (H / 12)) - 1
    infl = math.exp((c["cpi"][s + H] - c["cpi"][s]) / (H / 12))
    return (1 + m) / infl - 1, mx, out0, term


df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
dates = df.index[1:]
for h, nm in (("H_CAP_APT", "수도권 아파트"), ("H_NONCAP_APT", "지방 아파트")):
    f = L.make_k1(df, h)
    c, _ = L._cols(f.X, None)
    xg, fl, dr = L.windows(c, 120, with_drop=True, mode=1)
    xb, _ = L.windows(c, 120, mode=0, ltv=0.0)
    pg = [win_py(c, s, 1) for s in range(len(xg))]
    pb = [win_py(c, s, 0)[0] for s in range(len(xb))]
    e1 = max(abs(a[0] - b) for a, b in zip(pg, xg)); e2 = max(abs(a[1] - b) for a, b in zip(pg, dr)); e3 = max(abs(a - b) for a, b in zip(pb, xb))
    print(f"=== {nm}: 파이썬 재구현 vs numba 최대 차 — 전세 MIRR {e1:.1e}, 차액 비율 {e2:.1e}, 월세 MIRR {e3:.1e}")
    s = int(np.argmax(dr))
    tr = []
    r, mx, out0, term = win_py(c, s, 1, trace=tr)
    print(f"  차액이 가장 컸던 창: {dates[s]:%Y-%m} 시작 10년, 첫 전세가율 {c['jr'][s]:.3f}")
    print(f"  처음 낸 돈 = 6억 × {1 + A['acq']:.2f} − 보증금 {c['jr'][s] * 6:.2f}억 = {out0 / EOK:.2f}억 원")
    for t, k, V, B0, Bn, rel in tr:
        print(f"    {dates[t]:%Y-%m} (보유 {k + 1:3d}개월) 집값 {V / EOK:5.2f}억, 전세가율 {c['jr'][t]:.3f}, 보증금 {B0 / EOK:5.2f} → {Bn / EOK:5.2f}억"
              f"  차 {(Bn - B0) / EOK:+.2f}억 ({rel * 100:+.0f}% of 처음 낸 돈)")
    print(f"  끝: 매각 뒤 보증금 돌려주고 남는 돈 {term / EOK:.2f}억 원, 10년 실질 MIRR {r * 100:+.2f}% (같은 창 월세 {pb[s] * 100:+.2f}%)")
    # 창별 사건을 시작 연도로 묶어 본다
    yrs = pd.Series([d.year for d in dates[:len(dr)]])
    down = pd.Series((fl & 2) > 0)
    big = pd.Series(dr > 0.25)
    tab = pd.DataFrame({"창": yrs.value_counts().sort_index(), "보증금감소": down.groupby(yrs).sum(), "25%초과": big.groupby(yrs).sum()})
    print("  시작 연도별 창 수 / 보증금 감소 창 / 차액 > 처음 낸 돈 25% 창")
    print("   " + " ".join(f"{y}:{int(a)}/{int(b)}/{int(cc)}" for y, (a, b, cc) in tab.iterrows()))
    print()
