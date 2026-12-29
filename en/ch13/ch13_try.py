"""Chapter 13, try it yourself: the K3 statistic (relative fall of
de-smoothed volatility) on synthetic data.
A: formula with the book's volatilities and correlations
B: synthetic monthly index sample with the same correlations
C: volatility before and after de-smoothing
D: the knob k that puts the fall at the yardstick (10%)
Synthetic data. The real data run is ch13_real.py."""
import numpy as np

PHI_CAP, R_FLOOR = 0.9, -0.95


def desmooth(r):
    """Same formula as core9.desmooth: phi from the last axis,
    cap 0.9, floor -95%."""
    x = r - r.mean(-1, keepdims=True)
    num = (x[..., 1:] * x[..., :-1]).sum(-1)
    den = np.sqrt((x[..., 1:] ** 2).sum(-1)
                  * (x[..., :-1] ** 2).sum(-1))
    phi = np.minimum(num / den, PHI_CAP)
    out = ((r[..., 1:] - phi[..., None] * r[..., :-1])
           / (1 - phi[..., None]))
    return np.maximum(out, R_FLOOR), phi


def k3_stat(Z):
    """Same formula as the stat of q1a.make_k3. Z (n, 3) =
    monthly returns [capital apt, non-capital apt, detached]."""
    Dz, _ = desmooth(np.moveaxis(Z, -1, -2))
    ew = Dz.mean(-2)
    return 1 - ew.std(-1, ddof=1) / Dz[..., 0, :].std(-1, ddof=1)


def apply_k(Z, k):
    """apply of q1a.make_k3: scale the swings of columns 1 and 2
    around their means by k."""
    Z = Z.copy()
    for j in (1, 2):
        m = Z[:, j].mean()
        Z[:, j] = m + k * (Z[:, j] - m)
    return Z


# ---- A: formula
vol = np.array([0.102, 0.072, 0.024])   # de-smoothed, book table
C = np.array([[1, .71, .50], [.71, 1, .42], [.50, .42, 1]])
w = np.full(3, 1 / 3)
S = np.outer(vol, vol) * C
ew, ew1 = np.sqrt(w @ S @ w), w @ vol  # actual / all corr = 1
print("[A] formula")
print(f"  equal-weight volatility {ew:.2%}, fall 1 - "
      f"{ew:.4f}/{vol[0]:.3f} = {1 - ew / vol[0]:.1%}")
print(f"  correlation 1 (mean volatility) {ew1:.2%}, "
      f"fall {1 - ew1 / vol[0]:.1%}")
print(f"  -> pure diversification {(ew1 - ew) / vol[0]:.1%}p, "
      f"calmer series {1 - ew1 / vol[0]:.1%}p")

# ---- B: synthetic sample (smoothed index = AR(1) average)
g = np.random.default_rng(20261012)
n, phi_true = 307, np.array([0.77, 0.80, 0.77])
L = np.linalg.cholesky(C)
true = ((g.standard_normal((n, 3)) @ L.T) * (vol / np.sqrt(12))
        + 0.003)                        # true monthly returns
obs = np.empty_like(true)
obs[0] = true[0]
for t in range(1, n):     # index = phi*last + (1-phi)*true
    obs[t] = phi_true * obs[t - 1] + (1 - phi_true) * true[t]
d = k3_stat(obs)
print("\n[B] synthetic sample (307 months, 306 after)")
print(f"  fall d = {d:.1%} (yardstick 10%)")

# ---- C: before and after de-smoothing
Dz, ph = desmooth(obs.T)
names = ("capital apts", "non-capital apts", "detached")
for i, nm in enumerate(names):
    before = obs[:, i].std(ddof=1) * np.sqrt(12)
    after = Dz[i].std(ddof=1) * np.sqrt(12)
    print(f"  {nm}: phi {ph[i]:.2f}, annual volatility "
          f"{before:.2%} -> {after:.2%} (true {vol[i]:.1%})")
print("  correlations after:",
      np.round(np.corrcoef(Dz)[np.triu_indices(3, 1)], 2),
      "(put in 0.71 0.50 0.42)")

# ---- D: knob k and the boundary world
print("\n[D] knob k (swing multiplier) -> fall")
for k in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(f"  k={k:.1f}: d = {k3_stat(apply_k(obs, k)):+.1%}")
lo, hi = 1.0, 6.0                     # bisection: d(k) = 0.10
for _ in range(60):
    mid = (lo + hi) / 2
    if k3_stat(apply_k(obs, mid)) > 0.10:
        lo = mid
    else:
        hi = mid
print(f"  k where d = +10%: {lo:.3f} (inside this sample; the "
      f"engine uses a 1.2 million month path)")
