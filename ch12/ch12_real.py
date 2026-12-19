# 12장 실제 실행: 사이트 자료 도구(build_tables·build_loans_rent)를 임시 폴더 사본에서 그대로 돌려
# 12장 표가 사이트 어디에 실리고 어디에 안 실리는지 확인하고, 11장 저장 결과(집주인 쪽 보증금 사건)와 대조한다.
# 원본 폴더에는 아무것도 쓰지 않는다. 실행: AIPORT_ROOT=<앱 루트> python ch12_real.py
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 주고 다시 실행하세요.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
DH = ROOT / "book9_web" / "data_housinglab"
work = Path(tempfile.mkdtemp(prefix="ch12_")) / "data_housinglab"
shutil.copytree(DH / "tools", work / "tools")
for n in ("raw_en.json", "raw_ko.json", "raw_es.json"):
    shutil.copy(DH / n, work / n)


def run(tool):
    r = subprocess.run([sys.executable, "-I", "-B", str(work / "tools" / tool)], capture_output=True, text=True, encoding="utf-8")
    print(f"$ {tool}\n  " + r.stdout.strip().replace("\n", "\n  "))
    assert r.returncode == 0, r.stderr


run("build_tables.py")
run("build_loans_rent.py")
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
new, old = load(work / "tables.json"), load(DH / "tables.json")
print("(1) 임시 폴더에서 다시 만든 tables.json == 사이트의 tables.json :", new == old)
print("    loans_rent.json 도 같은가 :", load(work / "loans_rent.json") == load(DH / "loans_rent.json"))

ko = new["editions"]["ko"]
print("(2) 한국어판 12장 표")
for t in (t for t in ko if t["ch"] == 12):
    print(f"    {t['id']} 표 {t['no'] or '(번호 없음)'} — {t['caption'] or t['section']}")
    for r in [t["head"]] + t["rows"]:
        print("      | " + " | ".join(r))
    print("      대괄호(구간) 칸 수:", sum("[" in c for r in t["rows"] for c in r))

t121 = next(t for t in ko if t["no"] == "12-1")


def eok(s):  # '4조 3,347억 원' -> 43347 (억 원)
    m = re.match(r"(?:(\d+)조\s*)?([\d,]+)억", s)
    return int(m.group(1) or 0) * 10000 + int(m.group(2).replace(",", ""))


print("(3) 사이트가 읽은 원고 글자에서 건당 금액을 다시 계산(억 원)")
for y, acc, n, sub, nsub in t121["rows"]:
    a, k = eok(acc), int(n.replace(",", "").rstrip("건"))
    print(f"    {y}: 사고 {a:,} / {k:,}건 = {a / k:.2f}  |  대위변제 {eok(sub):,}  같은 해 비 {eok(sub) / a:.2f}")

lr = load(work / "loans_rent.json")["editions"]
chs = {t["id"]: t["ch"] for t in ko}
print("(4) build_loans_rent 의 한국어판 선택:", {g: [(i, chs[i]) for i in ids] for g, ids in lr["ko"].items()})
print("    12장 표가 들어갔나:", any(chs[i] == 12 for ids in lr["ko"].values() for i in ids))

# (5) 지금 사이트의 ④ 탭은 loans_rent.json 이 아니라 cells.json 과 cells_panes.LOANS 로 만든다
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "book9_web" / "src_housinglab"))
import cells_panes as CP  # noqa: E402
cells = load(DH / "cells.json")
tabs = [t for t in cells["tables"] if t["ed"] == "ko" and t["group"] in CP.LOANS]
print("(5) ④ 대출·전세·세금 탭의 표:", [(t["table"], t["group"], sum(c["tid"] == t["tid"] for c in cells["cells"])) for t in tabs])
print("    build_housinglab.py 가 loans_rent.json 을 읽는가:", "loans_rent" in (ROOT / "book9_web" / "build_housinglab.py").read_text(encoding="utf-8"))
print("    cells.json 에 12장 칸이 있는가:", any(c["ed"] == "ko" and c["ch"] == 12 for c in cells["cells"]))

led = load(DH / "ledger.json")["editions"]["ko"]["chapters"]
c12 = next(c for c in led if c["ch"] == 12)
print("(6) 결과 대장 12장 카드: 판정 행", len(c12["rows"]), "개")
print("    질문:", c12["question"])
print("    ① 한눈에 질문 카드(판정 행이 있는 장 앞 8개):", [c["ch"] for c in led if c["rows"]][:8])

# (7) 11장 저장 결과(bfix 재계산, K1v2): 집주인 쪽 보증금 사건 — 12장 본문의 '약 60%'·'16%' 대조
R = ROOT / "book9_realestate" / "results9_gcp" / "bfix" / "results9" / "bfixr_1b_ii_v2"
for s in ("H_CAP_APT", "H_NONCAP_APT"):
    j = load(R / f"K1v2_{s}" / "main.json")
    g = j["ledger_report"][f"{s}-gap"]
    w, dd, sh = g["windows"], g["deposit_down"], g["shortfall_vs_reserve"]
    print(f"(7) {s}: 위험당 수익 차 {j['d'][0]:+.3f} [{j['lo'][0]:+.3f}, {j['hi'][0]:+.3f}] B={j['B']} 코드 {j['code']}")
    print(f"    보증금 감소 창 {dd}/{w} = {dd / w:.1%},  자기자본 10/25/50% 초과 {sh['0.1']}/{sh['0.25']}/{sh['0.5']}"
          f" (25% 초과 {sh['0.25'] / w:.1%})")
