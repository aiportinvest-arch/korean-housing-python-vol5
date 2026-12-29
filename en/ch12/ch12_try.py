# Chapter 12, try it yourself: deposit stress arithmetic (made-up
# numbers), per-case amounts from Table 12-1, and a synthetic test
# of timing mismatch. Standard library only. No probability is
# estimated: it only counts how much it hurts if it happens.
# Money: "bn" = KRW billion, "tn" = KRW trillion.

# (1) main book 12.2: deposit is share s of net worth, fraction d
#     comes back a year late: s*d of net worth is tied up
print("(1) deposit 60% of net worth, 20% of it a year late:",
      f"tied up {0.60 * 0.20:.0%}")
for s in (0.30, 0.60, 0.90):
    row = " / ".join(f"{s * d:.0%}" for d in (0.10, 0.20, 0.50))
    print(f"    deposit share {s:.0%}: late 10%/20%/50% -> {row}")

# (2) Table 12-1, typed by hand. Unit: KRW 100 million. There is no
#     denominator (insured volume), so this is not an accident rate
T121 = {2023: (43347, 19350, 35544, None),
        2024: (44896, 20941, 39948, 18553),
        2025: (12446, 6677, 17935, 9124)}
print("(2) Table 12-1: average per case (KRW 100 million)")
for y, (acc, n_acc, sub, n_sub) in T121.items():
    per = f"{sub / n_sub:.2f}" if n_sub else "count not confirmed"
    print(f"    {y}: accidents {acc:,} / {n_acc:,} = "
          f"{acc / n_acc:.2f} per case")
    print(f"          paid for owners {sub:,}, per case {per}")
print("    same-year paid / accident amount:",
      ", ".join(f"{y} {v[2] / v[0]:.2f}" for y, v in T121.items()))

# (3) why not divide the two numbers of one year: synthetic test.
# Assume payments follow the accident by 0 to 2 years (made up).
LAG = (0.35, 0.45, 0.20)      # same year, next, the one after
acc_path = {2020: 5000, 2021: 6000, 2022: 12000, 2023: 43000,
            2024: 45000, 2025: 12000}     # made-up amounts
sub_path = {y: 0.0 for y in acc_path}
for y, a in acc_path.items():
    for k, w in enumerate(LAG):
        if y + k in sub_path:
            sub_path[y + k] += a * w * 0.85   # 85% is paid (assumed)
print("(3) synthetic: the paid share is 85% every year")
for y in acc_path:
    print(f"    {y}: accidents {acc_path[y]:>6,} paid "
          f"{sub_path[y]:>9,.0f}  same-year ratio "
          f"{sub_path[y] / acc_path[y]:.2f}")
print("    -> the true share is always 0.85, yet when accidents")
print("       fall the same-year ratio passes 1 (as in 2025)")

# (4) a tenant with a large deposit who also holds REITs (made up)
nw, dep, fin = 5.0, 3.0, 2.0   # x KRW 100 million: net worth 5
for reit in (0.0, 0.2, 0.5):   # REIT share of financial assets
    for shock in (0.0, -0.20):             # house-price shock
        late = 0.20 if shock < 0 else 0.0  # 20% of deposit late
        reit_ret = 1.2 * shock             # REIT moves 1.2x
        fin_after = (fin * (1 - reit)
                     + fin * reit * (1 + reit_ret))
        usable = dep * (1 - late) + fin_after
        print(f"(4) REIT {reit:.0%}, house prices {shock:+.0%}: "
              f"usable within a year {usable:.2f} "
              f"({usable / nw:.0%} of net worth)")

# (5) same late share, longer wait: opportunity cost (made up)
for months in (0, 3, 6, 12):
    cost = dep * 0.20 * 0.035 * months / 12    # 3.5% a year
    print(f"(5) 20% of the deposit {months:>2} months late: cost "
          f"about KRW {cost * 1e8:,.0f}")
