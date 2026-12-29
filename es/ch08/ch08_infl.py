# ch08_infl.py - Capítulo 8, datos reales (2): rehace la marca del 25% de
# inflación más alta y el estadístico InflFam con q1b_ib.make_c08 (kr_1bi).
# El efectivo se lee como en run9b2.cash (CASH de kr_m en las filas kr_1bi).
# El estadístico es función de medias, así que el bootstrap es barato:
# B = 4,999 como se registró, intervalos con la c crítica guardada.
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_ib as QB

FZ = ROOT / "book9_realestate/data9/frozen"
df = pd.read_csv(FZ / "kr_1bi.csv", index_col=0, parse_dates=True)
cash = pd.read_csv(FZ / "kr_m.csv", index_col=0, parse_dates=True)["CASH"].reindex(df.index).values
BF = ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_b"
NAME = {"H_CAP_APT": "Dep. cap.", "H_NONCAP_APT": "Dep. resto",
        "H_DETACHED": "Unifam."}

X, hs, thr = QB.c08_X(df, "kr", cash)
flag = X[:, 0].astype(bool)
print(f"percentil 75 de la inflación a 12 meses = {thr*100:.2f}%, "
      f"meses marcados = {int(flag.sum())} de {len(df)}")
yrs = pd.Series(flag, index=df.index).groupby(df.index.year).sum()
print("Meses marcados por año: "
      + ", ".join(f"{y}:{int(n)}" for y, n in yrs.items() if n > 0))
runs, start = [], None
for t, (d, f_) in enumerate(zip(df.index, flag)):
    if f_ and start is None:
        start = d
    if (not f_ or t == len(df) - 1) and start is not None:
        end = d if f_ else df.index[t - 1]; runs.append((start, end)); start = None
print("Tramos: " + "; ".join(f"{a:%Y-%m}~{b:%Y-%m}" for a, b in runs))

for kind in ("a", "b"):
    f = QB.make_c08(df, "kr", cash, kind)
    sv = json.loads((BF / f"C08{kind}_kr/main.json").read_text(encoding="utf-8"))
    d = np.asarray(f.stat(f.X))
    t0 = time.time(); B = 4999
    D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), B, f.L, K.rng_for(f.q, 0))]))
    J = K.judge9(d, D, f.yard)
    s = np.nanstd(D, 0, ddof=1); c = sv["c_used"]
    print(f"\nC08{kind}: vara {f.yard[0]*100:.0f} pp, población "
          f"exacta {f.exact}, B={B} {time.time()-t0:.1f} s\n"
          f"  c_boot {J['c']:.3f} / c_boot guardada {sv['c_boot']:.3f},"
          f" c usada guardada {c:.3f}")
    for i, h in enumerate(hs):
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        lab = ("peor" if hi <= -f.yard[i] and hi < 0 else
               "mejor" if lo >= f.yard[i] and lo > 0 else "incierto")
        print(f"  {NAME[h]:<12} d {d[i]*100:+6.2f}  "
              f"[{lo*100:+6.2f}, {hi*100:+6.2f}]  {lab}\n"
              f"      guardado {sv['d'][i]*100:+6.2f} "
              f"[{sv['lo'][i]*100:+6.2f}, {sv['hi'][i]*100:+6.2f}] "
              f"{sv['code'][i]}")

mh, mc = QB.InflFam("x", 48, X, hs, "a")._m(X)
print(f"\nMedia mensual del rendimiento log real, meses marcados:\n"
      f"  casas {np.round(mh*100, 3)}%, efectivo {mc[0]*100:.3f}%"
      f" -> efectivo {np.expm1(12*mc[0])*100:+.2f}% al año")
