# 15장 실제 실행: 사이트 빌드(build_housinglab.py)의 rules_pane 을 읽기 전용으로 불러 ⑦ 계좌·세금 규칙 탭 HTML 을
# 메모리에서 만들고, 원고에 표가 하나 끼어들 때 순서 id(b번호)가 어떻게 밀리는지 임시 사본으로 시험한다.
# 원본 폴더에는 아무것도 쓰지 않는다. 실행: AIPORT_ROOT=<앱 루트> python ch15_real.py
import html
import importlib.util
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
W = ROOT / "book9_web"
DH = W / "data_housinglab"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("bhl", W / "build_housinglab.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)          # 모듈 맨 위만 실행된다(main() 은 부르지 않는다)
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))

tables = load(DH / "tables.json")
t = load(DH / "texts_ko.json")
pane = B.rules_pane(t, "ko", tables, B.LOC["ko"])
print("(1) RULE_TABLES['ko'] =", B.RULE_TABLES["ko"])
print("    rules_pane HTML 길이", len(pane), "자, <details> 수", pane.count("<details"))
for s, body in re.findall(r"<summary>(.*?)</summary>(.*?)</details>", pane, re.S):
    nrow = body.count("<tr>") - 1
    print(f"    ▼ {html.unescape(s)}  (본문 {nrow}행, 열 {body.count('<th>')}개)")
print("    읽는 법 4칸:", [h for h, _ in B.HOW2["rules"]["ko"]])

byid = {x["id"]: x for x in tables["editions"]["ko"]}
print("(2) 고른 표의 출처: (id, 장, 번호, 캡션 유무, ban_hit)")
for i in B.RULE_TABLES["ko"]:
    x = byid[i]
    print(f"    {i}: {x['ch']}장 {x['no'] or '-'} 캡션={'있음' if x['caption'] else '없음 → 절 제목 ' + x['section']} ban_hit={x['ban_hit']}")
print("    ban_hit 이 켜진 한국어 표:", [(x["id"], x["ch"], x["section"]) for x in tables["editions"]["ko"] if x["ban_hit"]])

print("(3) table_html 이 칸 글자를 다루는 법")
print("   ", B.md("**악화 입증** <b>태그</b> & 기호"))

# (4) 순서 id 의 약점: 14장 앞에 표 하나를 끼운 원고 사본으로 build_tables 를 다시 돌린다
tmp = Path(tempfile.mkdtemp(prefix="ch15_"))
work = tmp / "data_housinglab"
shutil.copytree(DH / "tools", work / "tools")
for n in ("raw_en.json", "raw_es.json"):
    shutil.copy(DH / n, work / n)
raw = load(DH / "raw_ko.json")
src = Path(raw["src"]).read_text(encoding="utf-8")
i14 = src.index("# 14장")
extra = "*표 13-9. (시험용으로 끼운 표)*\n\n| 가 | 나 |\n|---|---|\n| 1 | 2 |\n\n"
(tmp / "ko_test.md").write_text(src[:i14] + extra + src[i14:], encoding="utf-8")
raw["src"] = str(tmp / "ko_test.md")
(work / "raw_ko.json").write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
r = subprocess.run([sys.executable, "-I", "-B", str(work / "tools" / "build_tables.py")], capture_output=True, text=True, encoding="utf-8")
assert r.returncode == 0, r.stderr
moved = {x["id"]: x for x in load(work / "tables.json")["editions"]["ko"]}
print("(4) 13장 끝에 표 하나를 끼운 사본에서 같은 id 가 가리키는 표")
for i in B.RULE_TABLES["ko"]:
    a, b = byid[i], moved[i]
    print(f"    {i}: 원래 {a['ch']}장 {a['no'] or a['section'][:12]}  →  사본 {b['ch']}장 {b['no'] or b['section'][:12]}")

# (5) 대안: (장, 표 번호 또는 절 제목) 열쇠로 찾으면 끼운 표와 상관없이 같은 표를 찾는다
key = lambda x: (x["ch"], x["no"] or x["section"])
want = [key(byid[i]) for i in B.RULE_TABLES["ko"]]
found = {key(x): x["id"] for x in moved.values()}
print("(5) (장, 번호/절) 열쇠로 다시 찾은 id:", [found[k] for k in want])
print("    내용이 같은가:", all(moved[found[k]]["rows"] == byid[i]["rows"] for k, i in zip(want, B.RULE_TABLES["ko"])))
shutil.rmtree(tmp)
