"""14장 분해 — q1b_ii2._win2(무대출 월세 원장, 세제 v2)를 순수 파이썬으로 옮기고 세금을 하나씩 켜고 꺼서
지방 아파트 12억 칸의 차이 −1.23%p 가 어느 세금에서 오는지 나눈다. 먼저 '모두 켬'이 엔진 windows2 와 같은지 확인한다.
입력 열은 엔진 q1b_ii._cols(가격 걷어 내기 포함)를 그대로 쓴다. 실제 자료 kr_1bii.csv."""
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하고 다시 실행하십시오."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"]); B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd   # noqa: E402
import q1b_ii as L                 # noqa: E402
import q1b_ii2 as L2               # noqa: E402

c = L.consts(); EOK = L.EOK
PUB, FMVN, FMVC, D1, DN, CGX = c[0], c[2], c[3], c[4], c[5], c[6]
RSR, REXP, RCAP, ROVER, CGS, CGD, ACQ2, LOC = c[7], c[8], c[10], c[11], c[12], c[13], c[14], c[15]
PBR, PRT, CBR, CRT, IBR, IRT = L.PROP_BR, L.PROP_RT, L.CPT_BR, L.CPT_RT, L.INC_BR, L.INC_RT
ACQ_RT, SALE_RT, MAINT, VAC, MGMT = L.RT_KR[1] * 2 / 3, L.RT_KR[1] / 3, L.MAINT[1], L.VAC[1], L.MGMT[1]


def ledger(cols, reg, P0, adj, H=120, hold=True, rent=True, cg=True, acq=True):
    """_win2 와 같은 순서(가격 → 임대 → 유지 → 연말 보유세·임대소득세 → 끝 양도세), 거주 0개월. → (MIRR 배열, 세액 합/P0)."""
    p, ry, cash, cpi = cols["p"], cols["ry"], cols["cash"], cols["cpi"]
    out, taxes = [], []
    for s in range(len(p) - H):
        V = own = P0
        a_rt = ((ACQ2 if adj == 1 else L._acq1(P0)) if reg == 2 else L._acq1(P0)) if acq else 0.0
        pv_neg = V * (1 + ACQ_RT + a_rt); fv_pos = 0.0; C = 1.0; yr = 0.0; tx = np.zeros(3)
        for k in range(H):
            t = s + k
            V *= 1 + p[t]; own *= 1 + p[t]; C *= 1 + cash[t]
            g = V * ry[t] / 12.0
            f = g * (1 - VAC) * (1 - MGMT); yr += g * (1 - VAC)
            f -= V * MAINT / 12.0
            if k % 12 == 11:
                ht = L2._hold_tax2(V, own, reg, PUB, FMVN, FMVC, D1, DN, PBR, PRT, CBR, CRT) if hold else 0.0
                rt = L2._rent_tax(yr, RSR, REXP, 0.0, RCAP, ROVER, LOC) if rent and (reg == 2 or V * PUB > CGX) else 0.0
                f -= ht + rt; tx[0] += ht; tx[1] += rt; yr = 0.0
            fv_pos, pv_neg = (fv_pos + f / C, pv_neg) if f >= 0 else (fv_pos, pv_neg - f / C)
        term = V * (1 - SALE_RT); gain = term - P0 * (1 + ACQ_RT + a_rt); ct = 0.0
        if gain > 0 and cg:
            hy = H // 12
            if reg == 1:                                   # 거주 0: 비조정이면 비과세(12억 초과분만), 조정이면 과세
                ct = (L._prog(gain * (V - CGX) / V * (1 - L2._ltd(hy, 0, False)) - CGD, IBR, IRT) * LOC if V > CGX else 0.0) \
                    if adj == 0 else L._prog(gain * (1 - L2._ltd(hy, 0, False)) - CGD, IBR, IRT) * LOC
            elif adj == 1:
                tg = gain - CGD; ct = (L._prog(tg, IBR, IRT) + max(tg, 0.0) * CGS) * LOC
            else:
                ct = L._prog(gain * (1 - L2._ltd(hy, 0, False)) - CGD, IBR, IRT) * LOC
        term -= ct; tx[2] = ct
        fv_pos, pv_neg = (fv_pos + term / C, pv_neg) if term >= 0 else (fv_pos, pv_neg - term / C)
        m = (fv_pos * C / pv_neg) ** (1 / (H / 12)) - 1
        out.append((1 + m) / np.exp((cpi[s + H] - cpi[s]) / (H / 12)) - 1); taxes.append(tx / P0)
    return np.array(out), np.array(taxes)


df = pd.read_csv(B9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
h, P0 = "H_NONCAP_APT", 12 * EOK
cols, _ = L._cols(L.panel_cols(df, h), None)
adj = L2.ADJ[h]
for reg in (1, 2):
    mine, _ = ledger(cols, reg, P0, adj)
    eng = L2.windows2(cols, 120, reg=reg, P0=P0, adj=adj)[0]
    print(f"[확인] reg {reg}: 창 {len(mine)}개, 엔진 windows2 와 최대 차이 {np.max(np.abs(mine - eng)):.1e}")

print("\n[분해] 지방 아파트 12억, 10년 창 185개 평균 실질 MIRR (%)")
res = {}
for reg in (1, 2):
    off = ledger(cols, reg, P0, adj, hold=False, rent=False, cg=False)[0].mean()
    one = {nm: ledger(cols, reg, P0, adj, **{k: k == nm for k in ("hold", "rent", "cg")})[0].mean() for nm in ("hold", "rent", "cg")}
    drop = {nm: ledger(cols, reg, P0, adj, **{k: k != nm for k in ("hold", "rent", "cg")})[0].mean() for nm in ("hold", "rent", "cg")}
    on, tx = ledger(cols, reg, P0, adj)
    on = on.mean(); res[reg] = (off, on)
    nm2 = {1: "유일한 집", 2: "두 번째 집"}[reg]
    print(f"  {nm2}: 세 세금 끔 {off:.4%}, 모두 켬 {on:.4%} → 세금 비용 {(off - on) * 100:.3f}%p"
          f"\n    하나만 켬: 보유세 {(off - one['hold']) * 100:.3f} · 임대소득세 {(off - one['rent']) * 100:.3f} · 양도세 {(off - one['cg']) * 100:.3f}"
          f"\n    모두 켠 뒤 하나만 끔: 보유세 {(drop['hold'] - on) * 100:.3f} · 임대소득세 {(drop['rent'] - on) * 100:.3f} · 양도세 {(drop['cg'] - on) * 100:.3f}")
    print(f"    창 평균 세액 합 / 산 값: 보유세 {tx[:, 0].mean():.2%}, 임대소득세 {tx[:, 1].mean():.2%}, 양도세 {tx[:, 2].mean():.2%}")
print(f"  차이 d = {(res[2][1] - res[1][1]) * 100:+.3f}%p = −({(res[2][0] - res[2][1]) * 100:.3f} − {(res[1][0] - res[1][1]) * 100:.3f})"
      f" + 끈 상태 차 {(res[2][0] - res[1][0]) * 100:+.4f}")
kw = dict(hold=False, rent=False, cg=False, acq=False)
a1 = ledger(cols, 1, P0, adj, **kw)[0].mean(); a2 = ledger(cols, 2, P0, adj, **kw)[0].mean()
print(f"  취득세까지 끄면: 유일한 집 {a1:.4%}, 두 번째 집 {a2:.4%}")
