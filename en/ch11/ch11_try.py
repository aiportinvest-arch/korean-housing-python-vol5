"""Chapter 11, try it yourself (synthetic): run the rule of mode 1
(buy with a jeonse tenant), deposit reset every 2 years,
on made-up price and jeonse-ratio paths and count the windows where
it falls. numpy and the standard library only."""
import numpy as np

EOK = 1e8
P0, ACQ = 6 * EOK, 0.02


def first_cash(V, jr, acq=ACQ):
    return V * (1 + acq) - jr * V


# 1) the hand example of section 11.1a of the main book
out0 = first_cash(P0, 0.60)
print(f"KRW 600M home, jeonse ratio 60%, 2% buying cost -> own cash "
      f"{out0 / EOK:.2f} eok\n(without a loan or deposit "
      f"{P0 * 1.02 / EOK:.2f} eok, {P0 * 1.02 / out0:.1f} times)")
for lab, dv, jr in (("price +5%, ratio stays 60%", 0.05, 0.60),
                    ("price -10%, ratio 55%", -0.10, 0.55)):
    Bn = P0 * (1 + dv) * jr; diff = Bn - P0 * 0.60
    print(f"  after 2 years, {lab}:\n    new deposit {Bn / EOK:.2f} "
          f"eok, change {diff / EOK:+.3f} eok = "
          f"{diff / out0 * 100:+.0f}% of own cash")

# 2) made-up paths: 306 months like the panel, monthly price changes
#    and a mean-reverting jeonse ratio
def make(seed, n=306, jr_sd=0.006):
    g = np.random.default_rng(seed)
    p = g.normal(0.003, 0.015, n)
    for t in range(1, n):   # autocorrelated, sluggish like an index
        p[t] = 0.8 * p[t - 1] + 0.2 * p[t]
    jr = np.empty(n); jr[0] = 0.65
    for t in range(1, n):   # drifts back to 0.65, falls on price jumps
        jr[t] = jr[t - 1] + 0.02 * (0.65 - jr[t - 1]) - 1.0 * (p[t] - 0.003) + g.normal(0, jr_sd)
    return p, np.clip(jr, 0.35, 0.85)


def count(p, jr, H=120):
    n = len(p); down = 0; mx_all = []
    for s in range(n - H):
        V = P0; B = jr[s] * V; o = first_cash(V, jr[s]); mx = 0.0; hit = False
        for k in range(H):
            t = s + k; V *= 1 + p[t]
            if k % 24 == 23 and k < H - 1:
                Bn = jr[t] * V
                if Bn < B:
                    hit = True; mx = max(mx, (B - Bn) / o)
                B = Bn
        down += hit; mx_all.append(mx)
    mx_all = np.array(mx_all)
    return n - H, down, [(mx_all > r).sum() for r in (0.10, 0.25, 0.50)], mx_all.max()


for sd in (0.003, 0.006):
    w, d, sh, mx = count(*make(7, jr_sd=sd))
    print(f"\nMade-up path (ratio noise {sd}): deposit fell at least "
          f"once\n  in {d} of {w} 10-year windows ({d / w:.0%})")
    print(f"  one repayment > 10% / 25% / 50% of own cash: "
          f"{sh[0]} / {sh[1]} / {sh[2]} windows, max {mx:.0%}")
print("\n(real data, capital region: 115 of 185; 53 / 30 / 13; "
      "max 64%: ch11_real.py)")

# 3) 50 paths: same rule, very different counts
D, S = [], []
for seed in range(50):
    w, d, sh, mx = count(*make(1000 + seed))
    D.append(d / w); S.append(sh[1] / w)
print(f"\n50 paths: share of windows with a fall, median "
      f"{np.median(D):.0%} (min {min(D):.0%}, max {max(D):.0%}),"
      f"\n  share above 25%, median {np.median(S):.0%} "
      f"(max {max(S):.0%})")
