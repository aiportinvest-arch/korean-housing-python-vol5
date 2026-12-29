"""Chapter 1, try it yourself: stationary bootstrap + family max-T
verdict rewritten from scratch (SYNTHETIC data).

No engine import (core8.sb_index, core8.judge, core9.judge9): the
same formulas in numpy. 307 fake months, three cells (annual gap
about +3 pp, 0, -0.2 pp), yardstick 0.5 pp; then false labels are
counted in fake worlds where every true gap is 0. A few seconds.
"""
import numpy as np

N, L, B, YARD = 307, 12.0, 999, 0.005
g = np.random.default_rng(20261219)


def sb_index(n, B, L, rng):
    """Stationary bootstrap indices (B, n): a new block with
    probability 1/L each month, else the next month (wraps)."""
    new = rng.random((B, n)) < 1.0 / L
    new[:, 0] = True
    starts = rng.integers(0, n, size=(B, n))
    out = np.empty((B, n), dtype=np.int64)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (starts[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out


def judge(d, D, yard):
    """Family max-T: c = 95% quantile (higher) of the row maximum of
    |D - median|/s. Label when |d| - c*s >= yardstick."""
    s = D.std(0, ddof=1)
    Mx = (np.abs(D - np.median(D, 0)) / s).max(1)
    c = float(np.quantile(Mx, 0.95, method="higher"))
    lab = np.where(np.abs(d) - c * s >= yard, np.sign(d), 0)
    lab = lab.astype(int)
    code = ["improve" if l == 1 else "worsen" if l == -1 else
            ("uncertain_zero_in" if lo <= 0 <= hi
             else "uncertain_below_yard")
            for l, lo, hi in zip(lab, d - c * s, d + c * s)]
    return c, s, lab, code


def stat(Z):
    """Cell = geometric annual return of columns 1..3 minus that of
    column 0 (second-to-last axis = months)."""
    g_ = np.expm1(12 * np.log1p(Z).mean(-2))
    return g_[..., 1:] - g_[..., :1]


def make_world(rng, shifts):
    """Four monthly return columns with a common factor.
    shifts = annual gap against the comparator (column 0)."""
    f = rng.standard_normal(N) * 0.02
    Z = np.empty((N, 4))
    Z[:, 0] = 0.004 + f + rng.standard_normal(N) * 0.01
    for k, sh in enumerate(shifts, 1):
        Z[:, k] = 0.004 + sh / 12 + f + rng.standard_normal(N) * 0.01
    return Z


X = make_world(g, (0.03, 0.0, -0.002))
d = stat(X)
D = stat(X[sb_index(N, B, L, g)])
c, s, lab, code = judge(d, D, YARD)
print("Synthetic data, 307 months, 3 cells, yardstick 0.5 pp a year,",
      B, "histories")
print("Point estimates (annual):", np.round(d, 4).tolist())
print(f"Family critical value c = {c:.3f}  "
      "(normal approximation for one cell: 1.96)")
for i in range(3):
    print(f"  cell {i}: interval [{d[i] - c * s[i]:+.4f}, "
          f"{d[i] + c * s[i]:+.4f}]  label {lab[i]:+d}  code {code[i]}")

# block length actually drawn: should be close to L
idx = sb_index(N, 200, L, g)
jumps = ((np.diff(idx, axis=1) != 1)
         & ~((idx[:, :-1] == N - 1) & (idx[:, 1:] == 0)))
print(f"Mean block length (200 histories): "
      f"{N * 200 / (jumps.sum() + 200):.1f} months (setting L = {L:.0f})")

# null worlds: true gap 0 in all three cells. One new history per
# world, then the same verdict.
R, Bn = 200, 299
ev = 0
for r in range(R):
    gr = np.random.default_rng([20261219, 1000, r])
    Xr = make_world(gr, (0.0, 0.0, 0.0))
    dr = stat(Xr); Dr = stat(Xr[sb_index(N, Bn, L, gr)])
    ev += int(np.any(judge(dr, Dr, YARD)[2] != 0))
print(f"Null worlds {R} (B={Bn}) with at least one false family "
      f"label: {ev} ({ev / R:.1%})")
print("Engine rule: more than 33 of 500 worlds (6.6%) is an anomaly"
      f" -> at this scale {33 / 500 * R:.1f} worlds")

# where 33/500 comes from: probability of more than the cut when the
# true false-label rate is exactly 5%
from math import comb
for R_, cut in ((500, 33), (200, 15)):
    tail = sum(comb(R_, k) * 0.05 ** k * 0.95 ** (R_ - k)
               for k in range(cut + 1, R_ + 1))
    print(f"Binomial(R={R_}, p=0.05): P(more than {cut}) = {tail:.3f}"
          f"  (mean {R_ * 0.05:.0f})")
