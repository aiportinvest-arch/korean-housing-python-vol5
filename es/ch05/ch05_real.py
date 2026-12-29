"""Capítulo 5, datos reales: llama en solo lectura a
q1a.c04_describe y core9.phi_hat/desmooth, rehace la tabla 5-1 con
el panel congelado kr_m y la compara con el descriptive.json
guardado (corrida principal del paquete 1a). Mide la incertidumbre
de phi con bootstrap estacionario por bloques (B=499, semilla
propia) y revisa cómo difieren phi y las ventanas entre los dos
paneles (kr_m 307 meses, kr_1bii 306 meses).
Uso: AIPORT_ROOT=<raíz de la app> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temp> python ch05_real.py"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable AIPORT_ROOT (raíz de la app)."); sys.exit(0)
sys.dont_write_bytecode = True
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1a as Q

R9 = ROOT / "book9_realestate"
kr = pd.read_csv(R9 / "data9" / "frozen" / "kr_m.csv", index_col=0, parse_dates=True)
saved = json.loads((R9 / "results9_gcp" / "1a" / "results9" / "main_1a" / "descriptive.json").read_text(encoding="utf-8"))["C04"]
print(f"kr_m: {len(kr)} meses {kr.index[0]:%Y-%m} a {kr.index[-1]:%Y-%m}")
NAME = {"H_CAP_APT": "deptos. capital", "H_NONCAP_APT": "deptos. resto",
        "H_DETACHED": "unifamiliares"}

worst = 0.0
for c in NAME:
    o = Q.c04_describe(kr[c], kr["KR_EQ"], 12); s = saved[f"kr_{c}"]
    print(f"\n{NAME[c]}: phi estimado {o['phi_hat']:.4f} (guardado "
          f"{s['phi_hat']:.4f}), error est. {o['phi_se']:.4f}, n {o['n']}")
    print("  nivel    phi usado vol/año corr.KOSPI AC1 desp. caída máx  piso")
    for lab, show in (("phi0", "phi=0"), ("half", "mitad"),
                      ("hat", "phi est."), ("upper95", "sup95")):
        a = o[lab]
        print(f"  {show:8s} {a['phi_used']:.3f}   {100 * a['vol_ann']:6.2f}%   {a['corr_eq']:+.3f}      {a['ac1_after']:+.3f}         "
              f"{100 * a['maxdd']:+6.1f}%   {a['n_floor']}")
        for k in ("vol_ann", "corr_eq", "maxdd"):
            worst = max(worst, abs(a[k] - s[lab][k]))
    print(f"  múltiplo de volatilidad (phi est. / phi=0) "
          f"{o['vol_ratio_hat']:.3f}, sup95 / phi est. "
          f"{o['upper95']['vol_ann'] / o['hat']['vol_ann']:.3f}")
print(f"\nmáx. diferencia con lo guardado (vol., corr., caída) {worst:.1e}")

# revisión a mano: quitar suavizado a los primeros meses del índice
r = kr["H_CAP_APT"].values; ph = K.phi_hat(r)
ds, _ = K.desmooth(r[:4], ph)
print("\níndice capital 2001-01..04, rend. mensual (%):",
      np.round(100 * r[:4], 3).tolist())
print("sin suavizar con phi est. (%, 2001-02..04):  ",
      np.round(100 * ds, 3).tolist())
print(f"a mano 2001-02: ({100 * r[1]:.3f} - {ph:.3f}x{100 * r[0]:.3f})"
      f" / {1 - ph:.3f} = {100 * (r[1] - ph * r[0]) / (1 - ph):.3f}")

# incertidumbre de phi: bootstrap estacionario (bloque medio 12
# meses). Semilla propia, sin relación con las corridas del libro.
g = K.rng_for(905, 0)
idx = K.sb_index(len(r), 499, 12.0, g)
for c in NAME:
    x = kr[c].values
    pb = np.array([K.phi_hat(x[i]) for i in idx])
    q = np.quantile(pb, [0.025, 0.5, 0.975])
    print(f"phi bootstrap {NAME[c]:15s}: 2.5% {q[0]:.3f}  mediana {q[1]:.3f}"
          f"  97.5% {q[2]:.3f}  (superior 95% analítico"
          f" {K.phi_hat(x) + 1.96 * np.sqrt((1 - K.phi_hat(x) ** 2) / len(x)):.3f})")

# dos paneles, un mes de diferencia al inicio: phi y ventanas
b2 = pd.read_csv(R9 / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
for c in NAME:
    print(f"{NAME[c]:15s} φ̂: kr_m {K.phi_hat(kr[c].values):.4f} / kr_1bii {K.phi_hat(b2['P_' + c].values):.4f}")
print(f"ventanas de 10 años: kr_m índice crudo {len(kr) - 120 + 1}"
      f" (cap. 2) / kr_1bii {len(b2) - 1} meses sin suavizar"
      f" -> range(0, n-H) {len(b2) - 1 - 120} (cap. 4)")
