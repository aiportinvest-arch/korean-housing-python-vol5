"""Capítulo 3, datos reales: niveles de renta, la división del
rendimiento total y los veredictos principales de las nueve familias
C02, con el panel congelado kr_1bi.

El veredicto principal es la rama "main" de run9b.run_task:
rng_for(42, 0), B_MAIN, judge_c(d, D, vara, c_cal). c_cal se lee del
T2cal.json guardado (ch03_cal.py lo recalcula). Corre B = 4,999 (lo
registrado, tras la corrección) y 1,999 (antes).
Entorno: AIPORT_ROOT, PYTHONDONTWRITEBYTECODE=1, NUMBA_CACHE_DIR.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina antes AIPORT_ROOT (raíz de la app)."); sys.exit(1)
B9 = Path(os.environ["AIPORT_ROOT"]) / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np    # noqa: E402
import pandas as pd   # noqa: E402
import core9 as K     # noqa: E402
import core9b as KB   # noqa: E402
import q1b_i as Q     # noqa: E402

G = B9 / "results9_gcp"
df = pd.read_csv(B9 / "data9/frozen/kr_1bi.csv", index_col=0,
                 parse_dates=True)          # como run9b.panels
M = Q.meta()["kr"]
HS = ("H_CAP_APT", "H_NONCAP_APT", "H_DETACHED")
NM = ("Depto. capital", "Depto. resto", "Unifamiliar")
print(f"[panel] kr_1bi {df.index[0]:%Y-%m} a {df.index[-1]:%Y-%m}, "
      f"{len(df)} meses")


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


# 1) renta media RY x multiplicador k (libro: capital 3.0, 3.4,
#    4.6 / resto 3.9, 4.3, 5.7 / unifamiliar 3.2, 3.7, 4.2)
for h, nm in zip(HS, NM):
    ry = df[f"RY_{h}"]; obs = ry.loc["2012-01":]
    ks = (M[h]["k_low"], 1.0, M[h]["k_high"])
    pre = ry.loc[:"2011-12"]
    print(f"  {nm}")
    print(f"    media observada (2012-01 en adelante) "
          f"{obs.mean() * 100:.2f}% -> baja, media, alta "
          + ", ".join(f"{obs.mean() * k * 100:.1f}" for k in ks))
    print(f"    k = p10, p90 / mediana "
          f"{obs.quantile(.1) / obs.median():.4f}, "
          f"{obs.quantile(.9) / obs.median():.4f} "
          f"(meta {ks[0]:.4f}, {ks[2]:.4f})")
    print(f"    media de todo el periodo {ry.mean() * 100:.2f}% | "
          f"{len(pre)} meses antes de 2012 con un solo valor "
          f"{pre.iloc[0] * 100:.2f}%")
    print(f"    (media 2012-2014 "
          f"{ry.loc['2012-01':'2014-12'].mean() * 100:.2f}%)")

# 2) división del rendimiento: solo precio vs precio + suma
cpi = np.log1p(df["CPI"].values)


def geo(x):
    return np.expm1(12 * (np.log1p(x) - cpi).mean())


print("\n[división del rendimiento] real geométrico anual "
      "(costo medio)")
for h, nm in zip(HS, NM):
    p = df[f"P_{h}"].values
    tots = [geo(p + Q.add_on(df, "kr", h, r, 1)) for r in range(3)]
    print(f"  {nm:<19} solo precio {geo(p) * 100:+.2f}%")
    print("    total, renta baja, media, alta "
          + ", ".join(f"{t * 100:+.2f}" for t in tots)
          + f" | peso del precio (media) {geo(p) / tots[1]:.0%}")
print(f"  KOSPI {geo(df['KR_EQ'].values) * 100:+.2f}%")


# 3) veredictos de las nueve familias C02 con el c_cal guardado
def main(f, B, cc):
    g = K.rng_for(f.q, 0)
    d = f.stat(f.X)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    return KB.judge_c(d, D, f.yard, cc)


print("\n[veredictos C02, B = 4,999] pp al año; "
      "celdas = capital / resto / unifamiliar")
worst = 0.0; allc = []
for r in range(3):
    for c in range(3):
        nm = f"C02_kr_r{r}_c{c}"
        f = Q.make_c02(df, "kr", r, c)
        base = G / f"bfix/results9/bfixr_1b_i_a/{nm}"
        cc = load(base / "T2cal.json")["c_cal"]
        J = main(f, 4999, cc)
        sv = load(base / "main.json")
        worst = max(worst, max(abs(a - b) for k in ("lo", "hi")
                               for a, b in zip(J[k], sv[k])))
        allc += J["code"]
        print(f"  renta {'BMA'[r]}, costo {'BMA'[c]}: "
              f"c_boot {J['c_boot']:.3f}  c_cal {cc:.3f}")
        print("    " + " | ".join(
            f"{J['d'][i] * 100:+5.1f} [{J['lo'][i] * 100:+5.1f}, "
            f"{J['hi'][i] * 100:+4.1f}]" for i in range(3)))
print(f"  mayor diferencia de lo, hi con el main.json bfixr "
      f"guardado {worst:.2e}")
print(f"  tipos de código en 27 celdas {sorted(set(allc))}")

f = Q.make_c02(df, "kr", 1, 1)
base = G / "1b_i_a/results9/main_1b_i_a/C02_kr_r1_c1"
cc = load(base / "T2cal.json")["c_cal"]
J = main(f, 1999, cc)
sv = load(base / "main.json")
print("\n[antes de la corrección, B = 1,999, media/medio] capital "
      f"[{J['lo'][0] * 100:+.1f}, {J['hi'][0] * 100:+.1f}]")
print(f"  guardado [{sv['lo'][0] * 100:+.1f}, "
      f"{sv['hi'][0] * 100:+.1f}], c_boot {J['c_boot']:.3f}, "
      f"c_used {J['c_used']:.3f}, mismos códigos "
      f"{J['code'] == sv['code']}")

# 4) revisión de sellos 1b-i-a y bfix (solo lectura)
import hashlib  # noqa: E402
for b in ("1b_i_a", "bfix"):
    rec = load(B9 / f"prereg9/SEAL_{b}_v1.json")
    now = {rel: hashlib.sha256(
        ((B9.parent / rel) if rel.startswith("book8_")
         else (B9 / rel)).read_bytes()).hexdigest()
        for rel in rec["files"]}
    bad = [k for k in rec["files"] if rec["files"][k] != now[k]]
    canon = "\n".join(f"{v}  {k}" for k, v in sorted(now.items()))
    print(f"[sello {b}] {rec['sealed_utc']}, {len(now)} archivos, "
          f"cambiados: {bad or 'ninguno'}")
    print("  hash del paquete, primeros 16: "
          f"{hashlib.sha256(canon.encode()).hexdigest()[:16]} "
          f"(registrado {rec['seal_sha256'][:16]})")
