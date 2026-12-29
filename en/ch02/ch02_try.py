"""Chapter 2, try it yourself: the make_c01 statistic (gap in
geometric real annual return) and the 10-year windows on SYNTHETIC
data.

Houses: about 2% real a year, small swings, a trend carried month to
month. Stocks: about 9% real a year, large swings. Not real data, so
the numbers differ from the main book; compare only the shape
(interval width, window count, share of losing windows).
"""
import numpy as np

N, PER, L, B = 307, 12, 12.0, 1999
g = np.random.default_rng(20261219)

cpi = 0.0021 + 0.002 * g.standard_normal(N)     # about 2.5% a year
e = np.empty(N); e[0] = 0.0
for t in range(1, N):     # smooth series: keeps 0.8 of last month
    e[t] = 0.8 * e[t - 1] + 0.2 * 0.012 * g.standard_normal()
house = (1 + cpi) * np.exp(0.02 / 12 + e - e.mean()) - 1
stock = (1 + cpi) * np.exp(0.09 / 12 - 0.5 * 0.065 ** 2
                           + 0.065 * g.standard_normal(N)) - 1
# make_c01 column order: [comparators..., CPI, houses...]
X = np.column_stack([stock, cpi, house])


def stat(Z):
    """Same formula as q1a.make_c01.stat: mean real log return x 12
    -> expm1; cell = house minus comparator."""
    lr = np.log1p(Z) - np.log1p(Z[..., 1:2])
    gg = np.expm1(PER * lr.mean(-2))
    return gg[..., 2] - gg[..., 0], gg


d, gg = stat(X)
ar = 12 * (np.c_[stock, house] - cpi[:, None]).mean(0)
print(f"Geometric real a year: stocks {gg[0] * 100:+.2f}%, "
      f"houses {gg[2] * 100:+.2f}% -> gap d = {d * 100:+.2f} pp")
print(f"Arithmetic real a year: stocks {ar[0] * 100:+.2f}%, "
      f"houses {ar[1] * 100:+.2f}%  "
      "(the volatile asset is inflated more)")

# s from the stationary bootstrap (same rule as core8.sb_index)
new = g.random((B, N)) < 1 / L; new[:, 0] = True
st = g.integers(0, N, (B, N)); idx = np.empty((B, N), int)
for b in range(B):
    pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
    idx[b] = (st[b][pos][bid] + np.arange(N) - pos[bid]) % N
D, _ = stat(X[idx])
s = D.std(ddof=1)
print(f"Bootstrap s = {s * 100:.2f} pp, one-cell interval (1.96) "
      f"[{(d - 1.96 * s) * 100:+.2f}, {(d + 1.96 * s) * 100:+.2f}]")
print("As part of a nine-cell family (engine c = 2.635) "
      f"[{(d - 2.635 * s) * 100:+.2f}, {(d + 2.635 * s) * 100:+.2f}]")

# 10-year (120-month) windows: same as run9.describe,
# rolling(120).mean() x 12 -> expm1
lr = np.log1p(np.c_[house, stock]) - np.log1p(cpi)[:, None]
cs = np.vstack([np.zeros(2), np.cumsum(lr, 0)])
roll = np.expm1((cs[120:] - cs[:-120]) / 120 * 12)
print(f"Number of 10-year windows = {len(roll)} (= 307 - 120 + 1)")
for k, nm in enumerate(("Houses", "Stocks")):
    r = roll[:, k]
    print(f"  {nm}: losing windows {np.mean(r < 0):.0%}, "
          f"10th pct {np.quantile(r, .1) * 100:+.1f}%, "
          f"median {np.median(r) * 100:+.1f}%, "
          f"90th pct {np.quantile(r, .9) * 100:+.1f}%")
over = 1 - 1 / 120
print(f"Share of months two neighbouring windows have in common = "
      f"{over:.3f} -> 188 windows are not independent")
print(f"Independent 10-year spans: at most {N // 120}")
