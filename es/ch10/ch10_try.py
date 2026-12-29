"""Capítulo 10, pruébelo (sintético): corre las reglas de _fall y _sim
sobre una trayectoria inventada larga (3,600 meses = 300 años) y cuenta
episodios de fricción y la pérdida de CE con aversión 4. Solo numpy y la
biblioteca estándar. No son cifras de mercado."""
import math
import numpy as np

W, GAMMA, N = 0.20, 4.0, 3600
CASES = [(0, 0.0)] + [(d, h) for d in (6, 12) for h in (0.0, 0.05, 0.10)]


def make_path(seed, phi):
    """Rendimientos reales mensuales inventados: acción, bono, casa (valor
    verdadero + renta) e índice observado (valor verdadero suavizado)."""
    g = np.random.default_rng(seed)
    eq = g.normal(0.005, 0.050, N)
    bd = g.normal(0.002, 0.012, N)
    # valor verdadero de la casa, se mueve un poco con las acciones
    true_h = 0.6 * g.normal(0.002, 0.020, N) + 0.15 * eq
    obs = np.zeros(N)
    for t in range(N):     # obs_t = phi obs_{t-1} + (1-phi) r_t
        obs[t] = phi * (obs[t - 1] if t else 0.0) + (1 - phi) * true_h[t]
    rent = np.full(N, 0.002)
    return np.column_stack([eq, bd, true_h + rent]), obs


def sim(R, P, dl, dc, o):
    """Un mes de inicio, un caso de q1b_ib._sim.
    Devuelve (lista de crecimientos log anuales, episodios de fricción)."""
    ny = (len(R) - o) // 12
    e, b, h = (1 - W) * 0.6, (1 - W) * 0.4, W
    Wp, pend, out, hits = 1.0, -1, [], 0
    for k in range(ny * 12):
        m = o + k
        if k > 0 and k % 12 == 0:
            Wt = e + b + h; out.append(math.log(Wt / Wp)); e, b, h, Wp = e / Wt, b / Wt, h / Wt, 1.0
        if pend == m:
            Wt = e + b + h; ex = h - W * Wt
            if ex > 0:
                h -= ex; f = e + b + ex * (1 - dc); e, b = 0.6 * f, 0.4 * f
            pend = -1
        if k % 12 == 0:
            Wt = e + b + h
            fall = m >= 12 and sum(math.log1p(P[j]) for j in range(m - 12, m)) < 0
            if (dl, dc) == (0, 0.0) or not (h > W * Wt * (1 + 1e-12) and fall):
                if pend < 0:
                    e, b, h = (1 - W) * 0.6 * Wt, (1 - W) * 0.4 * Wt, W * Wt
            else:
                hits += 1
                f = e + b; e, b = 0.6 * f, 0.4 * f
                if dl == 0:
                    ex = h - W * Wt; h -= ex; f = e + b + ex * (1 - dc); e, b = 0.6 * f, 0.4 * f
                elif pend < 0:
                    pend = m + dl
        e *= 1 + R[m, 0]; b *= 1 + R[m, 1]; h *= 1 + R[m, 2]
    out.append(math.log((e + b + h) / Wp))
    return out, hits


def ce(lg, g=GAMMA):
    lg = np.asarray(lg)
    return math.expm1(math.log(np.mean(np.exp((1 - g) * lg))) / (1 - g))


def run(seed, phi, show=True):
    R, P = make_path(seed, phi)
    res = []
    for dl, dc in CASES:
        lg, hits = [], 0
        for o in range(12):
            a, b = sim(R, P, dl, dc, o); lg += a; hits += b
        res.append((dl, dc, hits, ce(lg)))
    base = res[0][3]
    if show:
        print(f"[semilla {seed}, phi = {phi}] rebalanceo inmediato: "
              f"CE = {base * 100:.3f}% al año")
        for dl, dc, hits, c in res[1:]:
            print(f"  demora {dl:2d} m, rebaja {dc:4.0%}: episodios {hits:3d},"
                  f" pérdida CE {(base - c) * 100:+.4f} pp (vara 0.25)")
    return [(base - c) for *_, c in res[1:]], res[1][2]


run(9, 0.77)
# cuánto cambian signo y tamaño de la pérdida entre trayectorias
print("\n20 trayectorias inventadas más (phi = 0.77): rango de la pérdida"
      "\nde CE (pp) por caso, y episodios de fricción")
L, H = [], []
for s in range(20):
    d, hits = run(100 + s, 0.77, show=False); L.append(d); H.append(hits)
L = np.array(L) * 100
for i, (dl, dc) in enumerate(CASES[1:]):
    print(f"  demora {dl:2d}, rebaja {dc:4.0%}: mín {L[:, i].min():+.4f}"
          f"  mediana {np.median(L[:, i]):+.4f}  máx {L[:, i].max():+.4f}")
print(f"  episodios (caso 1, 12 inicios): mín {min(H)}"
      f"  mediana {int(np.median(H))}  máx {max(H)}")
# sin suavizado (phi = 0) las caídas se notan antes
print("\nphi = 0 (observado = verdadero), misma trayectoria:")
run(9, 0.0)
