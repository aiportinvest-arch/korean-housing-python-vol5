# ch07_try.py: capítulo 7, pruébelo (datos sintéticos).
# Las definiciones de celdas de ce8.ce y q1b_i.CEFam._stat en numpy.
# Con 307 meses de datos inventados calcula, para
# aversión al riesgo g 1, 2, 4, 6.5 x peso de la vivienda 5-20%,
# d = CE(w) - CE(0) y la mayor pérdida por elegir.
# Todos los datos son números sintéticos al azar, no cifras de mercado.
import numpy as np

N = 307          # mismo número de meses que kr_1bi (2001-01..2026-07)
W = (0.05, 0.10, 0.15, 0.20)
GAM = (1.0, 2.0, 4.0, 6.5)
YARD = 0.0025    # vara: equivalente cierto de 0.25 pp al año


def ce(lg, g):
    """Misma fórmula que ce8.ce: log a 12 meses -> equivalente cierto."""
    if abs(g - 1.0) < 1e-12:
        return np.expm1(lg.mean(-1))
    a = (1.0 - g) * lg
    m = a.max(-1, keepdims=True)
    lse = np.log(np.exp(a - m).mean(-1)) + m[..., 0]
    return np.expm1(lse / (1.0 - g))


def desmooth(r):
    """Quitar suavizado de orden 1 de core9.desmooth (phi muestral, tope 0.9)."""
    x = r - r.mean()
    phi = min((x[1:] * x[:-1]).sum() / np.sqrt((x[1:] ** 2).sum() * (x[:-1] ** 2).sum()), 0.9)
    return np.maximum((r[1:] - phi * r[:-1]) / (1 - phi), -0.95), phi


def fake_panel(seed=7):
    g = np.random.default_rng(seed)
    # acciones: media mensual 0.6%, colas gruesas
    eq = 0.006 + 0.060 * g.standard_t(5, N) / np.sqrt(5 / 3)
    bd = 0.003 + 0.012 * g.standard_normal(N) + 0.05 * (eq - eq.mean()) * 0.1
    cpi = 0.002 + 0.003 * g.standard_normal(N)
    # vivienda: poco ligada a las acciones
    shock = 0.012 * g.standard_normal(N) + 0.03 * (eq - eq.mean())
    hp = np.empty(N); hp[0] = 0.003
    for t in range(1, N):               # índice suavizado (phi cerca de 0.6)
        hp[t] = 0.6 * hp[t - 1] + 0.4 * (0.003 + shock[t])
    add = np.full(N, (0.035 - 0.025 - 0.002) / 12)   # (RY - manten. - imp.)/12
    return eq, bd, cpi, hp, add


def stat(eq, bd, cpi, hp, add, regret=False):
    Hd, phi = desmooth(hp)
    H = Hd + add[1:]
    R = np.stack([eq[1:], bd[1:], H], -1)
    lr = np.log1p(R) - np.log1p(cpi[1:])[:, None]
    cs = np.vstack([np.zeros((1, 3)), np.cumsum(lr, 0)])
    G = np.exp(cs[12:] - cs[:-12])      # crecimiento de 12 meses traslapado
    lgs = [np.log(np.maximum((1 - w) * (0.6 * G[:, 0] + 0.4 * G[:, 1]) + w * G[:, 2], 1e-12)) for w in (0.0,) + W]
    out = {}
    for g in GAM:
        c = np.array([ce(lg, g) for lg in lgs])
        out[g] = (c.max() - c) if regret else (c[1:] - c[0])
    return out, phi, len(G)


if __name__ == "__main__":
    P = fake_panel()
    d, phi, k = stat(*P)
    r, _, _ = stat(*P, regret=True)
    print(f"datos sintéticos, {N} meses, phi para quitar suavizado = {phi:.3f},"
          f" {k} ventanas de 12 meses")
    print("g     w=5%   w=10%  w=15%  w=20%   (d = CE(w) - CE(0), pp al año)")
    for g in GAM:
        best = [0, 5, 10, 15, 20][int(np.argmin(r[g]))]
        print(f"{g:<4}" + "".join(f"{x * 100:+7.2f}" for x in d[g])
              + f"   pérdida máx. {r[g].max() * 100:.2f} pp, mejor peso {best}%")
    big = [(g, int(W[i] * 100)) for g in GAM for i in range(4) if abs(d[g][i]) > YARD]
    print(f"celdas con |d| estimada sobre 0.25 pp: {len(big)}\n{big}")
    print("nota: la etiqueta exige que todo el intervalo simultáneo quede"
          "\nfuera de la vara, no solo la estimación (core8.judge).")
    # --- veredicto: bootstrap estacionario (bloque medio 12, B=300;
    #     completo B=4,999) + max-T por familia
    B, L = 300, 12.0
    g = np.random.default_rng(11)
    dv = np.concatenate([d[x] for x in GAM])
    Db = []
    for b in range(B):
        new = g.random(N) < 1 / L; new[0] = True
        st = g.integers(0, N, N); pos = np.flatnonzero(new); bid = np.cumsum(new) - 1
        idx = (st[pos][bid] + np.arange(N) - pos[bid]) % N   # como core8.sb_index
        db, _, _ = stat(*(x[idx] for x in P))
        Db.append(np.concatenate([db[x] for x in GAM]))
    Db = np.array(Db); s = Db.std(0, ddof=1); cen = np.median(Db, 0)
    c = np.quantile(np.max(np.abs(Db - cen) / s, 1), 0.95, method="higher")
    lab = np.where(np.abs(dv) - c * s >= YARD, np.sign(dv), 0).astype(int)
    print(f"bootstrap B={B}: valor crítico de familia c = {c:.2f} (16 celdas)")
    for i, (gg, w) in enumerate([(x, y) for x in GAM for y in W]):
        if w in (0.05, 0.20):
            print(f"  g {gg:<3} w {int(w*100):>2}%: {dv[i]*100:+.2f} [{(dv[i]-c*s[i])*100:+.2f}, {(dv[i]+c*s[i])*100:+.2f}]  etiq. {lab[i]:+d}")
    print(f"celdas con etiqueta mejor (+1): {int((lab == 1).sum())}/16,"
          f" peor {int((lab == -1).sum())}/16")
