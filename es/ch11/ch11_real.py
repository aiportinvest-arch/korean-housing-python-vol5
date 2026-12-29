"""Capítulo 11, datos reales: corre la familia K1 de q1b_ii (compra con
jeonse menos arrendar sin préstamo) sobre kr_1bii y compara.
B registrado = 999. Sin argumento B = 399 (los intervalos difieren un
poco). El argumento 999 debe reproducir los valores guardados.
Uso: AIPORT_ROOT=<raíz> PYTHONDONTWRITEBYTECODE=1
     NUMBA_CACHE_DIR=<temporal> python ch11_real.py [B]"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np
import pandas as pd
import core9 as K
import q1b_ii as L

B = int(sys.argv[1]) if len(sys.argv) > 1 else 399
SAVED = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfix_1b_ii"
df = pd.read_csv(ROOT / "book9_realestate" / "data9" / "frozen" / "kr_1bii.csv", index_col=0, parse_dates=True)
print(f"kr_1bii: {len(df)} meses {df.index[0]:%Y-%m} a "
      f"{df.index[-1]:%Y-%m}")

for h, nm in (("H_CAP_APT", "Departamentos de la región capital"),
              ("H_NONCAP_APT", "Departamentos del resto del país")):
    f = L.make_k1(df, h)
    sv = json.loads((SAVED / f"K1_{h}" / "main.json").read_text(encoding="utf-8"))
    print(f"\n=== {nm} ({f.name}, q={f.q}, vara {f.yard[0]})")
    # 1) ambos libros: rendimiento por unidad de riesgo (media / desv.)
    cols, sp = L._cols(f.X, None)
    xb, _ = L.windows(cols, 120, **f.base)
    xg, _ = L.windows(cols, 120, **f.cases[0][1])
    jr0 = cols["jr"]
    print(f"  {len(xb)} ventanas (primera {df.index[1]:%Y-%m}, última "
          f"{df.index[len(xb)]:%Y-%m}), razón jeonse "
          f"{jr0.min():.3f}~{jr0.max():.3f}")
    for lab, x in (("arrendar sin préstamo", xb), ("compra con jeonse", xg)):
        print(f"  {lab}: MIRR real a 10 años\n"
              f"    media {x.mean() * 100:+.2f}%  desv. "
              f"{x.std(ddof=1) * 100:.2f}%  razón {L._ratio(x):+.3f}"
              f"\n    10% inferior {np.quantile(x, .1) * 100:+.2f}%  "
              f"mínimo {x.min() * 100:+.2f}%")
    # precio de 'sin interés': renta neta que se deja de cobrar (tras
    # vacancia y gestión) / depósito = tasa anual implícita
    imp = cols["ry"] * (1 - L.VAC[1]) * (1 - L.MGMT[1]) / cols["jr"]
    dep = (1 + cols["cash"]) ** 12 - 1
    print(f"  renta neta cedida / depósito (al año): media "
          f"{imp.mean() * 100:.2f}%\n    (rango {imp.min() * 100:.2f}~"
          f"{imp.max() * 100:.2f}%); depósitos "
          f"{dep.mean() * 100:.2f}%,"
          f" hipoteca {cols['rate'].mean():.2f}%")
    d = f.stat(f.X)
    print(f"  d = brecha de razones {d[0]:+.4f} (guardado {sv['d'][0]:+.4f})")
    # 2) intervalo bootstrap (una celda: valor crítico bootstrap)
    g = K.rng_for(f.q, 0)
    D = f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)])
    J = K.judge9(d, D, f.yard)
    print(f"  B={B}: c={J['c']:.3f} [{J['lo'][0]:+.3f}, "
          f"{J['hi'][0]:+.3f}] -> {J['code'][0]}")
    print(f"  guardado (B={sv['B']}): c={sv['c']:.3f} "
          f"[{sv['lo'][0]:+.3f}, {sv['hi'][0]:+.3f}] -> {sv['code'][0]}")
    # 3) episodios contados sin veredicto (flags)
    rep = f.flags()
    for k, v in rep.items():
        q50, q90, mx = v["deposit_drop_over_equity_q50_q90_max"]
        print(f"  [{k}] ventanas {v['windows']}, con pérdida "
              f"{v['loss_paths']}, bajó el depósito {v['deposit_down']}\n"
              f"    devuelto/capital propio: mediana {q50:.3f}, 90% {q90:.3f}, "
              f"máx {mx:.3f}\n    sobre 10/25/50% de la reserva "
              f"{'/'.join(str(v['shortfall_vs_reserve'][r]) for r in ('0.1', '0.25', '0.5'))}, "
              f"MIRR 10% inferior {v['mirr_q10'] * 100:+.2f}%")
    same = rep == sv["ledger_report"]
    print(f"  flags iguales al ledger_report guardado: {same}")
