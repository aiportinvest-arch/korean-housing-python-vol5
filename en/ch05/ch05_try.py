"""Chapter 5, try it (synthetic data, numpy only). The formulas of
core9.phi_hat and desmooth are copied here (no engine import).
(1) hand arithmetic of section 5.1a of the main book
(2) smooth a made-up true return with phi=0.77 and undo it at four levels
(3) why the cap 0.9 on phi and the floor -95% on returns are needed
(4) does the block bootstrap bias phi-hat downward?"""
import numpy as np

PHI_CAP, R_FLOOR = 0.9, -0.95


def phi_hat(r):
    a, b = r[1:] - r[1:].mean(), r[:-1] - r[:-1].mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def desmooth(r, phi):
    phi = min(phi, PHI_CAP)
    return np.maximum((r[1:] - phi * r[:-1]) / (1 - phi), R_FLOOR), phi


def maxdd(r):
    w = np.cumprod(1 + r); return float((w / np.maximum.accumulate(w) - 1).min())


# (1) by hand
for now in (1.2, 0.5):
    print(f"by hand: this month {now}%, last month 1.0%, phi = 0.77"
          f" -> {(now - 0.77 * 1.0) / 0.23:.2f}%")

# (2) made-up index: true monthly mean 0.4%, std 3%, smoothed by phi=0.77
g = np.random.default_rng(5)
n = 307
true = 0.004 + 0.03 * g.standard_normal(n)
idx = np.empty(n); idx[0] = true[0]
for t in range(1, n):
    idx[t] = 0.77 * idx[t - 1] + 0.23 * true[t]
ph = phi_hat(idx); se = np.sqrt((1 - ph ** 2) / n)
print(f"phi-hat = {ph:.3f}, std error {se:.3f}, 95% upper phi = {ph + 1.96 * se:.3f}")
v0 = None
for lab, p in (("phi=0", 0.0), ("half", ph / 2), ("phi-hat", ph),
               ("upper95", ph + 1.96 * se)):
    d, used = desmooth(idx, p)
    v = d.std(ddof=1) * np.sqrt(12); v0 = v if v0 is None else v0
    print(f"  {lab:7s}: vol {100 * v:5.2f}% (x{v / v0:.2f}),"
          f" AC1 after {phi_hat(d):+.2f}, "
          f"max DD {100 * maxdd(d):+.1f}%, mean {100 * d.mean():.3f}%")
print(f"true return: annual vol {100 * true[1:].std(ddof=1) * np.sqrt(12):.2f}%,"
      f" mean {100 * true[1:].mean():.3f}% (for comparison)")

# (3) when phi is near 1: the multiplier 1/(1-phi) and the floor
for p in (0.5, 0.77, 0.9, 0.95, 0.99):
    used = min(p, PHI_CAP)
    d = np.maximum((idx[1:] - used * idx[:-1]) / (1 - used), R_FLOOR)
    raw = (idx[1:] - p * idx[:-1]) / (1 - p)
    print(f"  phi asked {p:.2f} -> used {used:.2f}: 1/(1-phi) = {1 / (1 - used):5.1f},"
          f" vol {100 * d.std(ddof=1) * np.sqrt(12):6.2f}%,"
          f" no cap {100 * raw.std(ddof=1) * np.sqrt(12):7.2f}%,"
          f" at floor {int((raw <= R_FLOOR).sum())}")

# (4) re-estimate phi-hat by stationary block bootstrap
def sb_index(n, B, L, rng):
    new = rng.random((B, n)) < 1 / L; new[:, 0] = True
    st = rng.integers(0, n, (B, n)); out = np.empty((B, n), int)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (st[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out

for L in (6.0, 12.0, 36.0):
    pb = np.array([phi_hat(idx[i]) for i in sb_index(n, 400, L, np.random.default_rng(1))])
    print(f"  mean block {L:2.0f}: median phi-hat {np.median(pb):.3f} (sample {ph:.3f}),"
          f" 2.5-97.5% [{np.quantile(pb, .025):.3f}, {np.quantile(pb, .975):.3f}]")
