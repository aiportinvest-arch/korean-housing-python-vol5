# Chapter 15, try it yourself: check the facts of Table 15-2 (as of
# 2026-10-01) with arithmetic. Not an engine calculation and no
# weight is recommended. Accounts, products and amounts are made up.
# Money unit: 10k KRW. Standard library only.
RISK_CAP = 0.70        # DC/IRP cap on risk assets
CREDIT_CAP = 900       # tax-credit base, both accounts together
SAVINGS_CAP = 600      # of which pension savings
PAY_CAP = 1800         # yearly payments into pension accounts
PENSION_TAX = {"as pension under 70": 0.05,
               "as pension 70-79": 0.04,
               "as pension 80+": 0.03,
               "other than as pension": 0.165}

# (1) risk-asset cap
bal = 10_000
print(f"(1) DC/IRP balance {bal:,} -> risk assets (REITs, REIT "
      f"ETFs included)\n    at most {bal * RISK_CAP:,.0f}")


# (1b) made-up account: all non-guaranteed products count
def risk_check(holdings):
    total = sum(v for _, v, _ in holdings)
    risky = sum(v for _, v, r in holdings if r)
    return total, risky, risky / total


acct = [("deposit-type product", 2_500, False),
        ("equity fund", 4_000, True),
        ("REIT ETF", 2_000, True),
        ("listed REIT", 1_500, True)]
tot, risky, share = risk_check(acct)
state = "within" if share <= RISK_CAP else "over"
print(f"(1b) account {tot:,}, risk assets {risky:,} = {share:.0%}"
      f" -> {state} the cap\n    (excess "
      f"{max(0, risky - tot * RISK_CAP):,.0f})")


# (2) tax credit: savings up to 600, together up to 900
def credit(savings, irp, rate):
    s = min(savings, SAVINGS_CAP)
    base = min(s + irp, CREDIT_CAP)
    return base, base * rate


for pay in (600, 900, 1200):
    base, c12 = credit(0, pay, 0.12)
    print(f"(2) IRP only {pay:,} a year -> base {base:,}, credit "
          f"12% {c12:,.0f} / 15% {base * 0.15:,.0f}")
for s, i in ((900, 0), (600, 300), (300, 600)):
    base, c = credit(s, i, 0.12)
    print(f"(2b) savings {s} + IRP {i} -> base {base}, "
          f"credit at 12% {c:,.0f}")
print(f"(2c) putting in 2,000 across both exceeds the payment "
      f"limit\n    {PAY_CAP:,} by {2000 - PAY_CAP}")

# (3) tax when money is taken out (on 1,000)
for k, r in PENSION_TAX.items():
    print(f"(3) 1,000 taken out {k}: tax {1000 * r:.1f} ({r:.1%})")

# (4) inside vs outside the account: tax timing only (made up).
# The book did not confirm the dividend tax rate; 15.4% assumed.
div, years, tax_out = 0.04, 10, 0.154
inside = outside = 1000.0
for _ in range(years):
    inside *= 1 + div
    outside *= 1 + div * (1 - tax_out)
print(f"(4) 1,000, only a 4% dividend reinvested 10 years: inside "
      f"{inside:,.0f}\n    (before withdrawal), outside "
      f"{outside:,.0f} (15.4% dividend tax assumed)")
print("    -> inside, pension tax (5/4/3%) or 16.5% applies on the"
      "\n       way out; which part depends on the tax credit")
print("    -> REIT return and risk are not in this calculation")

# (5) three things called 'real estate' (main book 15.3a)
THREE = {
    "home you own": dict(trading="rare", risk="one house as is",
                         account="no"),
    "price index": dict(trading="none (a yardstick)",
                        risk="averaged away", account="no"),
    "listed REIT/ETF": dict(trading="daily",
                            risk="moves with stocks",
                            account="yes (in 70%)")}
for col in ("trading", "risk", "account"):
    print(f"(5) {col}:")
    for k, v in THREE.items():
        print(f"      {k} = {v[col]}")
