"""Chapter 6, try it (synthetic data, numpy only). No original engine.
(1) spreading the cost of buying and selling (acquisition tax 1% + 2% to
    buy + 1% to sell) over the years held
(2) p(h) and h* on a made-up path, with the breakeven2 rule on a cut-down
    ledger (one home, no loan, short-term rates only)
(3) bootstrap interval of h*: it is an integer and censored (21 = none in
    20 years), so use quantiles, divided by Bonferroni (6 cells)."""
import numpy as np

# (1)
for h in (1, 2, 3, 5, 10, 20):
    print(f"(1) held {h:2d} years: yearly loss from trade costs alone "
          f"{100 * ((0.99 / 1.03) ** (1 / h) - 1):+.2f}%")

# (2) made-up monthly data (305 months): real price about 2% a year,
#     gross rent yield 3.5%, deposits 3%, inflation 2%
g = np.random.default_rng(6)
n = 305
p = 0.0033 + 0.025 * g.standard_normal(n)
ry = np.full(n, 0.035); cash = np.full(n, 0.03 / 12); infl = 0.02 / 12
HMAX = 20


def window(s, H, p):
    V = 1.0; C = 1.0; pv_neg = 1.0 + 0.01 + 0.02; fv = 0.0
    for k in range(H):
        t = s + k; V *= 1 + p[t]; C *= 1 + cash[t]
        f = V * ry[t] / 12 * 0.92 * 0.70 - V * 0.025 / 12 - V * 0.001 / 12
        # vacancy 8%, management 30%, upkeep 2.5%, holding tax 0.1%
        if f >= 0: fv += f / C
        else: pv_neg += -f / C
    term = V * 0.99
    gain = term - 1.03
    if gain > 0 and H < 24:
        # before the exemption (2 years): short-term rate x local tax
        term -= gain * (0.7 if H < 12 else 0.6) * 1.1
    fv += term / C
    m = (fv * C / pv_neg) ** (12 / H) - 1
    return (1 + m) / (1 + infl) ** 12 - 1


def breakeven(p):
    n = len(p); ps = []
    for h in range(1, HMAX + 1):
        H = 12 * h
        if n - H < 12:
            ps.append(np.nan); continue
        st = range(0, n - H)
        x = np.array([window(s, H, p) for s in st])
        # real deposit return of the window (constant here)
        dep = (1 + 0.03 / 12) ** 12 / (1 + infl) ** 12 - 1
        ps.append(float(np.mean(x > dep)))
    ps = np.array(ps); hit = np.where(ps >= 0.5)[0]
    return (int(hit[0]) + 1 if hit.size else HMAX + 1), ps


hs, ps = breakeven(p)
print("(2) p(h): " + " ".join(f"{h}:{ps[h - 1]:.2f}" for h in (1, 2, 3, 5, 8, 10, 15, 20)))
print(f"    h* = {hs} years; against the 5-year yardstick: "
      f"{'shorter or equal' if hs <= 5 else 'longer'}")

# (3) 60 block-bootstrap histories (cut down): h* and Bonferroni interval
def sb_index(n, B, L, rng):
    new = rng.random((B, n)) < 1 / L; new[:, 0] = True
    st = rng.integers(0, n, (B, n)); out = np.empty((B, n), int)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (st[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out

hb = np.array([breakeven(p[i])[0] for i in sb_index(n, 60, 12.0, np.random.default_rng(7))])
for nb in (1, 6):
    lo, hi = np.quantile(hb, [0.025 / nb, 1 - 0.025 / nb], method="higher")
    lab = "shorter" if hi < 5 else ("longer" if lo > 5 else "uncertain")
    print(f"(3) Bonferroni over {nb} cell(s): interval [{lo}, {hi}] -> {lab}"
          "  (21 = none in 20 y)")
print("    h* counts: " + ", ".join(f"{v}:{c}" for v, c in zip(*np.unique(hb, return_counts=True))))
print(f"    mean {hb.mean():.2f}, std {hb.std(ddof=1):.2f}: 21 is mixed in as a"
      " number, so not used for verdicts")
