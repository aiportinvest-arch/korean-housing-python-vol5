# 16장 직접 해 볼 것: build_cells.py 의 칸 정규식·판정 규칙과 cells_panes.py/hl_cells.js 의 표시 규칙을 옮겨,
# 원고 표에서 손으로 옮긴 칸 글자 열 개를 쪼개고 색을 정한다. 표준 라이브러리만 쓴다(앱을 부르지 않는다).
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

# build_cells.py 13~14, 22~24행에서 그대로 옮김
RULES = [("anomaly", r"anomal"), ("shown_worse", r"worse[^;]*shown|fixed worse, shown|악화 입증|악화(?!\s*입증)|peor, demostrad"), ("shown_better", r"개선 입증|better[^;]*shown|mejor, demostrad"),
         ("below_yard", r"below yardstick|잣대 미달|bajo la vara"), ("uncertain", r"uncertain|불확실|incierto"), ("zero_inside", r"zero inside|0 포함|incluye 0")]
CELL = re.compile(r"^(?P<pt>[+\-−]?\d[\d.,]*)\s*(?P<u>%p|%|points|puntos|pp)?\s*\[(?P<iv>[^\]]+)\]\s*(?P<rest>.*)$")
PRIORITY = ("shown_worse", "shown_better", "shown_other", "anomaly", "uncertain")   # cells_panes.py 12행


def codes(s):
    s = re.sub(r"\*\*", "", s)
    return [k for k, rx in RULES if re.search(rx, s, re.I)]


def num_s(s):
    return float(s.strip().replace("−", "-").replace("+", "").replace("%", "").replace("p", ""))


def prim(c):
    return next((k for k in PRIORITY if k in c), "uncertain")


def num(x):                                       # cells_panes.num 과 hl_cells.js num 의 자릿수 규칙
    a = abs(x)
    return (f"{x:.2f}" if a < 10 else f"{x:.1f}" if a < 100 else f"{x:.0f}").replace("-", "−")


def bar(lo, hi, pt):                              # hl_cells.js bar(): 0 과 구간이 모두 보이게 좌우 여백 = 폭의 1/4
    pad = (hi - lo) * 0.25 or 0.5
    a, b = min(lo, 0) - pad, max(hi, 0) + pad
    p = lambda v: (v - a) / (b - a) * 100
    return p(0), p(lo), max(p(hi) - p(lo), 0.6), p(pt)


# (이름, 칸 글자, 같은 줄 판정 칸 글자) — 원고 표 2-1·4-1·8-2·11-1·13-1·14-1 에서 옮김
SAMPLES = [
    ("2장 수도권−코스피", "−7.2 [−19.7, +5.3] 불확실", ""),
    ("2장 단독−예금", "−1.4 [−2.6, −0.1] 불확실(잣대 미달)", ""),
    ("4장 40%·변동", "−0.47 [−0.93, −0.02]", "불확실(잣대 미달)"),
    ("8장 단독 (가)", "−2.8% [−5.5, −0.2]", "**악화 입증**(구매력 잃음)"),
    ("11장 수도권", "−0.88 [−1.54, −0.21]", "**악화 입증**"),
    ("11장 지방", "−0.81 [−2.00, +0.39]", "불확실"),
    ("13장 세 계열", "42.9% [34.5, 51.3]", "**개선 입증**"),
    ("14장 지방 12억", "−1.23 [−1.70, −0.76] **악화 입증**", ""),
    ("14장 감도 12억", "−1.07 [−1.62, −0.52] 악화", ""),
    ("14장 감도 6억", "−0.95 [−1.99, +0.09] 0 포함", ""),
]
count = {}
for name, cell, row_v in SAMPLES:
    m = CELL.match(cell.replace("**", "").strip())
    lo, hi = (num_s(x) for x in m["iv"].split(","))
    pt = num_s(m["pt"])
    vtext = m["rest"].strip() or row_v.replace("**", "")   # 칸 글자 → 같은 줄 판정 칸 순
    cd = codes(vtext)
    src = "cell" if m["rest"].strip() else "row"
    k = prim(cd)
    count[k] = count.get(k, 0) + 1
    z, l, w, e = bar(lo, hi, pt)
    print(f"{name:12s} 점 {num(pt):>6} 구간 [{num(lo)}, {num(hi)}] 출처 {src:4s} 코드 {cd} → 색 {k}")
    print(f"{'':12s} 막대: 0선 {z:5.1f}%, 구간 시작 {l:5.1f}% 폭 {w:5.1f}%, 점 {e:5.1f}%")
print("색별 칸 수:", count)

# 책 그림 16-1(기본 표본만 셈)과 사이트 ① 한눈에(감도 칸도 셈)의 '악화 입증' 수 차이 — 원고·사이트 숫자를 손으로 옮김
fig = {"8장": (1, 6), "11장": (1, 2), "14장": (1, 6)}      # (악화, 칸) 그림 16-1
site = {"8장": (1, 6), "11장": (1, 2), "14장": (2, 9)}     # cells.json 한국어판
print("악화 입증: 그림 16-1", sum(v[0] for v in fig.values()), "칸 / 사이트", sum(v[0] for v in site.values()), "칸")
print("14장 칸 수: 그림 16-1", fig["14장"][1], "/ 사이트", site["14장"][1], "(감도 행 3칸 포함)")
