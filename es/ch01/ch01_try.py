"""Capítulo 1, pruébelo usted mismo: bootstrap estacionario y
veredicto max-T por familia, reescritos (datos SINTÉTICOS).

No importa el motor (core8.sb_index, core8.judge, core9.judge9):
las mismas fórmulas en numpy. 307 meses inventados, tres celdas
(diferencia anual de unos +3 pp, 0, -0.2 pp), vara 0.5 pp; luego
cuenta etiquetas falsas en mundos con diferencia real 0.
"""
import numpy as np

N, L, B, YARD = 307, 12.0, 999, 0.005
g = np.random.default_rng(20261219)


def sb_index(n, B, L, rng):
    """Índices del bootstrap estacionario (B, n): bloque nuevo con
    probabilidad 1/L cada mes; si no, el mes siguiente (circular)."""
    new = rng.random((B, n)) < 1.0 / L
    new[:, 0] = True
    starts = rng.integers(0, n, size=(B, n))
    out = np.empty((B, n), dtype=np.int64)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (starts[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out


def judge(d, D, yard):
    """Max-T por familia: c = cuantil 95% (higher) del máximo por
    fila de |D - mediana|/s. Etiqueta si |d| - c*s >= vara."""
    s = D.std(0, ddof=1)
    Mx = (np.abs(D - np.median(D, 0)) / s).max(1)
    c = float(np.quantile(Mx, 0.95, method="higher"))
    lab = np.where(np.abs(d) - c * s >= yard, np.sign(d), 0)
    lab = lab.astype(int)
    code = ["improve" if l == 1 else "worsen" if l == -1 else
            ("uncertain_zero_in" if lo <= 0 <= hi
             else "uncertain_below_yard")
            for l, lo, hi in zip(lab, d - c * s, d + c * s)]
    return c, s, lab, code


def stat(Z):
    """Celda = rendimiento anual geométrico de las columnas 1..3
    menos el de la columna 0 (penúltimo eje = meses)."""
    g_ = np.expm1(12 * np.log1p(Z).mean(-2))
    return g_[..., 1:] - g_[..., :1]


def make_world(rng, shifts):
    """Cuatro columnas de rendimiento mensual con un factor común.
    shifts = diferencia anual contra el comparador (columna 0)."""
    f = rng.standard_normal(N) * 0.02
    Z = np.empty((N, 4))
    Z[:, 0] = 0.004 + f + rng.standard_normal(N) * 0.01
    for k, sh in enumerate(shifts, 1):
        Z[:, k] = 0.004 + sh / 12 + f + rng.standard_normal(N) * 0.01
    return Z


X = make_world(g, (0.03, 0.0, -0.002))
d = stat(X)
D = stat(X[sb_index(N, B, L, g)])
c, s, lab, code = judge(d, D, YARD)
print("Datos sintéticos, 307 meses, 3 celdas, vara 0.5 pp al año,",
      B, "historias")
print("Estimaciones puntuales (anual):", np.round(d, 4).tolist())
print(f"Valor crítico de familia c = {c:.3f}  "
      "(aproximación normal para una celda: 1.96)")
for i in range(3):
    print(f"  celda {i}: intervalo [{d[i] - c * s[i]:+.4f}, "
          f"{d[i] + c * s[i]:+.4f}]  etiqueta {lab[i]:+d}  "
          f"código {code[i]}")

# longitud de bloque obtenida: debe acercarse a L
idx = sb_index(N, 200, L, g)
jumps = ((np.diff(idx, axis=1) != 1)
         & ~((idx[:, :-1] == N - 1) & (idx[:, 1:] == 0)))
print(f"Longitud media de bloque (200 historias): "
      f"{N * 200 / (jumps.sum() + 200):.1f} meses (ajuste L = {L:.0f})")

# mundos nulos: diferencia real 0 en las tres celdas. Una historia
# nueva por mundo y luego el mismo veredicto.
R, Bn = 200, 299
ev = 0
for r in range(R):
    gr = np.random.default_rng([20261219, 1000, r])
    Xr = make_world(gr, (0.0, 0.0, 0.0))
    dr = stat(Xr); Dr = stat(Xr[sb_index(N, Bn, L, gr)])
    ev += int(np.any(judge(dr, Dr, YARD)[2] != 0))
print(f"Mundos nulos {R} (B={Bn}) con al menos una etiqueta falsa "
      f"en la familia: {ev} ({ev / R:.1%})")
print("Regla del motor: más de 33 de 500 mundos (6.6%) es anomalía"
      f" -> a esta escala {33 / 500 * R:.1f} mundos")

# de dónde sale 33/500: probabilidad de pasar el corte cuando la
# tasa real de etiquetas falsas es exactamente 5%
from math import comb
for R_, cut in ((500, 33), (200, 15)):
    tail = sum(comb(R_, k) * 0.05 ** k * 0.95 ** (R_ - k)
               for k in range(cut + 1, R_ + 1))
    print(f"Binomial(R={R_}, p=0.05): P(más de {cut}) = {tail:.3f}"
          f"  (media {R_ * 0.05:.0f})")
