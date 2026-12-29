"""Capítulo 1, motor real: importa core9 (el motor de veredictos
sellado) en solo lectura, muestra las bandas de semillas y repite
el veredicto principal C01 sobre los datos congelados.

Entorno: AIPORT_ROOT (raíz de la app), PYTHONDONTWRITEBYTECODE=1,
NUMBA_CACHE_DIR (carpeta temporal). No escribe nada en la carpeta
del motor. Los números se comparan con el main.json guardado.
"""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina antes AIPORT_ROOT (raíz de la app)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
B9 = ROOT / "book9_realestate"
sys.path.insert(0, str(B9 / "engine9"))

import hashlib       # noqa: E402
import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402
import core9 as K    # noqa: E402  (core9 loads core8 itself)
import q1a as Q      # noqa: E402

print("Constantes: BASE_SEED", K.BASE_SEED, "| B_MAIN", K.B_MAIN,
      "| B_NULL", K.B_NULL, "| R_NULL", K.R_NULL, "| LONG", K.LONG)
print("Constantes: PHI_CAP", K.PHI_CAP, "| R_FLOOR", K.R_FLOOR,
      "| SEED_NULL", K.SEED_NULL, "| SEED_LONG", K.SEED_LONG)

# 1) bandas: misma pregunta q=41, otra muestra s -> otro flujo
print("\n[semillas] primeros tres números de rng_for(q, s, world, rep)")
for lab, args in (("veredicto principal s=0", (41, 0)),
                  ("nula T0 celda 0 (1000+100)", (41, 1100, 0, 0)),
                  ("calibración c_cal (2000)", (41, 2000, 0, 0)),
                  ("validación (3000)", (41, 3000, 0, 0)),
                  ("trayectoria larga (9000)", (41, 9000))):
    print(f"  {lab:<26}",
          np.round(K.rng_for(*args).random(3), 6).tolist())
print("  los mismos argumentos repiten los valores:",
      np.allclose(K.rng_for(41, 0).random(3),
                  K.rng_for(41, 0).random(3)))

# 2) índices del bootstrap estacionario (307 meses, L=12)
idx = K.sb_index(307, 1999, 12.0, K.rng_for(41, 0))
cont = ((np.diff(idx, axis=1) == 1)
        | ((idx[:, :-1] == 306) & (idx[:, 1:] == 0)))
print(f"\n[sb_index] forma {idx.shape}, fracción de meses que siguen "
      f"{cont.mean():.4f} (se espera 1 - 1/12 = {1 - 1 / 12:.4f})")

# 3) veredicto C01, mismos argumentos que run9.families_1a
kr = pd.read_csv(B9 / "data9" / "frozen" / "kr_m.csv", index_col=0,
                 parse_dates=True)   # igual que data9.load
cols = ["KR_EQ", "KR_BOND", "CASH", "CPI",
        "H_CAP_APT", "H_NONCAP_APT", "H_DETACHED"]
f = Q.make_c01("C01_kr", 41, 1, kr[cols].values, 3, 3, 12, 12.0)
print(f"\n[C01_kr] muestra {kr.index[0]:%Y-%m} a {kr.index[-1]:%Y-%m},"
      f" {len(kr)} meses, {len(f.cells)} celdas, vara {f.yard[0]}")
J = f.main(B=K.B_MAIN, s=0)
saved = json.loads(
    (B9 / "results9_gcp/1a/results9/main_1a/C01_kr/main.json")
    .read_text(encoding="utf-8"))
names = [f"{h}-{a}" for h in ("Capital", "No cap.", "Unifam.")
         for a in ("KOSPI", "KTB", "Depósito")]
for i, nm in enumerate(names):
    print(f"  {nm:<17} d {J['d'][i] * 100:+6.2f}  "
          f"[{J['lo'][i] * 100:+6.2f}, {J['hi'][i] * 100:+6.2f}]  "
          f"{J['code'][i]}")
print(f"  valor crítico de familia c = {J['c']:.4f}  "
      f"(guardado {saved['c']:.4f})")
dif = max(abs(a - b) for k in ("d", "s", "lo", "hi")
          for a, b in zip(J[k], saved[k]))
print(f"  mayor diferencia con d, s, lo, hi guardados: {dif:.2e}, "
      f"códigos iguales {J['code'] == saved['code']}")

# 4) revisión del sello, como seal9.verify, en solo lectura
rec = json.loads(
    (B9 / "prereg9/SEAL_1a_v1.json").read_text(encoding="utf-8"))
now = {}
for rel in rec["files"]:
    p = (B9.parent / rel if rel.startswith("book8_")
         else B9 / rel)                        # misma regla que seal9._path
    now[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
bad = [k for k in rec["files"] if rec["files"][k] != now[k]]
canon = "\n".join(f"{v}  {k}" for k, v in sorted(now.items()))
print(f"\n[sello 1a] sellado {rec['sealed_utc']}, {len(rec['files'])} "
      f"archivos, con huella distinta: {bad or 'ninguno'}")
print("  huella del paquete recalculada "
      f"{hashlib.sha256(canon.encode()).hexdigest()[:16]}... / "
      f"registrada {rec['seal_sha256'][:16]}...")
