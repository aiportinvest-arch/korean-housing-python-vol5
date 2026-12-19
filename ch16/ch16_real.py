# 16장 실제 실행: 원고 → raw → ledger → tables → cells → finds → 화면(index.html) 전 과정을 임시 폴더 사본에서 다시 돌리고,
# 사이트에 있는 산출물과 같은지, 오늘 화면의 '4 / 1 / 79칸'이 어디서 나오는지 센다. 원본 폴더에는 쓰지 않는다.
# 실행: AIPORT_ROOT=<앱 루트> python ch16_real.py   (몇 초)
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 주고 다시 실행하세요.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
W = ROOT / "book9_web"
DH = W / "data_housinglab"
tmp = Path(tempfile.mkdtemp(prefix="ch16_"))
work = tmp / "data_housinglab"
shutil.copytree(DH, work, ignore=shutil.ignore_patterns("raw_*.json", "ledger.json", "tables.json", "cells.json"))
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))

print("(1) 자료 도구를 순서대로 다시 돌린다")
for tool in ("parse_book9.py", "build_ledger.py", "build_tables.py", "build_cells.py", "build_finds.py"):
    r = subprocess.run([sys.executable, "-I", "-B", str(work / "tools" / tool)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    last = [l for l in r.stdout.splitlines() if l.strip()]
    print(f"  $ {tool}: " + " / ".join(x[:110] for x in last[-3:]))
for n in ("raw_ko.json", "ledger.json", "tables.json", "cells.json", "texts_ko.json"):
    print(f"    {n:14s} 사이트 것과 같음: {load(work / n) == load(DH / n)}")
print("    원고 지문(sha256 앞 16):", load(work / "raw_ko.json")["sha256"], "| ledger 에 적힌 것:", load(DH / "ledger.json")["built_from"]["ko"]["sha256_16"])
ra, rb = load(work / "raw_ko.json"), load(DH / "raw_ko.json")
print("    raw_ko 에서 지문 말고 같은 것: 장", ra["chapters"] == rb["chapters"], "/ 표 A-1", ra["A1"] == rb["A1"],
      "| ledger 본문(editions) 같음:", load(work / "ledger.json")["editions"] == load(DH / "ledger.json")["editions"])

# (2) 화면 빌드: build_housinglab.main() 을 출력 폴더만 임시로 바꿔 부른다
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("bhl", W / "build_housinglab.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.DATA, B.OUT, B.HERE = work, tmp / "site_housinglab", tmp     # HERE 를 바꾸면 3D 자산 복사는 건너뛴다
print("(2) build_housinglab.main() →")
rc = B.main()
print("    반환값(1이면 금지어 발견):", rc)
page = (tmp / "site_housinglab" / "ko" / "index.html").read_text(encoding="utf-8")
old = W / "site_housinglab" / "ko" / "index.html"
oldp = old.read_text(encoding="utf-8") if old.is_file() else ""
print("    새 ko/index.html 이 폴더에 있던 빌드와 같음:", oldp == page)
extra = re.findall(r"<script src=\"/load3d[^>]*></script>", oldp)
print("    폴더 빌드에만 있는 줄:", extra, "| 그 줄을 빼면 같음:", re.sub(r"<script src=\"/load3d[^>]*></script>\n?", "", oldp) == page)

# (3) 화면에서 센다
tabs = re.findall(r'<button type="button" data-tab="(\w+)"', page)
print("(3) 탭:", tabs)
finds = re.search(r'<div class="finds">(.*?)</div></div>', page, re.S).group(1)
print("    ① 책이 찾은 것:", [re.sub(r"<[^>]+>", " ", x).split()[:3] for x in finds.split("<div>") if x])
cmap = re.search(r'data-pane="cmap"(.*?)data-pane="ladder"', page, re.S).group(1)
cells = re.findall(r'class="cell (\w+)" data-cell="([^"]+)"[^>]*data-sm="(\w+)"', cmap)
print("    ② 비교 지도 네모:", len(cells), "개, 색:", dict(Counter(c[0] for c in cells)))
print("       기본 표본만:", dict(Counter(c[0] for c in cells if c[2] == "main")), "| 민감도:", dict(Counter(c[0] for c in cells if c[2] == "sens")))
print("       악화 입증 칸:", [c[1] for c in cells if c[0] == "shown_worse"])
led = re.search(r'data-pane="ledger"(.*)', page, re.S).group(1)
rows = re.findall(r'<tr data-codes="([^"]*)"', led)
print("    ⑨ 장 카드", led.count('<section class="chap"'), "개, 판정 행", len(rows), "개, 코드:", dict(Counter(k for r in rows for k in r.split())))
seal = re.search(r'data-pane="seal"(.*?)data-pane="ledger"', page, re.S).group(1)
print("    ⑧ 봉인 표 행", seal.split("</thead>")[1].count("<tr>"), "개, 정정 카드", seal.count('<section class="chap"'), "개")

# (4) 장별 칸 수와 판정: 책 그림 16-1(검정한 칸 전부, 기본 표본)과 사이트(대표 칸, 감도 포함) 비교
C = load(work / "cells.json")
ko = [c for c in C["cells"] if c["ed"] == "ko"]
byt = {}
for c in ko:
    k = next((p for p in ("shown_worse", "shown_better") if p in c["code"]), "below_yard" if "below_yard" in c["code"] else "기타")
    byt.setdefault(c["table"], Counter())[k] += 1
print("(4) 사이트 cells.json 표별:", {t: dict(v) for t, v in byt.items()})
print("    counts:", C["counts"]["ko"], "| finds 문장:", load(work / "texts_ko.json")["finds"][2]["cap"])

# (5) 16장 자체는 칸이 없다: 16장 표는 판정 칸(대괄호)이 없어 cells·ledger 행에 오르지 않는다
T = load(work / "tables.json")["editions"]["ko"]
for t in (t for t in T if t["ch"] == 16):
    print(f"(5) {t['id']} {t['section']}: {len(t['rows'])}행, 대괄호 칸 {sum('[' in x for r in t['rows'] for x in r)}")
shutil.rmtree(tmp)
