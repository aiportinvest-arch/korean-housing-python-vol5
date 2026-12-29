"""Chapter 3, try it yourself: spread the q1b_i.add_on formula
(RY*k - upkeep - holding tax)/12 over 3 rent x 3 cost cases and redo
the arithmetic of the main book's Table 3-0 (one year of cash flow
per 100 of house value) and of its example (an KRW 800 million home).
One average level, not the real series. Also the rule that joins the
nine cases (a verdict only if all nine point the same way).
"""
import math

MAINT = (0.010, 0.025, 0.035)       # q1b_i.py line 20
TAX_KR = (0.001, 0.002, 0.003)      # q1b_i.py line 21
# capital-region apartments, average gross rent yield (main book)
RY = (0.030, 0.034, 0.046)
NAMES = ("low", "mid", "high")

print("Annual add-on (%) = RY*k - upkeep - holding tax  "
      "(capital-region apartments)")
print("            " + "  ".join(f"cost {n:>4}" for n in NAMES))
for r, n in enumerate(NAMES):
    print(f"rent {n:<5}  " + "  ".join(
        f"{(RY[r] - MAINT[c] - TAX_KR[c]) * 100:+9.2f}"
        for c in range(3)))

# price 2.3% a year (real, geometric) plus the monthly add-on,
# compounded as the engine does: monthly return + monthly add-on
price = 0.023
for r, n in enumerate(NAMES):
    add_m = (RY[r] - MAINT[1] - TAX_KR[1]) / 12
    tot = math.expm1(12 * math.log1p(
        math.expm1(math.log1p(price) / 12) + add_m))
    print(f"rent {n}, cost mid: monthly add-on {add_m * 100:.4f}% -> "
          f"total about {tot * 100:.2f}% (price {price / tot:.0%})")

# Table 3-0: one year of cash flow per 100 of value
ry, vac, mgmt, maint, htax = 3.4, 0.08, 0.30, 2.5, 0.2
own = ry - maint - htax
rent = ry * (1 - vac) * (1 - mgmt) - maint - htax
jeon = -maint - htax
print(f"\n[Table 3-0] owner-occupied {own:+.2f} / let for monthly "
      f"rent {rent:+.2f}")
print(f"  (rent received {ry * (1 - vac) * (1 - mgmt):.2f}) / "
      f"let on jeonse {jeon:+.2f}")
print("  interest-free use of the jeonse deposit (deposit 60% of "
      f"value x 3%) = {0.6 * 3:+.1f}")

# main book 3.3 example: price KRW 800m, deposit 100m, rent 2m/month
P, dep, mon, rate = 8e8, 1e8, 2e6, 0.03
gross = mon * 12 + dep * rate
print(f"\n[example] rent {mon * 12 / 1e6:.0f}m + deposit income "
      f"{dep * rate / 1e6:.0f}m = KRW {gross / 1e6:.0f}m a year, "
      f"{gross / P:.2%} of price")
net = gross * (1 - vac) * (1 - mgmt) - P * (maint + htax) / 100
print("  after vacancy, management, upkeep, holding tax: KRW "
      f"{net / 1e6:+.2f}m (before interest)")

# conversion rate x jeonse ratio ~ rent yield on the house value
for conv, jr in ((0.05, 0.6), (0.055, 0.6), (0.05, 0.7)):
    print(f"conversion rate {conv:.1%} x jeonse ratio {jr:.0%} = "
          f"{conv * jr:.2%} of value")


def combined(codes9):
    """A verdict only if all nine cases agree (rule of Chapter 3 of
    the main book). Any difference -> uncertain."""
    if all(c == "improve" for c in codes9):
        return "improve"
    if all(c == "worsen" for c in codes9):
        return "worsen"
    return "uncertain"


print("\nJoined verdict examples:",
      combined(["worsen"] * 8 + ["uncertain_zero_in"]), "/",
      combined(["worsen"] * 9))
