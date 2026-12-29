"""Chapter 4, try it (synthetic data, numpy only). No original engine.
(1) MIRR by hand, section 4.3 of the main book
(2) return per risk by LTV on a made-up price path, with a tax-free
    cut-down version of the _win ledger
(3) replication arithmetic (B_MAIN // 5)
(4) how far the max-T critical value moves when only B changes."""
import numpy as np

# (1) pay KRW 200M, add 5M a year for 10 years, get 300M. Deposits 3%.
dep = 0.03
pv_extra = sum(5e6 / (1 + dep) ** t for t in range(1, 11))
pv_neg = 2e8 + pv_extra
mirr = (3e8 / pv_neg) ** (1 / 10) - 1
print(f"(1) discounted extra payments KRW {pv_extra:,.0f}, total paid in"
      f" {pv_neg / 1e6:.1f}M, MIRR {100 * mirr:.2f}%"
      f" / price alone {100 * ((3 / 2) ** 0.1 - 1):.2f}%")

# (2) made-up monthly data: true return smoothed with phi=0.77,
#     rent yield, deposits, inflation, loan rate
g = np.random.default_rng(4)
n = 306
true = 0.004 + 0.012 * g.standard_normal(n)
idx = np.empty(n); idx[0] = true[0]
for t in range(1, n):
    idx[t] = 0.77 * idx[t - 1] + 0.23 * true[t]
cash = np.full(n, 0.03 / 12); cpi = np.full(n, 0.02 / 12)
rate = 4.0 + 1.5 * np.sin(np.arange(n) / 40)   # loan rate, 2.5 to 5.5%
ry = np.full(n, 0.035)                         # gross rent yield (a year)


def desmooth(r):
    a, b = r[1:] - r[1:].mean(), r[:-1] - r[:-1].mean()
    phi = (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())
    return (r[1:] - phi * r[:-1]) / (1 - phi)


p = desmooth(idx); ry, cash, cpi, rate = ry[1:], cash[1:], cpi[1:], rate[1:]
lcpi = np.concatenate([[0.0], np.cumsum(np.log1p(cpi))])


def window_mirr(s, H, ltv, acq=0.02, sale=0.01, maint=0.025, vac=0.08, mgmt=0.30, htax=0.002):
    V = 1.0; D = ltv; C = 1.0
    pv_neg = 1 + acq - D; fv_pos = 0.0
    for k in range(H):
        t = s + k
        V *= 1 + p[t]; C *= 1 + cash[t]
        f = V * ry[t] / 12 * (1 - vac) * (1 - mgmt) - V * (maint + htax) / 12
        if D > 0:
            i = rate[t] / 1200; rem = 360 - k
            pmt = D * i / (1 - (1 + i) ** (-rem)); D -= pmt - D * i; f -= pmt
        if f >= 0: fv_pos += f / C
        else: pv_neg += -f / C
    term = V * (1 - sale) - D
    if term >= 0: fv_pos += term / C
    else: pv_neg += -term / C
    m = (fv_pos * C / pv_neg) ** (12 / H) - 1
    return (1 + m) / np.exp((lcpi[s + H] - lcpi[s]) * 12 / H) - 1, term < 0


H = 120; starts = range(0, len(p) - H)
print(f"(2) {len(p)} months after unsmoothing, {len(starts)} 10-year windows")
base = None
for ltv in (0.0, 0.4, 0.6, 0.7):
    res = [window_mirr(s, H, ltv) for s in starts]
    x = np.array([r[0] for r in res]); under = sum(r[1] for r in res)
    rr = x.mean() / x.std(ddof=1); base = rr if base is None else base
    print(f"   LTV {int(ltv * 100):2d}%: MIRR mean {100 * x.mean():+.2f}%,"
          f" std {100 * x.std(ddof=1):.2f}%,"
          f" per risk {rr:+.2f}, diff {rr - base:+.2f}, underwater {under}")

# (3) replication arithmetic
for bm in (1999, 4999):
    print(f"(3) B_MAIN = {bm} -> 1b-ii main verdict replications {bm // 5}")

# (4) family max-T critical value: same sample and seeds, only B changes
#     (synthetic, 6 cells, correlation 0.8)
cov = 0.8 * np.ones((6, 6)) + 0.2 * np.eye(6)
X = g.multivariate_normal(np.zeros(6), cov, size=185)
for B in (399, 999, 4999):
    cs = []
    for seed in range(20):
        r = np.random.default_rng(seed)
        D = np.stack([X[r.integers(0, len(X), len(X))].mean(0) for _ in range(B)])
        s = D.std(0, ddof=1); Mx = (np.abs(D - np.median(D, 0)) / s).max(1)
        cs.append(np.quantile(Mx, 0.95, method="higher"))
    print(f"(4) B = {B:4d}: c over 20 seeds {min(cs):.3f} to {max(cs):.3f}"
          f" (std {np.std(cs):.3f})")
