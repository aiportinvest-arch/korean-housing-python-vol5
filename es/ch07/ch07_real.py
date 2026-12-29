# ch07_real.py: capítulo 7, datos reales. Llama a q1b_i.make_c06 (CEFam)
# en solo lectura sobre los datos congelados kr_1bi.
# (1) recalcula las 60 estimaciones d y las compara con el resultado bfix
#     guardado (main.json)
# (2) bootstrap con B=199 (completo 4,999) para el error estándar s y
#     rehace intervalos y etiquetas con la c calibrada guardada
# (3) estimaciones de la familia de pérdida por elegir (regret=True) y las
#     cotas guardadas (regret.json): rehace la tabla 7-2
import json, os, sys, time
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Defina la variable de entorno AIPORT_ROOT (raíz de la aplicación)."); sys.exit(1)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book9_realestate" / "engine9"))
import numpy as np, pandas as pd
import core9 as K, q1b_i as Q

df = pd.read_csv(ROOT / "book9_realestate/data9/frozen/kr_1bi.csv", index_col=0, parse_dates=True)
RES = ROOT / "book9_realestate/results9_gcp"
saved = json.loads((RES / "bfix/results9/bfix_1b_i_a/C06_kr/main.json").read_text(encoding="utf-8"))
f = Q.make_c06(df, "kr")
print(f"datos {df.index[0]:%Y-%m}..{df.index[-1]:%Y-%m} ({len(df)} meses),"
      f" familia {f.name}, {len(f.cells)} celdas, bloque medio L={f.L}")
ph = K.phi_hat(df["P_H_CAP_APT"].values)
print(f"deptos. capital, autocorrelación de orden 1 del índice = {ph:.3f}")

d = np.asarray(f.stat(f.X))
dif = np.max(np.abs(d - np.array(saved["d"])))
print(f"(1) estimaciones, recalculadas vs guardadas, máx. dif. = {dif:.2e}")

t0 = time.time(); B = 199
g = K.rng_for(f.q, 0)
D = np.asarray(f.stat(f.X[K.sb_index(len(f.X), B, f.L, g)]))
s = D.std(0, ddof=1); s_saved = np.array(saved["s"])
c = saved["c_used"]
J = K.judge9(d, D, f.yard)
print(f"(2) B={B} bootstrap {time.time() - t0:.1f} s. razón de s (nueva/guardada)"
      f" mediana {np.median(s / s_saved):.3f},"
      f" rango {np.min(s / s_saved):.3f} a {np.max(s / s_saved):.3f}")
print(f"    c guardadas: c_boot {saved['c_boot']:.3f}, c_cal {saved['c_cal']:.3f},"
      f" usada {c:.3f} / este B={B} c_boot {J['c']:.3f}")
print("    g    w     d(pp)   c guard. x s nueva   intervalo guardado  etiqueta")
for gg in ("1.0", "2.0", "4.0", "6.5"):
    for w in ("0.05", "0.2"):
        i = f.cells.index(f"g{gg}-w{w}")
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        lab = ("mejor" if lo >= f.yard[i] else
               "peor" if hi <= -f.yard[i] else "incierto")
        print(f"    {gg:<4} {float(w)*100:>3.0f}%  {d[i]*100:+.2f}   [{lo*100:+.2f}, {hi*100:+.2f}]           "
              f"[{saved['lo'][i]*100:+.2f}, {saved['hi'][i]*100:+.2f}]   {lab}")
codes = {}
for k in J["code"]:
    codes[k] = codes.get(k, 0) + 1
print(f"    códigos de 60 celdas con c propia (B={B}): {codes}"
      f" / guardados: {set(saved['code'])}")

fr = Q.make_c06(df, "kr", regret=True)
r = np.asarray(fr.stat(fr.X))
rs = json.loads((RES / "bfix/results9/bfix_1b_i_a/C06r_kr/regret.json").read_text(encoding="utf-8"))
print(f"(3) familia de pérdida {len(fr.cells)} celdas, dif. máx. vs guardadas:"
      f" {np.max(np.abs(r - np.array(rs['regret']))):.2e}")
print(f"    c_up guardada = {rs['c_up']:.3f}, cobertura {rs['coverage']['cover_rate']:.3f}"
      f"\n    por aversión al riesgo {rs['coverage']['cover_rate_by_gamma']},"
      f" publicable {rs['verdict_valid']}")
print("    Tabla 7-2 rehecha: pérdida estimada / cota superior U (pp al año)")
print("    γ     " + "".join(f"{w:>14}" for w in ("0%", "5%", "10%", "15%", "20%")))
for gg in ("1.0", "2.0", "4.0", "6.5"):
    row = []
    for w in ("0.0", "0.05", "0.1", "0.15", "0.2"):
        i = fr.cells.index(f"g{gg}-w{w}")
        row.append(f"{r[i]*100:5.2f}/{rs['upper'][i]*100:5.2f}")
    print(f"    {gg:<5}" + "".join(f"{x:>14}" for x in row))
U = np.array(rs["upper"])
print(f"    celdas con cota < vara 0.25 pp: {int((U < 0.0025).sum())}/75,"
      f" cota más baja {U.min()*100:.2f} pp")
