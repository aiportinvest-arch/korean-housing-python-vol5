# Capítulo 15, pruébelo usted mismo: comprueba con aritmética los
# hechos de la tabla 15-2 (al 2026-10-01). No es cálculo del motor ni
# recomienda pesos. Cuentas, productos y montos inventados.
# Unidad: 10,000 wones (KRW). Solo biblioteca estándar.
RISK_CAP = 0.70        # tope DC/IRP de activos de riesgo
CREDIT_CAP = 900       # base del crédito fiscal, ambas cuentas
SAVINGS_CAP = 600      # de la cual, ahorro de pensión
PAY_CAP = 1800         # aportes anuales a cuentas de pensión
PENSION_TAX = {"como pensión, menos de 70": 0.05,
               "como pensión, 70-79": 0.04,
               "como pensión, 80+": 0.03,
               "no como pensión": 0.165}

# (1) tope de activos de riesgo
bal = 10_000
print(f"(1) saldo DC/IRP {bal:,} -> activos de riesgo (con REIT y "
      f"ETF REIT)\n    como máximo {bal * RISK_CAP:,.0f}")


# (1b) cuenta inventada: cuentan todos los productos no garantizados
def risk_check(holdings):
    total = sum(v for _, v, _ in holdings)
    risky = sum(v for _, v, r in holdings if r)
    return total, risky, risky / total


acct = [("producto tipo depósito", 2_500, False),
        ("fondo de acciones", 4_000, True),
        ("ETF REIT", 2_000, True),
        ("REIT cotizado", 1_500, True)]
tot, risky, share = risk_check(acct)
state = "dentro del" if share <= RISK_CAP else "sobre el"
print(f"(1b) cuenta {tot:,}, de riesgo {risky:,} = {share:.0%}"
      f" -> {state} tope\n    (exceso "
      f"{max(0, risky - tot * RISK_CAP):,.0f})")


# (2) crédito fiscal: ahorro hasta 600, juntos hasta 900
def credit(savings, irp, rate):
    s = min(savings, SAVINGS_CAP)
    base = min(s + irp, CREDIT_CAP)
    return base, base * rate


for pay in (600, 900, 1200):
    base, c12 = credit(0, pay, 0.12)
    print(f"(2) solo IRP {pay:,} al año -> base {base:,}, crédito "
          f"12% {c12:,.0f} / 15% {base * 0.15:,.0f}")
for s, i in ((900, 0), (600, 300), (300, 600)):
    base, c = credit(s, i, 0.12)
    print(f"(2b) ahorro {s} + IRP {i} -> base {base}, "
          f"crédito al 12% {c:,.0f}")
print(f"(2c) aportar 2,000 entre las dos supera el límite de aportes\n"
      f"    de {PAY_CAP:,} por {2000 - PAY_CAP}")

# (3) impuesto al retirar (sobre 1,000)
for k, r in PENSION_TAX.items():
    print(f"(3) retirar 1,000 {k}: impuesto {1000 * r:.1f} ({r:.1%})")

# (4) dentro o fuera de la cuenta: solo el momento del impuesto
# (inventado). El libro no confirmó la tasa de dividendos; 15.4% supuesta.
div, years, tax_out = 0.04, 10, 0.154
inside = outside = 1000.0
for _ in range(years):
    inside *= 1 + div
    outside *= 1 + div * (1 - tax_out)
print(f"(4) 1,000, solo un dividendo de 4% reinvertido 10 años: dentro "
      f"{inside:,.0f}\n    (antes de retirar), fuera "
      f"{outside:,.0f} (supuesto 15.4% al dividendo)")
print("    -> dentro, al salir se aplica impuesto de pensión (5/4/3%)"
      "\n       o 16.5%; cuál depende del crédito fiscal")
print("    -> no incluye rendimiento ni riesgo de los REIT")

# (5) tres cosas llamadas 'bienes raíces' (libro original 15.3a)
THREE = {
    "su propia casa": dict(trading="rara", risk="una casa tal cual",
                           account="no"),
    "índice de precios": dict(trading="ninguna (es una vara)",
                              risk="promediado", account="no"),
    "REIT/ETF cotizado": dict(trading="diaria",
                              risk="se mueve con las acciones",
                              account="sí (en el 70%)")}
LABEL = {"trading": "compraventa", "risk": "riesgo", "account": "cuenta"}
for col in ("trading", "risk", "account"):
    print(f"(5) {LABEL[col]}:")
    for k, v in THREE.items():
        print(f"      {k} = {v[col]}")
