# ch08_real.py - Capítulo 8, datos reales (1): corre q1a.event_stats en las
# tres ventanas coreanas de q1a.EVENTS y
# compara con C08_events guardado (descriptive.json, paquete 1a).
# También la caída del índice sin suavizado en las mismas ventanas.
import json, os, sys
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1a as Q

FZ = ROOT / "book9_realestate/data9/frozen"
kr = pd.read_csv(FZ / "kr_m.csv", index_col=0, parse_dates=True)
kh = pd.read_csv(FZ / "kr_h_long.csv", index_col=0, parse_dates=True)
saved = json.loads((ROOT / "book9_realestate/results9_gcp/1a/results9/main_1a/descriptive.json").read_text(encoding="utf-8"))["C08_events"]
src = {"kr_house_only": (kh, ["H_CAP_APT"]), "kr_m": (kr, ["H_CAP_APT", "KR_EQ", "KR_BOND"])}
NAME = {"H_CAP_APT": "Dep. cap.", "KR_EQ": "KOSPI", "KR_BOND": "KTB"}
print(f"kr_m {kr.index[0]:%Y-%m}..{kr.index[-1]:%Y-%m}"
      f" ({len(kr)} meses), kr_h_long {kh.index[0]:%Y-%m}.."
      f"{kh.index[-1]:%Y-%m} ({len(kh)} meses)")
for ev in ("KR_1997", "KR_2008", "KR_2022"):
    s, a, b = Q.EVENTS[ev]
    dfe, cols = src[s]
    z = dfe.loc[a:b]
    out = Q.event_stats(dfe, cols, a, b)
    print(f"\n{ev}: datos {s}, ventana {a}..{b or 'fin'}"
          f" ({len(z)} meses)")
    for c in cols:
        o, sv = out[c], saved[ev][c]
        same = (abs(o["maxdd"] - sv["maxdd"]) < 1e-12 and o["periods_to_trough"] == sv["periods_to_trough"]
                and o["periods_trough_to_recover"] == sv["periods_trough_to_recover"])
        w = np.cumprod(1 + z[c].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
        it = int(np.argmin(w / pk - 1)); ip = int(np.argmax(w[: it + 1] >= pk[it] - 1e-15)) if pk[it] > 1 else -1
        peak = z.index[ip].strftime("%Y-%m") if ip >= 0 else "inicio"
        rec = o["periods_trough_to_recover"]
        print(f"  {NAME[c]:<9} caída {o['maxdd']*100:6.1f}%"
              f"  inicio-fondo {o['periods_to_trough']:>2} meses\n"
              f"      pico {peak}, fondo {z.index[it]:%Y-%m}, "
              f"recup. {('ninguna' if rec is None else f'{rec} meses')},"
              f" =guardado {same}")

# mismas ventanas con el índice sin suavizado (phi de la muestra completa)
print("\nÍndice de deptos. región capital sin suavizado, mismas ventanas"
      " (nominal):")
for ev, (s, a, b) in [(e, Q.EVENTS[e]) for e in ("KR_1997", "KR_2008", "KR_2022")]:
    base = kh if s == "kr_house_only" else kr
    r = base["H_CAP_APT"].values
    ds, phi = K.desmooth(r)
    sd = pd.Series(ds, index=base.index[1:])
    w = np.cumprod(1 + sd.loc[a:b].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
    print(f"  {ev}: phi = {float(phi):.3f}, índice "
          f"{saved[ev]['H_CAP_APT']['maxdd']*100:.1f}% -> sin suavizado "
          f"{(w/pk-1).min()*100:.1f}%")
