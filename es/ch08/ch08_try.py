# ch08_try.py - Capítulo 8, pruébelo (datos sintéticos).
# (1) q1a.event_stats, copiada tal cual, sobre una ventana inventada de
#     72 meses.
# (2) la marca del '25% de inflación más alta' de q1b_ib.c08_X y los dos
#     estadísticos InflFam (a), (b) sobre 307 meses inventados.
# Todos los números son sintéticos, sorteados al azar.
import numpy as np
import pandas as pd


def event_stats(df, cols, start, end):     # q1a.py 208-216 tal cual
    z = df.loc[start:end]
    out = {}
    for c in cols:
        w = np.cumprod(1 + z[c].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
        dd = w / pk - 1; it = int(np.argmin(dd))
        prior = pk[it]; rec = next((k - it for k in range(it, len(w)) if w[k] >= prior), None)
        out[c] = {"maxdd": float(dd.min()), "periods_to_trough": it, "periods_trough_to_recover": rec}
    return out


g = np.random.default_rng(8)
idx = pd.period_range("2000-01", periods=96, freq="M").to_timestamp("M")
# acción: caída y rebote de 9 meses / casa: suave (phi 0.8),
# lenta al caer, larga en el fondo
eq = np.r_[np.full(6, 0.01), np.full(9, -0.065), np.full(81, 0.017)] + 0.02 * g.standard_normal(96)
shock = np.r_[np.full(6, 0.004), np.full(20, -0.012), np.full(70, 0.003)] + 0.004 * g.standard_normal(96)
hp = np.empty(96); hp[0] = shock[0]
for t in range(1, 96):
    hp[t] = 0.8 * hp[t - 1] + 0.2 * shock[t]
df = pd.DataFrame({"HOUSE": hp, "EQ": eq}, index=idx)
ev = event_stats(df, ["HOUSE", "EQ"], "2000-04", "2005-12")
for c, nm in (("HOUSE", "casa"), ("EQ", "acción")):
    o = ev[c]; r = o["periods_trough_to_recover"]
    print(f"(1) {nm}: caída máxima {o['maxdd']*100:.1f}%,"
          f" inicio a fondo {o['periods_to_trough']} meses, "
          f"fondo a recup. {'ninguna' if r is None else str(r) + ' meses'}")

# (2) marca: CPI log de 12 meses (incluido este mes) >= percentil 75
N = 307
cpi = 0.0022 + 0.0018 * g.standard_normal(N)
cpi[80:100] += 0.003; cpi[130:150] += 0.002
cpi[250:270] += 0.004                  # tres episodios de inflación alta
lc = np.log1p(cpi); c12 = np.full(N, np.nan)
cs = np.concatenate([[0.0], np.cumsum(lc)]); c12[11:] = cs[12:] - cs[:-12]
thr = np.nanquantile(c12, 0.75)
flag = (c12 >= thr).astype(float)
print(f"(2) corte (inflación 12 meses) {np.expm1(thr)*100:.2f}%, "
      f"meses marcados {int(flag.sum())} de {N} "
      f"({flag.sum()/np.isfinite(c12).sum()*100:.1f}% de "
      f"{int(np.isfinite(c12).sum())} utilizables)")
runs = np.diff(np.r_[0, flag, 0])
print(f"    tramos marcados (bloques seguidos) = {int((runs == 1).sum())}")

# una casa que sigue solo 30% de la inflación
house = 0.002 + 0.006 * g.standard_normal(N) + 0.3 * (cpi - cpi.mean())
cash = 0.0025 + 0.0005 * g.standard_normal(N)
n = flag.sum()
mh = ((np.log1p(house) - lc) * flag).sum() / n
mc = ((np.log1p(cash) - lc) * flag).sum() / n
print(f"    (a) rendimiento total real en meses marcados (al año)\n"
      f"        = expm1(12 x {mh*100:.3f}%) = {np.expm1(12*mh)*100:+.2f}%"
      "  (vara 0)")
print(f"    (b) casa - depósitos = {np.expm1(12*mh)*100:+.2f}"
      f" - ({np.expm1(12*mc)*100:+.2f})"
      f" = {(np.expm1(12*mh)-np.expm1(12*mc))*100:+.2f} pp"
      "  (vara 1 pp)")
print(f"    rendimiento real de la casa, todos los meses (al año) = "
      f"{np.expm1(12*np.mean(np.log1p(house)-lc))*100:+.2f}%")
