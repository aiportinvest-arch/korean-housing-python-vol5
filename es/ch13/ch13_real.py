"""Capítulo 13, datos reales: importa q1a.make_k3 y core9.Family en
solo lectura, recalcula K3 sobre kr_m.csv congelado y compara con lo
guardado. La prueba nula corre con R y B menores."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))
import numpy as np, pandas as pd  # noqa: E402
import core9 as K                 # noqa: E402
import q1a as Q                   # noqa: E402


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


kr = pd.read_csv(B9 / "data9" / "frozen" / "kr_m.csv",
                 index_col=0, parse_dates=True)
cols = ["H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
H = kr[cols]
print(f"muestra {H.index[0]:%Y-%m} a {H.index[-1]:%Y-%m}, "
      f"{len(H)} meses")

# ---- 1. veredicto principal (q 63, B 1,999, bloque 12 registrados)
F = Q.make_k3(63, 1, H.values)
J = F.main(B=K.B_MAIN)
res = B9 / "results9_gcp" / "1a" / "results9" / "main_1a"
S = load(res / "K3" / "main.json")
print("\n[1] veredicto principal K3 (B 1,999)")
print(f"  d = {J['d'][0]:.6f}  intervalo [{J['lo'][0]:.4f}, "
      f"{J['hi'][0]:.4f}]  c = {J['c']:.4f}  {J['code'][0]}")
print(f"  guardado d = {S['d'][0]:.6f}  intervalo "
      f"[{S['lo'][0]:.4f}, {S['hi'][0]:.4f}]  {S['code'][0]}")
print(f"  diferencia {abs(J['d'][0] - S['d'][0]):.1e} / "
      f"{abs(J['lo'][0] - S['lo'][0]):.1e}")

# ---- 2. descriptivos (mismas fórmulas que run9.describe)
Hd = pd.DataFrame(K.desmooth(H.values.T)[0].T,
                  index=H.index[1:], columns=cols)
vol = Hd.std() * np.sqrt(12)
ew = Hd.mean(1).std() * np.sqrt(12)
print("\n[2] volatilidad anual sin suavizado:",
      ", ".join(f"{c} {v:.2%}" for c, v in vol.items()))
print(f"  pesos iguales {ew:.2%}, correlación 1 (media) "
      f"{vol.mean():.2%}")
print(f"  caída: real {1 - ew / vol.iloc[0]:.1%}, correlación 1 "
      f"{1 - vol.mean() / vol.iloc[0]:.1%}, diversificación pura "
      f"{(vol.mean() - ew) / vol.iloc[0]:.1%}p")
yr = (1 + H["H_CAP_APT"]).rolling(12).apply(np.prod, raw=True)
down = yr.reindex(Hd.index) < 1
D = load(res / "descriptive.json")["K3_desc"]
iu = np.triu_indices(3, 1)
for nm, M, Ms in (
        ("todo el periodo", Hd.corr().values, D["corr_full"]),
        (f"a la baja {int(down.sum())} meses",
         Hd[down].corr().values, D["corr_down"])):
    print(f"  correlación, {nm}: {np.round(M[iu], 3)}  "
          f"guardado {np.round(np.array(Ms)[iu], 3)}")
for nm, part in (("antes del empalme (a 2003-10)", Hd.loc[:"2003-10"]),
                 ("después (desde 2003-11)", Hd.loc["2003-11":])):
    red = 1 - part.mean(1).std() / part["H_CAP_APT"].std()
    print(f"  {nm}, {len(part)} meses: caída {red:.1%}")

# ---- 3. perilla k y población en trayectoria larga (theta guardado)
print("\n[3] mundos frontera: d poblacional con la k guardada")
print("    (dos trayectorias de 1.2 millones de meses)")
for kind in ("T0_0", "T1p_0", "T1m_0"):
    T = load(res / "K3" / f"{kind}.json")
    pop, chk = F.pop_check(T["theta"])
    print(f"  {kind}: k = {T['theta']['k']:.4f}  d poblacional = "
          f"{pop[0]:+.5f} (objetivo {T['target']:+.2f})")
    print(f"    brecha de trayectorias/vara "
          f"{chk['two_path_maxdiff_over_yard']:.4f} (guardado "
          f"{T['pop_check']['two_path_maxdiff_over_yard']:.4f})"
          f"  eventos guardados {T['events']}/{T['R']}")

# ---- 4. una prueba nula reducida (T1p: la caída verdadera es +10%)
T = load(res / "K3" / "T1p_0.json")
pop, _ = F.pop_check(T["theta"])
R, B = 60, 199
out = F.null_run(T["theta"], pop, R=R, B=B, tag=200, cell=0)
print(f"\n[4] prueba nula reducida T1p (R {R}, B {B}; "
      f"original R 500, B 999)")
print(f"  mundos con 'demostrado' aunque |d| <= vara: "
      f"{out['events']}/{R} = {out['rate']:.1%}, CP95 "
      f"[{out['cp95'][0]:.3f}, {out['cp95'][1]:.3f}]")
print(f"  corrida original guardada: {T['events']}/{T['R']} = "
      f"{T['rate']:.1%}")
