# 부록 1·2용: 이 PC 원본(읽기 전용)의 파일 줄 수와 '정의만 있고 부르는 곳이 없는 함수'를 센다.
# 실행: AIPORT_ROOT=<앱 루트> python -I appx_scan.py   (파일을 읽기만 하고 아무것도 쓰지 않는다)
import ast
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 주고 다시 실행하세요.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
E9 = ROOT / "book9_realestate" / "engine9"
E8 = ROOT / "book8_digital_asset" / "engine8"
W = ROOT / "book9_web"
SITE = [W / "build_housinglab.py", W / "build_housing_site.py",
        *sorted((W / "data_housinglab" / "tools").glob("*.py")),
        W / "src_housinglab" / "cells_panes.py", W / "src_housinglab" / "hl_cells.js",
        W / "src_housinglab" / "hl.js", W / "src_housinglab" / "legal_footer.py"]


def nlines(p: Path) -> int:
    return len(p.read_text(encoding="utf-8").splitlines())


def show(title, files, base):
    print(f"== {title}")
    for p in files:
        print(f"{str(p.relative_to(base)).replace(os.sep, '/'):42s} {nlines(p):5d}")


engine9 = sorted(E9.glob("*.py"))
show("engine9", engine9, E9.parent)
show("engine8 (인용한 둘)", [E8 / "core8.py", E8 / "ce8.py"], E8.parent)
show("site", SITE, W)

# 정의만 있고 이름이 다른 곳에 한 번도 나오지 않는 최상위 함수
pool = engine9 + [E8 / "core8.py", E8 / "ce8.py"] + [p for p in SITE if p.suffix == ".py"]
refs = pool + [p for p in sorted(E8.glob("*.py")) if p not in pool]   # 부르는 곳은 8권 엔진 전체에서도 찾는다
text = {p: p.read_text(encoding="utf-8") for p in refs}
print("== 정의만 있는 함수(이름이 정의 줄 밖에서 안 보임)")
for p in pool:
    try:
        tree = ast.parse(text[p])
    except SyntaxError as e:
        print("구문 오류", p.name, e)
        continue
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("__"):
            name = node.name
            rx = re.compile(r"\b" + re.escape(name) + r"\b")
            uses = sum(len(rx.findall(t)) for t in text.values())
            if uses <= 1:   # 정의 줄의 한 번뿐
                print(f"{p.relative_to(ROOT).as_posix()}:{node.lineno}  {name}")

# 동결 자료·결과 폴더가 이 PC에 있는지
fz = ROOT / "book9_realestate" / "data9" / "frozen"
rs = ROOT / "book9_realestate" / "results9_gcp"
print("== 자료·결과")
print("frozen csv", len(list(fz.glob("*.csv"))), "| results9_gcp json", len(list(rs.rglob("*.json"))))

# 이 책의 try 스크립트: 줄 수, 첫 줄 설명, 출력 파일 줄 수
# 한 폴더에 모두 둔 배치와 장별 폴더(chNN/) 배치 둘 다에서 찾는다
T = Path(__file__).resolve().parent
print("== try 스크립트")
for p in sorted(T.glob("ch*.py")) or sorted(T.parent.glob("ch*/ch*.py")):
    out = p.parent / "out" / (p.stem + ".txt")
    head = p.read_text(encoding="utf-8").splitlines()[0].lstrip("# ")[:44]
    print(f"{p.name:22s} {nlines(p):4d}  out {nlines(out) if out.is_file() else '없음':>4}  {head}")
