"""Capítulo 14, descomposición: q1b_ii2._win2 (libro de alquiler sin
préstamo, impuestos v2) rehecho en Python puro para apagar cada
impuesto. Primero verifica que 'todo encendido' iguala windows2 del
motor. Las columnas salen de q1b_ii._cols. Datos reales kr_1bii."""
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd   # noqa: E402
import q1b_ii as L                 # noqa: E402
import q1b_ii2 as L2               # noqa: E402

c = L.consts()
EOK = L.EOK
PUB, FMVN, FMVC, D1, DN, CGX = c[0], c[2], c[3], c[4], c[5], c[6]
RSR, REXP, RCAP, ROVER = c[7], c[8], c[10], c[11]
CGS, CGD, ACQ2, LOC = c[12], c[13], c[14], c[15]
PBR, PRT = L.PROP_BR, L.PROP_RT
CBR, CRT = L.CPT_BR, L.CPT_RT
IBR, IRT = L.INC_BR, L.INC_RT
ACQ_RT, SALE_RT = L.RT_KR[1] * 2 / 3, L.RT_KR[1] / 3
MAINT, VAC, MGMT = L.MAINT[1], L.VAC[1], L.MGMT[1]
NAMES = ("hold", "rent", "cg")


def ledger(cols, reg, P0, adj, H=120, hold=True, rent=True,
           cg=True, acq=True):
    """Mismo orden que _win2 (precio, renta, gastos, impuestos de fin
    de año, impuesto final a la ganancia), cero meses habitada.
    Devuelve (vector MIRR, impuestos / precio de compra)."""
    p, ry = cols["p"], cols["ry"]
    cash, cpi = cols["cash"], cols["cpi"]
    out, taxes = [], []
    for s in range(len(p) - H):
        V = own = P0
        a_rt = 0.0
        if acq:
            a_rt = (ACQ2 if reg == 2 and adj == 1
                    else L._acq1(P0))
        pv_neg = V * (1 + ACQ_RT + a_rt)
        fv_pos, C, yr = 0.0, 1.0, 0.0
        tx = np.zeros(3)
        for k in range(H):
            t = s + k
            V *= 1 + p[t]
            own *= 1 + p[t]
            C *= 1 + cash[t]
            g = V * ry[t] / 12.0
            f = g * (1 - VAC) * (1 - MGMT)
            yr += g * (1 - VAC)
            f -= V * MAINT / 12.0
            if k % 12 == 11:
                ht = rt = 0.0
                if hold:
                    ht = L2._hold_tax2(V, own, reg, PUB, FMVN,
                                       FMVC, D1, DN, PBR, PRT,
                                       CBR, CRT)
                if rent and (reg == 2 or V * PUB > CGX):
                    rt = L2._rent_tax(yr, RSR, REXP, 0.0, RCAP,
                                      ROVER, LOC)
                f -= ht + rt
                tx[0] += ht
                tx[1] += rt
                yr = 0.0
            if f >= 0:
                fv_pos += f / C
            else:
                pv_neg -= f / C
        term = V * (1 - SALE_RT)
        gain = term - P0 * (1 + ACQ_RT + a_rt)
        ct = 0.0
        if gain > 0 and cg:
            cut = 1 - L2._ltd(H // 12, 0, False)
            if reg == 1 and adj == 0:        # solo sobre 1,200 mill.
                if V > CGX:
                    ct = L._prog(gain * (V - CGX) / V * cut - CGD,
                                 IBR, IRT) * LOC
            elif reg == 1 or adj == 0:
                ct = L._prog(gain * cut - CGD, IBR, IRT) * LOC
            else:                            # sobretasa
                tg = gain - CGD
                ct = (L._prog(tg, IBR, IRT)
                      + max(tg, 0.0) * CGS) * LOC
        term -= ct
        tx[2] = ct
        if term >= 0:
            fv_pos += term / C
        else:
            pv_neg -= term / C
        m = (fv_pos * C / pv_neg) ** (1 / (H / 12)) - 1
        infl = np.exp((cpi[s + H] - cpi[s]) / (H / 12))
        out.append((1 + m) / infl - 1)
        taxes.append(tx / P0)
    return np.array(out), np.array(taxes)


df = pd.read_csv(B9 / "data9" / "frozen" / "kr_1bii.csv",
                 index_col=0, parse_dates=True)
h, P0 = "H_NONCAP_APT", 12 * EOK
cols, _ = L._cols(L.panel_cols(df, h), None)
adj = L2.ADJ[h]
for reg in (1, 2):
    mine, _ = ledger(cols, reg, P0, adj)
    eng = L2.windows2(cols, 120, reg=reg, P0=P0, adj=adj)[0]
    print(f"[verif.] reg {reg}: {len(mine)} ventanas, mayor brecha "
          f"con windows2 del motor {np.max(np.abs(mine - eng)):.1e}")

print("\n[partes] depto. resto del país, 1,200 mill., MIRR real"
      "\n        media en 185 ventanas de 10 años (%)")
res = {}


def pp(x):
    return f"{x * 100:.3f}"


for reg in (1, 2):
    def mean(rule):
        kw = {k: rule(k) for k in NAMES}
        return ledger(cols, reg, P0, adj, **kw)[0].mean()
    off = mean(lambda k: False)
    one = {n: mean(lambda k: k == n) for n in NAMES}
    drop = {n: mean(lambda k: k != n) for n in NAMES}
    on, tx = ledger(cols, reg, P0, adj)
    on = on.mean()
    res[reg] = (off, on)
    who = {1: "única casa", 2: "segunda casa"}[reg]
    print(f"  {who}: tres impuestos apagados {off:.4%}, encendidos "
          f"{on:.4%} -> costo {pp(off - on)}pp")
    print(f"    uno enc.: tenencia {pp(off - one['hold'])}, renta "
          f"{pp(off - one['rent'])}, ganancia {pp(off - one['cg'])}")
    print(f"    uno apag.: tenencia {pp(drop['hold'] - on)}, renta "
          f"{pp(drop['rent'] - on)}, ganancia {pp(drop['cg'] - on)}")
    m = tx.mean(0)
    print(f"    impuesto/precio: tenencia {m[0]:.2%}, renta "
          f"{m[1]:.2%}, ganancia {m[2]:.2%}")
print(f"  brecha d = {(res[2][1] - res[1][1]) * 100:+.3f}pp = -("
      f"{pp(res[2][0] - res[2][1])} - {pp(res[1][0] - res[1][1])})"
      f" + brecha sin impuestos "
      f"{(res[2][0] - res[1][0]) * 100:+.4f}")
kw = dict(hold=False, rent=False, cg=False, acq=False)
a1 = ledger(cols, 1, P0, adj, **kw)[0].mean()
a2 = ledger(cols, 2, P0, adj, **kw)[0].mean()
print(f"  también sin impuesto de compra: única casa {a1:.4%}, "
      f"segunda casa {a2:.4%}")
