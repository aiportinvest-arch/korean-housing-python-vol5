"""Capítulo 2, pruébelo usted mismo: el estadístico de make_c01
(diferencia de rendimiento real anual geométrico) y las ventanas
de 10 años con datos SINTÉTICOS.

Casas: cerca de 2% real al año, poca oscilación, con inercia de un
mes al siguiente. Acciones: cerca de 9% real al año, mucha
oscilación. No son datos reales, así que los números difieren del
libro original; compare solo la forma (ancho del intervalo, número
de ventanas, fracción de ventanas con pérdida).
"""
import numpy as np

N, PER, L, B = 307, 12, 12.0, 1999
g = np.random.default_rng(20261219)

cpi = 0.0021 + 0.002 * g.standard_normal(N)     # cerca de 2.5% al año
e = np.empty(N); e[0] = 0.0
for t in range(1, N):     # serie suave: conserva 0.8 del mes previo
    e[t] = 0.8 * e[t - 1] + 0.2 * 0.012 * g.standard_normal()
house = (1 + cpi) * np.exp(0.02 / 12 + e - e.mean()) - 1
stock = (1 + cpi) * np.exp(0.09 / 12 - 0.5 * 0.065 ** 2
                           + 0.065 * g.standard_normal(N)) - 1
# orden de make_c01: [comparadores..., CPI, casas...]
X = np.column_stack([stock, cpi, house])


def stat(Z):
    """Fórmula de q1a.make_c01.stat: media del rendimiento log real
    x 12 -> expm1; celda = casa menos comparador."""
    lr = np.log1p(Z) - np.log1p(Z[..., 1:2])
    gg = np.expm1(PER * lr.mean(-2))
    return gg[..., 2] - gg[..., 0], gg


d, gg = stat(X)
ar = 12 * (np.c_[stock, house] - cpi[:, None]).mean(0)
print(f"Real geométrico anual: acciones {gg[0] * 100:+.2f}%, "
      f"casas {gg[2] * 100:+.2f}% -> diferencia d = "
      f"{d * 100:+.2f} pp")
print(f"Real aritmético anual: acciones {ar[0] * 100:+.2f}%, "
      f"casas {ar[1] * 100:+.2f}%  "
      "(el activo volátil se infla más)")

# s con bootstrap estacionario (regla de core8.sb_index)
new = g.random((B, N)) < 1 / L; new[:, 0] = True
st = g.integers(0, N, (B, N)); idx = np.empty((B, N), int)
for b in range(B):
    pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
    idx[b] = (st[b][pos][bid] + np.arange(N) - pos[bid]) % N
D, _ = stat(X[idx])
s = D.std(ddof=1)
print(f"s del bootstrap = {s * 100:.2f} pp, intervalo de una celda "
      f"(1.96) [{(d - 1.96 * s) * 100:+.2f}, "
      f"{(d + 1.96 * s) * 100:+.2f}]")
print("En una familia de nueve celdas (c del motor = 2.635) "
      f"[{(d - 2.635 * s) * 100:+.2f}, {(d + 2.635 * s) * 100:+.2f}]")

# ventanas de 10 años (120 meses): como run9.describe,
# rolling(120).mean() x 12 -> expm1
lr = np.log1p(np.c_[house, stock]) - np.log1p(cpi)[:, None]
cs = np.vstack([np.zeros(2), np.cumsum(lr, 0)])
roll = np.expm1((cs[120:] - cs[:-120]) / 120 * 12)
print(f"Ventanas de 10 años = {len(roll)} (= 307 - 120 + 1)")
for k, nm in enumerate(("Casas", "Acciones")):
    r = roll[:, k]
    print(f"  {nm}: con pérdida {np.mean(r < 0):.0%}, "
          f"percentil 10 {np.quantile(r, .1) * 100:+.1f}%, "
          f"mediana {np.median(r) * 100:+.1f}%, "
          f"percentil 90 {np.quantile(r, .9) * 100:+.1f}%")
over = 1 - 1 / 120
print(f"Meses en común entre dos ventanas vecinas = "
      f"{over:.3f} -> las 188 ventanas no son independientes")
print(f"Tramos de 10 años independientes: máximo {N // 120}")
