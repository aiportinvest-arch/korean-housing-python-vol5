"""Capítulo 6, pruébelo (datos sintéticos, solo numpy). Sin el motor.
(1) repartir el costo de comprar y vender (adquisición 1% + 2% al
    comprar + 1% al vender) entre los años de tenencia
(2) p(h) y h* en una trayectoria inventada, con la regla de breakeven2
    sobre un libro reducido (una casa, sin préstamo, tasas de corto plazo)
(3) intervalo bootstrap de h*: es un entero y está censurado (21 = no en
    20 años), así que se usan cuantiles con Bonferroni (6 celdas)."""
import numpy as np

# (1)
for h in (1, 2, 3, 5, 10, 20):
    print(f"(1) {h:2d} año(s) de tenencia: pérdida anual solo por compraventa "
          f"{100 * ((0.99 / 1.03) ** (1 / h) - 1):+.2f}%")

# (2) datos mensuales inventados (305 meses): precio real cerca de 2% al
#     año, renta bruta 3.5%, depósitos 3%, inflación 2%
g = np.random.default_rng(6)
n = 305
p = 0.0033 + 0.025 * g.standard_normal(n)
ry = np.full(n, 0.035); cash = np.full(n, 0.03 / 12); infl = 0.02 / 12
HMAX = 20


def window(s, H, p):
    V = 1.0; C = 1.0; pv_neg = 1.0 + 0.01 + 0.02; fv = 0.0
    for k in range(H):
        t = s + k; V *= 1 + p[t]; C *= 1 + cash[t]
        f = V * ry[t] / 12 * 0.92 * 0.70 - V * 0.025 / 12 - V * 0.001 / 12
        # vacancia 8%, gestión 30%, mantenimiento 2.5%, impuesto 0.1%
        if f >= 0: fv += f / C
        else: pv_neg += -f / C
    term = V * 0.99
    gain = term - 1.03
    if gain > 0 and H < 24:
        # antes de la exención (2 años): tasa de corto plazo x impuesto local
        term -= gain * (0.7 if H < 12 else 0.6) * 1.1
    fv += term / C
    m = (fv * C / pv_neg) ** (12 / H) - 1
    return (1 + m) / (1 + infl) ** 12 - 1


def breakeven(p):
    n = len(p); ps = []
    for h in range(1, HMAX + 1):
        H = 12 * h
        if n - H < 12:
            ps.append(np.nan); continue
        st = range(0, n - H)
        x = np.array([window(s, H, p) for s in st])
        # rendimiento real del depósito en la ventana (aquí constante)
        dep = (1 + 0.03 / 12) ** 12 / (1 + infl) ** 12 - 1
        ps.append(float(np.mean(x > dep)))
    ps = np.array(ps); hit = np.where(ps >= 0.5)[0]
    return (int(hit[0]) + 1 if hit.size else HMAX + 1), ps


hs, ps = breakeven(p)
print("(2) p(h): " + " ".join(f"{h}:{ps[h - 1]:.2f}" for h in (1, 2, 3, 5, 8, 10, 15, 20)))
print(f"    h* = {hs} años; frente a la vara de 5 años: "
      f"{'menor o igual' if hs <= 5 else 'mayor'}")

# (3) 60 historias bootstrap por bloques (reducido): h* e intervalo
def sb_index(n, B, L, rng):
    new = rng.random((B, n)) < 1 / L; new[:, 0] = True
    st = rng.integers(0, n, (B, n)); out = np.empty((B, n), int)
    for b in range(B):
        pos = np.flatnonzero(new[b]); bid = np.cumsum(new[b]) - 1
        out[b] = (st[b][pos][bid] + np.arange(n) - pos[bid]) % n
    return out

hb = np.array([breakeven(p[i])[0] for i in sb_index(n, 60, 12.0, np.random.default_rng(7))])
for nb in (1, 6):
    lo, hi = np.quantile(hb, [0.025 / nb, 1 - 0.025 / nb], method="higher")
    lab = "menor" if hi < 5 else ("mayor" if lo > 5 else "incierto")
    print(f"(3) Bonferroni con {nb} celda(s): intervalo [{lo}, {hi}] -> {lab}"
          "  (21 = no en 20 a)")
print("    conteo de h*: " + ", ".join(f"{v}:{c}" for v, c in zip(*np.unique(hb, return_counts=True))))
print(f"    media {hb.mean():.2f}, desv. {hb.std(ddof=1):.2f}: el 21 entra como"
      " número, así que no sirve para veredictos")
