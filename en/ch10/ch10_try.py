"""Chapter 10, try it yourself (synthetic): run the rules of _fall and
_sim on one long made-up path (3,600 months = 300 years) and count
friction events and the CE loss at risk aversion 4. numpy and the
standard library only. These are not market numbers."""
import math
import numpy as np

W, GAMMA, N = 0.20, 4.0, 3600
CASES = [(0, 0.0)] + [(d, h) for d in (6, 12) for h in (0.0, 0.05, 0.10)]


def make_path(seed, phi):
    """Made-up real monthly returns: stock, bond, house (true + rent),
    and the observed index (true value smoothed by phi)."""
    g = np.random.default_rng(seed)
    eq = g.normal(0.005, 0.050, N)
    bd = g.normal(0.002, 0.012, N)
    # true house value, moving a little with stocks
    true_h = 0.6 * g.normal(0.002, 0.020, N) + 0.15 * eq
    obs = np.zeros(N)
    for t in range(N):     # obs_t = phi obs_{t-1} + (1-phi) r_t
        obs[t] = phi * (obs[t - 1] if t else 0.0) + (1 - phi) * true_h[t]
    rent = np.full(N, 0.002)
    return np.column_stack([eq, bd, true_h + rent]), obs


def sim(R, P, dl, dc, o):
    """One start month, one case of q1b_ib._sim.
    Returns (annual log growth list, number of friction events)."""
    ny = (len(R) - o) // 12
    e, b, h = (1 - W) * 0.6, (1 - W) * 0.4, W
    Wp, pend, out, hits = 1.0, -1, [], 0
    for k in range(ny * 12):
        m = o + k
        if k > 0 and k % 12 == 0:
            Wt = e + b + h; out.append(math.log(Wt / Wp)); e, b, h, Wp = e / Wt, b / Wt, h / Wt, 1.0
        if pend == m:
            Wt = e + b + h; ex = h - W * Wt
            if ex > 0:
                h -= ex; f = e + b + ex * (1 - dc); e, b = 0.6 * f, 0.4 * f
            pend = -1
        if k % 12 == 0:
            Wt = e + b + h
            fall = m >= 12 and sum(math.log1p(P[j]) for j in range(m - 12, m)) < 0
            if (dl, dc) == (0, 0.0) or not (h > W * Wt * (1 + 1e-12) and fall):
                if pend < 0:
                    e, b, h = (1 - W) * 0.6 * Wt, (1 - W) * 0.4 * Wt, W * Wt
            else:
                hits += 1
                f = e + b; e, b = 0.6 * f, 0.4 * f
                if dl == 0:
                    ex = h - W * Wt; h -= ex; f = e + b + ex * (1 - dc); e, b = 0.6 * f, 0.4 * f
                elif pend < 0:
                    pend = m + dl
        e *= 1 + R[m, 0]; b *= 1 + R[m, 1]; h *= 1 + R[m, 2]
    out.append(math.log((e + b + h) / Wp))
    return out, hits


def ce(lg, g=GAMMA):
    lg = np.asarray(lg)
    return math.expm1(math.log(np.mean(np.exp((1 - g) * lg))) / (1 - g))


def run(seed, phi, show=True):
    R, P = make_path(seed, phi)
    res = []
    for dl, dc in CASES:
        lg, hits = [], 0
        for o in range(12):
            a, b = sim(R, P, dl, dc, o); lg += a; hits += b
        res.append((dl, dc, hits, ce(lg)))
    base = res[0][3]
    if show:
        print(f"[seed {seed}, phi = {phi}] rebalance at once: "
              f"CE = {base * 100:.3f}% a year")
        for dl, dc, hits, c in res[1:]:
            print(f"  delay {dl:2d} mo, cut {dc:4.0%}: events {hits:3d},"
                  f" CE loss {(base - c) * 100:+.4f} pp (yard 0.25)")
    return [(base - c) for *_, c in res[1:]], res[1][2]


run(9, 0.77)
# how much sign and size of the loss move from path to path
print("\n20 other made-up paths (phi = 0.77): range of CE loss (pp)"
      "\nby case, and friction events")
L, H = [], []
for s in range(20):
    d, hits = run(100 + s, 0.77, show=False); L.append(d); H.append(hits)
L = np.array(L) * 100
for i, (dl, dc) in enumerate(CASES[1:]):
    print(f"  delay {dl:2d}, cut {dc:4.0%}: min {L[:, i].min():+.4f}"
          f"  median {np.median(L[:, i]):+.4f}  max {L[:, i].max():+.4f}")
print(f"  events (case 1, 12 start months): min {min(H)}"
      f"  median {int(np.median(H))}  max {max(H)}")
# with no smoothing (phi = 0) falls are noticed sooner
print("\nphi = 0 (observed = true), same path:")
run(9, 0.0)
