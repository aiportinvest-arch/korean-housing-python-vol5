# ch09_real.py - Capítulo 9, datos reales: los nueve hogares de
# q1b_ib.make_c09 (HHFam) sobre el panel congelado kr_1bi.
# (1) recalcula 15 estimaciones d por hogar, compara con el resultado bfix
#     guardado, cuenta ventanas en el piso (floor_count)
# (2) s con B=199 (registrado 4,999), intervalos en aversión 4
#     con la c calibrada guardada (tabla 9-1)
# (3) celdas con estimación positiva (tabla 9-2), signos de las 135
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_ib as QB

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
BF = ROOT / "book9_realestate/results9_gcp/bfix/results9/bfix_1b_i_b"
MN = ROOT / "book9_realestate/results9_gcp/1b_ib_ii/results9/main_1b_i_b"
pos, allsign, t0 = [], [], time.time()
print("por hogar: capital en la casa, LTV, V/D/F, máx |d-guardado|,\n"
      "ventanas en piso (guardado), c usada; después gamma=4 al 5/10/20%\n"
      "[intervalo: c guardada x s de B=199]")
for hs in QB.HS:
    for ltv in QB.LTV:
        f = QB.make_c09(df, "kr", hs, ltv)
        tag = f"C09_kr_h{int(hs*100)}_l{int(ltv*100)}"
        sv = json.loads((BF / tag / "main.json").read_text(encoding="utf-8"))
        fl_saved = json.loads((MN / tag / "main.json").read_text(encoding="utf-8")).get("nw_floor_windows")
        d = np.asarray(f.stat(f.X))
        D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), 199, f.L, K.rng_for(f.q, 0))]))
        s = D.std(0, ddof=1); c = sv["c_used"]
        cells = []
        for w in QB.W3:
            i = f.cells.index(f"g4.0-w{w}")
            cells.append(f"{d[i]*100:+.2f}[{(d[i]-c*s[i])*100:+.2f},{(d[i]+c*s[i])*100:+.2f}]")
        print(f"{hs:.0%} {ltv:>3.0%}  {f.V:.2f}/{f.D:.2f}/{f.F:.2f}   {np.max(np.abs(d-np.array(sv['d']))):.1e}       "
              f"{f.floor_count()}({fl_saved})        {c:.3f}  " + " ".join(cells))
        lab = [("mejor" if d[i] - c * s[i] >= 0.0025 else
                "peor" if d[i] + c * s[i] <= -0.0025 else "incierto")
               for i in range(15)]
        assert set(sv["code"]) == {"uncertain_zero_in"}
        assert set(lab) == {"incierto"}
        for i, cname in enumerate(f.cells):
            allsign.append(np.sign(d[i]))
            if d[i] > 0:
                pos.append((hs, ltv, cname, d[i]))
print(f"\nNueve hogares x 15 celdas = {len(allsign)} celdas, todas "
      f"'inciertas'\n(código guardado y etiqueta recalculada). "
      f"{time.time()-t0:.1f} s")
print(f"Celdas con estimación positiva: {len(pos)} (tabla 9-2):")
for hs, ltv, cname, v in pos:
    print(f"  casa {hs:.0%}, LTV {ltv:.0%}  {cname}  {v*100:+.3f} pp")
f = QB.make_c09(df, "kr", 0.7, 0.6)
print(f"Casa 70%, LTV 60%: valor de la casa V = {f.V:.2f}, financiero "
      f"F = {f.F:.2f}\n  exposición con 10% de fondo inmobiliario "
      f"{f.V + 0.1 * f.F:.3f} (= {(f.V + 0.1 * f.F)*100:.1f}%)")
Hd, phi = K.desmooth(f.X[:, 3])
r6040 = 0.6 * f.X[1:, 0] + 0.4 * f.X[1:, 1]
print(f"Nota: correlación de rendimientos mensuales, deptos. capital sin"
      f"\n  suavizado (phi {float(phi):.3f}) y 60/40 = "
      f"{np.corrcoef(Hd, r6040)[0, 1]:+.3f}")
