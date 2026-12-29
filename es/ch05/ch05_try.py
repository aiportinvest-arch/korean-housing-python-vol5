"""Capítulo 5, pruébelo (datos sintéticos, solo numpy). Se copian
las fórmulas de core9.phi_hat y desmooth (sin importar el motor).
(1) aritmética a mano de la sección 5.1a del libro original
(2) suavizar un rendimiento inventado con phi=0.77 y deshacerlo
    en cuatro niveles
(3) por qué hacen falta el tope 0.9 de phi y el piso -95%
(4) ¿el bootstrap por bloques sesga phi estimado hacia abajo?"""
import numpy as np

PHI_CAP, R_FLOOR = 0.9, -0.95


def phi_hat(r):
    a, b = r[1:] - r[1:].mean(), r[:-1] - r[:-1].mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def desmooth(r, phi):
    phi = min(phi, PHI_CAP)
    return np.maximum((r[1:] - phi * r[:-1]) / (1 - phi), R_FLOOR), phi


def maxdd(r):
    w = np.cumprod(1 + r); return float((w / np.maximum.accumulate(w) - 1).min())


# (1) a mano
for now in (1.2, 0.5):
    print(f"a mano: este mes {now}%, mes previo 1.0%, phi = 0.77"
          f" -> {(now - 0.77 * 1.0) / 0.23:.2f}%")

# (2) índice inventado: media 0.4%, desv. 3%, suavizado phi=0.77
g = np.random.default_rng(5)
n = 307
true = 0.004 + 0.03 * g.standard_normal(n)
idx = np.empty(n); idx[0] = true[0]
for t in range(1, n):
    idx[t] = 0.77 * idx[t - 1] + 0.23 * true[t]
ph = phi_hat(idx); se = np.sqrt((1 - ph ** 2) / n)
print(f"phi estimado = {ph:.3f}, error est. {se:.3f},"
      f" phi superior 95% = {ph + 1.96 * se:.3f}")
v0 = None
for lab, p in (("phi=0", 0.0), ("mitad", ph / 2), ("phi est.", ph),
               ("sup95", ph + 1.96 * se)):
    d, used = desmooth(idx, p)
    v = d.std(ddof=1) * np.sqrt(12); v0 = v if v0 is None else v0
    print(f"  {lab:8s}: vol. {100 * v:5.2f}% (x{v / v0:.2f}),"
          f" AC1 después {phi_hat(d):+.2f}, "
          f"caída máx. {100 * maxdd(d):+.1f}%, media {100 * d.mean():.3f}%")
print(f"rendimiento real: vol. anual "
      f"{100 * true[1:].std(ddof=1) * np.sqrt(12):.2f}%,"
      f" media {100 * true[1:].mean():.3f}% (para comparar)")

# (3) con phi cerca de 1: el multiplicador 1/(1-phi) y el piso
for p in (0.5, 0.77, 0.9, 0.95, 0.99):
    used = min(p, PHI_CAP)
    d = np.maximum((idx[1:] - used * idx[:-1]) / (1 - used), R_FLOOR)
    raw = (idx[1:] - p * idx[:-1]) / (1 - p)
    print(f"  phi pedido {p:.2f} -> usado {used:.2f}: 1/(1-phi) = "
          f"{1 / (1 - used):5.1f},"
          f" vol. {100 * d.std(ddof=1) * np.sqrt(12):6.2f}%,"
          f" sin tope {100 * raw.std(ddof=1) * np.sqrt(12):7.2f}%,"
          f" en el piso {int((raw <= R_FLOOR).sum())}")

# (4) reestimar phi con bootstrap estacionario por bloques
def sb_index(n, B, L, rng):
    new = rng.random((B, n)) < 1 / L; new[:, 0] = True
    st = rng.integers(0, n, (B, n)); out = np.empty((B, n), int)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (st[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out

for L in (6.0, 12.0, 36.0):
    pb = np.array([phi_hat(idx[i]) for i in sb_index(n, 400, L, np.random.default_rng(1))])
    print(f"  bloque medio {L:2.0f}: mediana phi {np.median(pb):.3f}"
          f" (muestra {ph:.3f}), 2.5-97.5% "
          f"[{np.quantile(pb, .025):.3f}, {np.quantile(pb, .975):.3f}]")
