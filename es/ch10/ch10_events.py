"""Capítulo 10, datos reales: reescribe _sim en Python puro, (1) lo
compara con el núcleo numba y
(2) lista los 10 episodios de fricción con fecha y situación.
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch10_events.py"""
import math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ib as QB


def sim_py(R, P, w, dl, dc, o, log=None, dates=None):
    """_sim para un mes de inicio o y un caso (dl, dc), tal cual.
    Devuelve la lista de crecimientos log reales anuales."""
    n = R.shape[0]; ny = (n - o) // 12
    e, bd, h = (1 - w) * 0.6, (1 - w) * 0.4, w
    Wp, pend, out = 1.0, -1, []
    for k in range(ny * 12):
        m = o + k
        if k > 0 and k % 12 == 0:
            Wt = e + bd + h; out.append(math.log(Wt / Wp))
            e, bd, h, Wp = e / Wt, bd / Wt, h / Wt, 1.0
        if pend == m:          # mes anotado: vender el exceso con rebaja
            Wt = e + bd + h; ex = h - w * Wt
            if ex > 0:
                h -= ex; f = e + bd + ex * (1 - dc); e, bd = 0.6 * f, 0.4 * f
            pend = -1
        if k % 12 == 0:
            Wt = e + bd + h
            s12 = sum(math.log1p(P[j]) for j in range(m - 12, m)) if m >= 12 else 0.0
            fall = m >= 12 and s12 < 0
            over = h > w * Wt * (1 + 1e-12)
            if dl == 0 and dc == 0.0 or not (over and fall):
                if pend < 0:
                    e, bd, h = (1 - w) * 0.6 * Wt, (1 - w) * 0.4 * Wt, w * Wt
            else:
                if log is not None:
                    log.append((dates[m], o, h / Wt, s12))
                f = e + bd; e, bd = 0.6 * f, 0.4 * f
                if dl == 0:
                    ex = h - w * Wt; h -= ex; f = e + bd + ex * (1 - dc); e, bd = 0.6 * f, 0.4 * f
                elif pend < 0:
                    pend = m + dl
        e *= 1 + R[m, 0]; bd *= 1 + R[m, 1]; h *= 1 + R[m, 2]
    if ny > 0:
        out.append(math.log((e + bd + h) / Wp))
    return out


df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bi.csv", index_col=0, parse_dates=True)
f = QB.make_c10(df, "kr")
Z = f.X
Hd, phi = K.desmooth(Z[:, 3])
R = np.stack([Z[1:, 0], Z[1:, 1], Hd + Z[1:, 4]], -1)
R = (1 + R) / (1 + Z[1:, 2])[:, None] - 1      # real monthly returns
P = Z[1:, 3]                 # observed index, used to detect a fall
dates = df.index[1:]
print(f"phi = {float(phi):.3f}, meses n = {len(R)}, "
      f"primero {dates[0]:%Y-%m}")

# (1) contra el núcleo numba: 7 casos x 12 meses de inicio
delays = np.array([0] + [d for d in QB.DELAY for _ in QB.DISC], np.int64)
discs = np.array([0.0] + [h for _ in QB.DELAY for h in QB.DISC])
n = len(R); ny = sum((n - o) // 12 for o in range(12))
out = np.zeros((1, len(delays), ny))
hits = QB._sim(np.ascontiguousarray(R[None]), np.ascontiguousarray(P[None]), f.w, delays, discs, 0.0, out)
mx = 0.0
for c in range(len(delays)):
    py = []
    for o in range(12):
        py += sim_py(R, P, f.w, int(delays[c]), float(discs[c]), o)
    mx = max(mx, float(np.max(np.abs(np.array(py) - out[0, c]))))
print(f"{ny} crecimientos anuales x 7 casos: máx |Python - numba| {mx:.1e},"
      f"\nepisodios de fricción contados por el núcleo {hits}")

# (2) lista de episodios (caso 1 = demora 6 meses, sin rebaja)
log = []
for o in range(12):
    sim_py(R, P, f.w, 6, 0.0, o, log, dates)
print(f"\n{len(log)} episodios: mes, inicio o, peso de la casa, cambio del"
      " índice en 12 meses,"
      "\ny rendimiento real a 12 meses de acciones / bonos / casa")
pos = {d: i for i, d in enumerate(dates)}
for dt, o, hw, s in sorted(log):
    m = pos[dt]; g12 = np.prod(1 + R[m - 12:m], 0) - 1
    print(f"  {dt:%Y-%m} o={o:2d} casa {hw * 100:4.1f}% "
          f"índice {s * 100:+6.2f}% | A {g12[0] * 100:+5.1f}% "
          f"B {g12[1] * 100:+5.1f}% C {g12[2] * 100:+5.1f}%")

# (3) ¿en cuántos meses habían caído los últimos 12?
falls = sum(1 for m in range(12, n) if sum(math.log1p(P[j]) for j in range(m - 12, m)) < 0)
print(f"\nMeses tras una caída del índice en 12 meses: {falls} de "
      f"{n - 12}")
yrs = sorted({d.year for d, *_ in log})
print("Años con fricción:", yrs)

# (4) pérdida de CE a mano: aversión al riesgo 4, 7 casos
lg = out[0]
ce = np.expm1(np.log(np.mean(np.exp((1 - 4.0) * lg), -1)) / (1 - 4.0))
for c in range(1, 7):
    print(f"  caso {c} (demora {delays[c]:2d}, rebaja {discs[c]:.0%}): "
          f"pérdida CE {(ce[0] - ce[c]) * 100:+.5f} pp")
