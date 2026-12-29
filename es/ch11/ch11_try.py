"""Capítulo 11, pruébelo (sintético): corre la regla del modo 1
(comprar con un inquilino jeonse), depósito fijado cada 2 años,
sobre trayectorias inventadas de precio y razón jeonse y cuenta las
ventanas en que baja. Solo numpy y la biblioteca estándar."""
import numpy as np

EOK = 1e8
P0, ACQ = 6 * EOK, 0.02


def first_cash(V, jr, acq=ACQ):
    return V * (1 + acq) - jr * V


# 1) el ejemplo a mano de la sección 11.1a del libro original
out0 = first_cash(P0, 0.60)
print(f"Casa de KRW 600M, razón jeonse 60%, costo de compra 2%\n-> capital propio "
      f"{out0 / EOK:.2f} eok\n(sin préstamo ni depósito "
      f"{P0 * 1.02 / EOK:.2f} eok, {P0 * 1.02 / out0:.1f} veces)")
for lab, dv, jr in (("precio +5%, razón sigue en 60%", 0.05, 0.60),
                    ("precio -10%, razón 55%", -0.10, 0.55)):
    Bn = P0 * (1 + dv) * jr; diff = Bn - P0 * 0.60
    print(f"  a los 2 años, {lab}:\n    nuevo depósito {Bn / EOK:.2f} "
          f"eok, cambio {diff / EOK:+.3f} eok = "
          f"{diff / out0 * 100:+.0f}% del capital")

# 2) trayectorias inventadas: 306 meses como el panel, cambios de
#    precio y una razón jeonse con reversión a la media
def make(seed, n=306, jr_sd=0.006):
    g = np.random.default_rng(seed)
    p = g.normal(0.003, 0.015, n)
    for t in range(1, n):   # autocorrelada, lenta como un índice
        p[t] = 0.8 * p[t - 1] + 0.2 * p[t]
    jr = np.empty(n); jr[0] = 0.65
    for t in range(1, n):   # vuelve a 0.65, cae con saltos
        jr[t] = jr[t - 1] + 0.02 * (0.65 - jr[t - 1]) - 1.0 * (p[t] - 0.003) + g.normal(0, jr_sd)
    return p, np.clip(jr, 0.35, 0.85)


def count(p, jr, H=120):
    n = len(p); down = 0; mx_all = []
    for s in range(n - H):
        V = P0; B = jr[s] * V; o = first_cash(V, jr[s]); mx = 0.0; hit = False
        for k in range(H):
            t = s + k; V *= 1 + p[t]
            if k % 24 == 23 and k < H - 1:
                Bn = jr[t] * V
                if Bn < B:
                    hit = True; mx = max(mx, (B - Bn) / o)
                B = Bn
        down += hit; mx_all.append(mx)
    mx_all = np.array(mx_all)
    return n - H, down, [(mx_all > r).sum() for r in (0.10, 0.25, 0.50)], mx_all.max()


for sd in (0.003, 0.006):
    w, d, sh, mx = count(*make(7, jr_sd=sd))
    print(f"\nTrayectoria inventada (ruido {sd}): el depósito bajó "
          f"al menos\n  una vez en {d} de {w} ventanas de 10 años ({d / w:.0%})")
    print(f"  una devolución > 10% / 25% / 50% del capital:\n    "
          f"{sh[0]} / {sh[1]} / {sh[2]} ventanas, máx {mx:.0%}")
print("\n(datos reales, región capital: 115 de 185; 53 / 30 / 13;"
      "\n "
      "máx 64%: ch11_real.py)")

# 3) 50 trayectorias: misma regla, conteos muy distintos
D, S = [], []
for seed in range(50):
    w, d, sh, mx = count(*make(1000 + seed))
    D.append(d / w); S.append(sh[1] / w)
print(f"\n50 trayectorias: parte de ventanas con baja, mediana "
      f"{np.median(D):.0%} (mín {min(D):.0%}, máx {max(D):.0%}),"
      f"\n  parte sobre 25%, mediana {np.median(S):.0%} "
      f"(máx {max(S):.0%})")
