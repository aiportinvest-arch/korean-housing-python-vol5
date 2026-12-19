"""1장 사이트 — '① 한눈에' 탭의 숫자(79칸, 악화 4 / 개선 1)와 질문 카드 8장을 사이트 자료 JSON 에서 다시 센다.

사이트 빌드(build_housinglab.py, src_housinglab/cells_panes.py, data_housinglab/tools/build_finds.py)를 불러오지 않고
같은 규칙을 다시 적었다. 읽기만 한다. 실행 전 환경 변수 AIPORT_ROOT.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 먼저 지정하세요."); sys.exit(1)
DATA = Path(os.environ["AIPORT_ROOT"]) / "book9_web" / "data_housinglab"
cells = json.loads((DATA / "cells.json").read_text(encoding="utf-8"))
led = json.loads((DATA / "ledger.json").read_text(encoding="utf-8"))
texts = json.loads((DATA / "texts_ko.json").read_text(encoding="utf-8"))

PRIORITY = ("shown_worse", "shown_better", "shown_other", "anomaly", "uncertain")   # cells_panes.py 12행


def prim(c):
    """칸 색 = 코드 목록에서 우선순위가 가장 높은 것(없으면 uncertain) — cells_panes.prim 과 같은 규칙."""
    return next((k for k in PRIORITY if k in c["code"]), "uncertain")


ko = [c for c in cells["cells"] if c["ed"] == "ko" and c["has_interval"]]
n = len(ko)
cnt = Counter(prim(c) for c in ko)
print(f"[한눈에·큰 숫자] 구간이 실린 칸 {n}개 / 악화 입증 {cnt['shown_worse']} / 개선 입증 {cnt['shown_better']} / 나머지 {n - cnt['shown_worse'] - cnt['shown_better']}")
print("  build_finds 가 저장한 counts:", cells["counts"]["ko"])
for f in texts["finds"]:
    print(f"  카드: {f['big']:<12} | {f['cap']}")

print("\n[판정이 붙은 칸]")
for c in ko:
    if prim(c) in ("shown_worse", "shown_better"):
        print(f"  표 {c['table']:<5} {' · '.join(c['row'])} · {c['col']}: {c['point']} [{c['lo']}, {c['hi']}] -> {prim(c)}")

print("\n[비교 지도 블록] 표 번호 (칸 수)")
blk = Counter(c["table"] for c in ko)
print("  " + ", ".join(f"{t}({k})" for t, k in blk.items()))

print("\n[코드 목록과 화면 색이 다른 칸] (코드에 below_yard 가 있지만 색은 불확실)")
for c in ko:
    if "below_yard" in c["code"]:
        print(f"  표 {c['table']} {' · '.join(c['row'])} · {c['col']}: 코드 {c['code']} -> 색 {prim(c)} / 글자 '{c['verdict_text']}'")


def first_sentence(s, k):
    m = re.match(r"(.+?[.。!?])(\s|$)", s); out = m.group(1) if m else s
    return out if len(out) <= k else out[:k].rsplit(" ", 1)[0] + "…"


chs = led["editions"]["ko"]["chapters"]
print("\n[질문 카드] 표 줄이 있는 장만, 앞에서 8개 (build_housinglab.overview 123행)")
print("  표 줄이 없는 장:", [c["ch"] for c in chs if not c["rows"]])
for c in [c for c in chs if c["rows"]][:8]:
    print(f"  {c['ch']:>2}장 {c['title']} | {first_sentence(c['question'], 120)}")
print("  전체 장별 표 줄 수:", led["editions"]["ko"]["n_rows"])
