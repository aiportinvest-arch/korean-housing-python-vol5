# Capítulo 16, corrida real 2: compara las huellas de sello (primeros
# 16 caracteres) de la pestaña de preinscripción con los registros del
# motor (prereg9/SEAL_*.json). Recalcula la regla de seal9.py (sha256
# por archivo -> líneas 'huella  ruta' ordenadas -> sha256) y verifica
# que los archivos sellados no cambiaron. Solo lectura.
# Uso: AIPORT_ROOT=<raíz de la app> python ch16_seal.py
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
    sys.exit(0)
ML = Path(os.environ["AIPORT_ROOT"])
B9 = ML / "book9_realestate"
site = json.loads((ML / "book9_web" / "data_housinglab"
                   / "seal_errata.json").read_text("utf-8"))
NAME = {"1a": "1a", "1b-la": "1b_la", "1b-i-a": "1b_i_a",
        "1b-i-b": "1b_i_b", "1b-ii": "1b_ii",
        "1b-ii v2": "1b_ii_v2", "bfix": "bfix"}


def path(rel):                  # misma regla que seal9.py
    return ML / rel if rel.startswith("book8_") else B9 / rel


print("paquete   huella del sitio = registro, recalculada; "
      "sin cambios")
for s in site["seals"]["ko"]:
    p = B9 / "prereg9" / f"SEAL_{NAME[s['bundle']]}_v1.json"
    rec = json.loads(p.read_text(encoding="utf-8"))
    files = rec["files"]
    canon = "\n".join(f"{v}  {k}"
                      for k, v in sorted(files.items()))
    again = hashlib.sha256(canon.encode()).hexdigest()
    same, missing = 0, []
    for rel, h in files.items():
        q = path(rel)
        if not q.is_file():
            missing.append(rel)
        elif hashlib.sha256(q.read_bytes()).hexdigest() == h:
            same += 1
    ok = (again == rec["seal_sha256"]
          and again[:16] == s["hash16"])
    print(f"{s['bundle']:9s} {s['hash16']} "
          f"{rec['seal_sha256'][:16]} {ok}")
    print(f"          sellado {rec['sealed_utc']}  archivos "
          f"{same}/{len(files)} iguales"
          + (f" (faltan {len(missing)})" if missing else ""))

print("tarjetas de corrección:")
for e in site["entries"]:
    if "ko" in e["editions"]:
        print(f"  sello {e['seal16']}  sellado "
              f"{e.get('sealed_utc') or e['date_utc']}")
