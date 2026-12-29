"""Capítulo 13, pruébelo usted mismo: el estadístico K3 (caída
relativa de la volatilidad sin suavizado) con datos sintéticos.
A: fórmula con las volatilidades y correlaciones del libro
B: muestra sintética mensual de índices con esas correlaciones
C: volatilidad antes y después de quitar el suavizado
D: la perilla k que pone la caída en la vara (10%)
Datos sintéticos. La corrida con datos reales es ch13_real.py."""
import numpy as np

PHI_CAP, R_FLOOR = 0.9, -0.95


def desmooth(r):
    """Igual que core9.desmooth: phi del último eje,
    tope 0.9, piso -95%."""
    x = r - r.mean(-1, keepdims=True)
    num = (x[..., 1:] * x[..., :-1]).sum(-1)
    den = np.sqrt((x[..., 1:] ** 2).sum(-1)
                  * (x[..., :-1] ** 2).sum(-1))
    phi = np.minimum(num / den, PHI_CAP)
    out = ((r[..., 1:] - phi[..., None] * r[..., :-1])
           / (1 - phi[..., None]))
    return np.maximum(out, R_FLOOR), phi


def k3_stat(Z):
    """Igual que el stat de q1a.make_k3. Z (n, 3) = rendimientos
    mensuales [depto capital, depto resto, casa]."""
    Dz, _ = desmooth(np.moveaxis(Z, -1, -2))
    ew = Dz.mean(-2)
    return 1 - ew.std(-1, ddof=1) / Dz[..., 0, :].std(-1, ddof=1)


def apply_k(Z, k):
    """apply de q1a.make_k3: escala las oscilaciones de las columnas
    1 y 2 alrededor de su media por k."""
    Z = Z.copy()
    for j in (1, 2):
        m = Z[:, j].mean()
        Z[:, j] = m + k * (Z[:, j] - m)
    return Z


# ---- A: fórmula
vol = np.array([0.102, 0.072, 0.024])   # sin suavizado, del libro
C = np.array([[1, .71, .50], [.71, 1, .42], [.50, .42, 1]])
w = np.full(3, 1 / 3)
S = np.outer(vol, vol) * C
ew, ew1 = np.sqrt(w @ S @ w), w @ vol  # real / todas corr = 1
print("[A] fórmula")
print(f"  volatilidad con pesos iguales {ew:.2%}, caída 1 - "
      f"{ew:.4f}/{vol[0]:.3f} = {1 - ew / vol[0]:.1%}")
print(f"  correlación 1 (volatilidad media) {ew1:.2%}, "
      f"caída {1 - ew1 / vol[0]:.1%}")
print(f"  -> diversificación pura {(ew1 - ew) / vol[0]:.1%}p, "
      f"series más quietas {1 - ew1 / vol[0]:.1%}p")

# ---- B: muestra sintética (índice suavizado = promedio AR(1))
g = np.random.default_rng(20261012)
n, phi_true = 307, np.array([0.77, 0.80, 0.77])
L = np.linalg.cholesky(C)
true = ((g.standard_normal((n, 3)) @ L.T) * (vol / np.sqrt(12))
        + 0.003)                        # rendimientos verdaderos
obs = np.empty_like(true)
obs[0] = true[0]
for t in range(1, n):     # índice = phi*anterior + (1-phi)*verdad
    obs[t] = phi_true * obs[t - 1] + (1 - phi_true) * true[t]
d = k3_stat(obs)
print("\n[B] muestra sintética (307 meses, 306 después)")
print(f"  caída d = {d:.1%} (vara 10%)")

# ---- C: antes y después de quitar el suavizado
Dz, ph = desmooth(obs.T)
names = ("deptos capital", "deptos resto", "casas")
for i, nm in enumerate(names):
    before = obs[:, i].std(ddof=1) * np.sqrt(12)
    after = Dz[i].std(ddof=1) * np.sqrt(12)
    print(f"  {nm}: phi {ph[i]:.2f}, volatilidad anual "
          f"{before:.2%} -> {after:.2%} (verdad {vol[i]:.1%})")
print("  correlaciones después:",
      np.round(np.corrcoef(Dz)[np.triu_indices(3, 1)], 2),
      "(puestas 0.71 0.50 0.42)")

# ---- D: perilla k y el mundo frontera
print("\n[D] perilla k (multiplicador) -> caída")
for k in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(f"  k={k:.1f}: d = {k3_stat(apply_k(obs, k)):+.1%}")
lo, hi = 1.0, 6.0                     # bisección: d(k) = 0.10
for _ in range(60):
    mid = (lo + hi) / 2
    if k3_stat(apply_k(obs, mid)) > 0.10:
        lo = mid
    else:
        hi = mid
print(f"  k donde d = +10%: {lo:.3f} (en esta muestra; el motor "
      f"usa una trayectoria de 1.2 millones de meses)")
