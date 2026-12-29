# ch09_try.py - Capítulo 9, pruébelo (sintético + a mano).
# (1) balance de HHFam V = hs/(1-LTV), D = V - hs, F = 1 - hs,
#     exposición a bienes raíces, efecto de una caída de 10% en los precios
# (2) los dos hogares inventados A y B de la sección 9.1a
# (3) la definición de celda de HHFam._stat en numpy: d = CE(w) - CE(0)
#     para nueve hogares con crecimiento de 12 meses inventado
import numpy as np

HS, LTV, W3, DEBT_REAL, NW_FLOOR = (0.3, 0.5, 0.7), (0.0, 0.4, 0.6), (0.05, 0.10, 0.20), 0.02, 0.01

print("(1) capital  LTV   casa V  deuda D  fin. F  "
      "expo(w=10%)  casa -10% -> patrimonio")
for hs in HS:
    for ltv in LTV:
        V = hs / (1 - ltv); D = V - hs; F = 1 - hs
        print(f"    {hs:>5.0%} {ltv:>4.0%}  {V:5.2f}  {D:5.2f}  {F:5.2f}   {V + 0.10 * F:6.1%}      {-0.10 * V:+.1%}")

print("(2) hogares 9.1a (patrimonio KRW 500M, montos en eok)")
for nm, house, loan, fin in (("A", 3.0, 0.0, 2.0), ("B", 7.5, 4.5, 2.0)):
    nw = house - loan + fin; expo = house + 0.10 * fin
    print(f"    {nm}: casa {house}, préstamo {loan}, financiero {fin}"
          f" -> patrimonio {nw}\n"
          f"       capital en la casa {(house-loan)/nw:.0%}, "
          f"LTV {loan/house:.0%}, "
          f"exposición {expo:.1f} eok ({expo/nw:.0%})\n"
          f"       casa y fondo inmobiliario -10% -> patrimonio "
          f"{-0.10*expo/nw:+.1%}")


def ce(lg, g):                                    # ce8.ce
    if abs(g - 1.0) < 1e-12:
        return np.expm1(lg.mean(-1))
    a = (1.0 - g) * lg; m = a.max(-1, keepdims=True)
    return np.expm1((np.log(np.exp(a - m).mean(-1)) + m[..., 0]) / (1.0 - g))


rng = np.random.default_rng(9)
k = 295                       # aprox. número de ventanas de 12 meses
z = rng.standard_normal((k, 3))
G_eq = np.exp(0.04 + 0.20 * z[:, 0])
G_bd = np.exp(0.015 + 0.05 * (0.2 * z[:, 0] + z[:, 1]))
# crecimiento log real sin suavizado de la casa (al año), poco ligado a acciones
house = 0.01 + 0.09 * (0.3 * z[:, 0] + z[:, 2])
# casa propia: menos costos del dueño (mantenimiento 2.5% + impuesto 0.2%, ~3.5%)
G_home = np.exp(house - 0.035)
# fondo inmobiliario: más una renta neta de 1%
G_fre = np.exp(house + 0.010)
fin0 = 0.6 * G_eq + 0.4 * G_bd
print("(3) 295 ventanas sintéticas, d (pp) en gamma 4 y 6.5,"
      " w = 5/10/20%")
print("    capit. LTV     g=4: 5%   10%   20%    g=6.5: 5%   10%   20%"
      "   en piso")
for hs in HS:
    for ltv in LTV:
        V = hs / (1 - ltv); D = V - hs; F = 1 - hs
        nws, floor = [], 0
        for w in (0.0,) + W3:
            nw = V * G_home - D * np.exp(DEBT_REAL) + F * ((1 - w) * fin0 + w * G_fre)
            floor += int((nw < NW_FLOOR).sum()); nws.append(np.log(np.maximum(nw, NW_FLOOR)))
        row = []
        for g in (4.0, 6.5):
            c = np.array([ce(lg, g) for lg in nws]); row += list((c[1:] - c[0]) * 100)
        print(f"    {hs:>5.0%} {ltv:>4.0%}   " + " ".join(f"{x:+5.2f}" for x in row[:3]) + "    " + " ".join(f"{x:+5.2f}" for x in row[3:]) + f"   {floor}")
