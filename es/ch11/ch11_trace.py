"""Capítulo 11, datos reales: reescribe _win en Python puro para el modo 1
(compra con jeonse) y el modo 0 con LTV 0 (arrendar sin préstamo),
(1) comprueba el mismo MIRR que numba en las 185 ventanas y
(2) sigue mes a mes la ventana con la mayor devolución.
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch11_trace.py"""
import math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import q1b_ii as L

EOK = 1e8
A = dict(P0=6 * EOK, acq=L.RT_KR[1] * 2 / 3, sale=L.RT_KR[1] / 3, maint=L.MAINT[1], vac=L.VAC[1], mgmt=L.MGMT[1], htax=L.HTAX_SIMPLE)


def win_py(c, s, mode, H=120, trace=None):
    """Una ventana de _win (reg 0, ltv 0).
    Devuelve (MIRR real, mayor devolución / capital propio)."""
    V = A["P0"]
    B = c["jr"][s] * V if mode == 1 else 0.0
    # capital propio = precio x (1 + costo de compra) - depósito
    out0 = V * (1 + A["acq"]) - B
    pv_neg, fv_pos, C, mx = out0, 0.0, 1.0, 0.0
    for k in range(H):
        t = s + k
        V *= 1 + c["p"][t]; C *= 1 + c["cash"][t]
        f = 0.0
        if mode == 0:          # renta x (1 - vacancia) x (1 - gestión)
            f += V * c["ry"][t] / 12 * (1 - A["vac"]) * (1 - A["mgmt"])
        # mantenimiento e impuesto de tenencia (ambos modos)
        f -= V * A["maint"] / 12 + V * A["htax"] / 12
        if mode == 1 and k % 24 == 23 and k < H - 1:   # nuevo depósito
            Bn = c["jr"][t] * V
            if Bn < B:
                mx = max(mx, (B - Bn) / out0)
            if trace is not None:
                trace.append((t, k, V, B, Bn, (Bn - B) / out0))
            f += Bn - B; B = Bn
        if f >= 0:
            fv_pos += f / C       # entradas ganan la tasa de depósito
        else:
            pv_neg += -f / C      # salidas: se apartan al inicio
    # venta: menos su costo, devolver el último depósito
    term = V * (1 - A["sale"]) - B
    if term >= 0:
        fv_pos += term / C
    else:
        pv_neg += -term / C
    m = (fv_pos * C / pv_neg) ** (1 / (H / 12)) - 1
    infl = math.exp((c["cpi"][s + H] - c["cpi"][s]) / (H / 12))
    return (1 + m) / infl - 1, mx, out0, term


df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
dates = df.index[1:]
for h, nm in (("H_CAP_APT", "Departamentos de la región capital"),
              ("H_NONCAP_APT", "Departamentos del resto del país")):
    f = L.make_k1(df, h)
    c, _ = L._cols(f.X, None)
    xg, fl, dr = L.windows(c, 120, with_drop=True, mode=1)
    xb, _ = L.windows(c, 120, mode=0, ltv=0.0)
    pg = [win_py(c, s, 1) for s in range(len(xg))]
    pb = [win_py(c, s, 0)[0] for s in range(len(xb))]
    e1 = max(abs(a[0] - b) for a, b in zip(pg, xg)); e2 = max(abs(a[1] - b) for a, b in zip(pg, dr)); e3 = max(abs(a - b) for a, b in zip(pb, xb))
    print(f"=== {nm}: máx |Python - numba|\n  MIRR jeonse {e1:.1e}, "
          f"devolución {e2:.1e}, MIRR arriendo {e3:.1e}")
    s = int(np.argmax(dr))
    tr = []
    r, mx, out0, term = win_py(c, s, 1, trace=tr)
    print(f"  Mayor devolución: 10 años desde {dates[s]:%Y-%m}, "
          f"razón inicial {c['jr'][s]:.3f}")
    print(f"  capital propio = 6 eok x {1 + A['acq']:.2f} - depósito "
          f"{c['jr'][s] * 6:.2f} eok = {out0 / EOK:.2f} eok")
    for t, k, V, B0, Bn, rel in tr:
        print(f"    {dates[t]:%Y-%m} (mes {k + 1:3d}) precio "
              f"{V / EOK:5.2f}, razón {c['jr'][t]:.3f}\n"
              f"      depósito {B0 / EOK:5.2f} -> {Bn / EOK:5.2f} eok"
              f", {(Bn - B0) / EOK:+.2f} ({rel * 100:+.0f}% del capital)")
    print(f"  Final: quedan {term / EOK:.2f} eok tras venta y depósito,\n"
          f"  MIRR real a 10 años {r * 100:+.2f}% "
          f"(arriendo, misma ventana {pb[s] * 100:+.2f}%)")
    # agrupar las ventanas por año de inicio
    yrs = pd.Series([d.year for d in dates[:len(dr)]])
    down = pd.Series((fl & 2) > 0)
    big = pd.Series(dr > 0.25)
    tab = pd.DataFrame({"n": yrs.value_counts().sort_index(), "fall": down.groupby(yrs).sum(), "over25": big.groupby(yrs).sum()})
    print("  Por año de inicio: ventanas / bajó / devolvió > 25%")
    print("   " + " ".join(f"{y}:{int(a)}/{int(b)}/{int(cc)}" for y, (a, b, cc) in tab.iterrows()))
    print()
