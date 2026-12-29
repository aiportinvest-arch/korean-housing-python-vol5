# ch08_try.py - Chapter 8, try it yourself (synthetic data).
# (1) q1a.event_stats, copied as is, on a made-up 72-month window.
#
# (2) the 'top 25% inflation' flag of q1b_ib.c08_X and the two
#     InflFam statistics (a), (b) on 307 made-up months.
# Every number is synthetic, drawn at random.
import numpy as np
import pandas as pd


def event_stats(df, cols, start, end):     # q1a.py 208-216 as is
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
# stock: 9-month crash and rebound / house: smooth (phi 0.8),
# slow to fall, long at the bottom
eq = np.r_[np.full(6, 0.01), np.full(9, -0.065), np.full(81, 0.017)] + 0.02 * g.standard_normal(96)
shock = np.r_[np.full(6, 0.004), np.full(20, -0.012), np.full(70, 0.003)] + 0.004 * g.standard_normal(96)
hp = np.empty(96); hp[0] = shock[0]
for t in range(1, 96):
    hp[t] = 0.8 * hp[t - 1] + 0.2 * shock[t]
df = pd.DataFrame({"HOUSE": hp, "EQ": eq}, index=idx)
ev = event_stats(df, ["HOUSE", "EQ"], "2000-04", "2005-12")
for c, nm in (("HOUSE", "house"), ("EQ", "stock")):
    o = ev[c]; r = o["periods_trough_to_recover"]
    print(f"(1) {nm}: max drawdown {o['maxdd']*100:.1f}%,"
          f" start to trough {o['periods_to_trough']} mo, "
          f"trough to recovery {'none' if r is None else str(r) + ' mo'}")

# (2) flag: 12-month log CPI (this month included) >= 75th pct
N = 307
cpi = 0.0022 + 0.0018 * g.standard_normal(N)
cpi[80:100] += 0.003; cpi[130:150] += 0.002
cpi[250:270] += 0.004                  # three high-inflation spells
lc = np.log1p(cpi); c12 = np.full(N, np.nan)
cs = np.concatenate([[0.0], np.cumsum(lc)]); c12[11:] = cs[12:] - cs[:-12]
thr = np.nanquantile(c12, 0.75)
flag = (c12 >= thr).astype(float)
print(f"(2) cutoff (12-month inflation) {np.expm1(thr)*100:.2f}%, "
      f"flagged months {int(flag.sum())} of {N} "
      f"({flag.sum()/np.isfinite(c12).sum()*100:.1f}% of "
      f"{int(np.isfinite(c12).sum())} usable)")
runs = np.diff(np.r_[0, flag, 0])
print(f"    flagged runs (unbroken blocks) = {int((runs == 1).sum())}")

# a house that follows only 30% of inflation
house = 0.002 + 0.006 * g.standard_normal(N) + 0.3 * (cpi - cpi.mean())
cash = 0.0025 + 0.0005 * g.standard_normal(N)
n = flag.sum()
mh = ((np.log1p(house) - lc) * flag).sum() / n
mc = ((np.log1p(cash) - lc) * flag).sum() / n
print(f"    (a) real house total return in flagged months (a year)\n"
      f"        = expm1(12 x {mh*100:.3f}%) = {np.expm1(12*mh)*100:+.2f}%"
      "  (yardstick 0)")
print(f"    (b) house - deposits = {np.expm1(12*mh)*100:+.2f}"
      f" - ({np.expm1(12*mc)*100:+.2f})"
      f" = {(np.expm1(12*mh)-np.expm1(12*mc))*100:+.2f} pp"
      "  (yardstick 1 pp)")
print(f"    real house return, all months (a year) = "
      f"{np.expm1(12*np.mean(np.log1p(house)-lc))*100:+.2f}%")
