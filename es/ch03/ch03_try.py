"""Capítulo 3, pruébelo usted mismo: aplica la fórmula de
q1b_i.add_on, (RY*k - mantenimiento - impuesto)/12, a 3 casos de
renta x 3 de costo y repite la aritmética de la tabla 3-0 del libro
original (flujo de un año por cada 100 de valor) y de su ejemplo
(casa de KRW 800 millones). Un nivel promedio, no la serie real.
También la regla que une los nueve casos (veredicto solo si los
nueve apuntan igual).
"""
import math

MAINT = (0.010, 0.025, 0.035)       # q1b_i.py línea 20
TAX_KR = (0.001, 0.002, 0.003)      # q1b_i.py línea 21
# deptos. región capital, renta bruta media (libro original)
RY = (0.030, 0.034, 0.046)
NAMES = ("baja", "media", "alta")
COSTS = ("bajo", "medio", "alto")

print("Suma anual (%) = RY*k - mantenimiento - impuesto  "
      "(deptos. región capital)")
print("             " + "  ".join(f"cto {n:>5}" for n in COSTS))
for r, n in enumerate(NAMES):
    print(f"renta {n:<5}  " + "  ".join(
        f"{(RY[r] - MAINT[c] - TAX_KR[c]) * 100:+9.2f}"
        for c in range(3)))

# price 2.3% a year (real, geometric) plus the monthly add-on,
# compounded as the engine does: monthly return + monthly add-on
price = 0.023
for r, n in enumerate(NAMES):
    add_m = (RY[r] - MAINT[1] - TAX_KR[1]) / 12
    tot = math.expm1(12 * math.log1p(
        math.expm1(math.log1p(price) / 12) + add_m))
    print(f"renta {n}, costo medio: suma mensual {add_m * 100:.4f}% -> "
          f"total aprox. {tot * 100:.2f}% (precio {price / tot:.0%})")

# Tabla 3-0: flujo de un año por cada 100 de valor
ry, vac, mgmt, maint, htax = 3.4, 0.08, 0.30, 2.5, 0.2
own = ry - maint - htax
rent = ry * (1 - vac) * (1 - mgmt) - maint - htax
jeon = -maint - htax
print(f"\n[Tabla 3-0] habitada por el dueño {own:+.2f} / renta "
      f"mensual {rent:+.2f}")
print(f"  (renta cobrada {ry * (1 - vac) * (1 - mgmt):.2f}) / "
      f"en jeonse {jeon:+.2f}")
print("  uso sin interés del depósito jeonse (depósito 60% del "
      f"valor x 3%) = {0.6 * 3:+.1f}")

# ejemplo 3.3 del libro: precio KRW 800 mill., depósito 100 mill.,
# renta 2 mill. al mes
P, dep, mon, rate = 8e8, 1e8, 2e6, 0.03
gross = mon * 12 + dep * rate
print(f"\n[ejemplo] renta {mon * 12 / 1e6:.0f} mill. + depósito "
      f"{dep * rate / 1e6:.0f} mill. = KRW {gross / 1e6:.0f} mill. "
      f"al año, {gross / P:.2%} del precio")
net = gross * (1 - vac) * (1 - mgmt) - P * (maint + htax) / 100
print("  menos vacancia, administración, mantenimiento e impuesto: "
      f"KRW {net / 1e6:+.2f} mill. (antes de interés)")

# tasa de conversión x razón jeonse ~ renta sobre el valor
for conv, jr in ((0.05, 0.6), (0.055, 0.6), (0.05, 0.7)):
    print(f"tasa de conversión {conv:.1%} x razón jeonse {jr:.0%} = "
          f"{conv * jr:.2%} del valor")


def combined(codes9):
    """Veredicto solo si los nueve casos coinciden (regla del
    capítulo 3 del libro). Cualquier diferencia -> incierto."""
    if all(c == "improve" for c in codes9):
        return "improve"
    if all(c == "worsen" for c in codes9):
        return "worsen"
    return "uncertain"


print("\nEjemplos de veredicto unido:",
      combined(["worsen"] * 8 + ["uncertain_zero_in"]), "/",
      combined(["worsen"] * 9))
