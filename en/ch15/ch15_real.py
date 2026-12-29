# Chapter 15, real run: call rules_pane of build_housinglab.py
# read-only to rebuild the account and tax rules tab in memory, then
# test on a temporary copy how ordinal table ids (b-numbers) shift
# when one table is inserted. Nothing is written to the app folders.
# Run: AIPORT_ROOT=<app root> python ch15_real.py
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
    print("Set AIPORT_ROOT (app root folder) and run again.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
W = ROOT / "book9_web"
DH = W / "data_housinglab"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "bhl", W / "build_housinglab.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)     # top level only, main() not called


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def name(x):
    """table number, else the section number of an uncaptioned one"""
    return x["no"] or "section " + x["section"].split()[0]


def label(x):
    s = x["section"]
    if x["no"]:
        return x["no"]
    return s.split()[0] if s[0].isdigit() else "(verdict table)"


tables = load(DH / "tables.json")
t = load(DH / "texts_ko.json")
pane = B.rules_pane(t, "ko", tables, B.LOC["ko"])
print("(1) RULE_TABLES['ko'] =", B.RULE_TABLES["ko"])
print("    rules_pane HTML:", len(pane), "characters,",
      pane.count("<details"), "<details> boxes")
boxes = re.findall(r"<summary>(.*?)</summary>(.*?)</details>",
                   pane, re.S)
for i, (s, body) in enumerate(boxes):
    nrow = body.count("<tr>") - 1
    nos = re.findall(r"(\d+)\S* \u00b7 (\d+[-.]\d+)",
                     html.unescape(s))
    print(f"    box {i + 1}: chapter {nos[0][0]}, {nos[0][1]} "
          f"({nrow} body rows, {body.count('<th>')} columns)")
print("    how-to-read boxes:", len(B.HOW2["rules"]["ko"]))

byid = {x["id"]: x for x in tables["editions"]["ko"]}
print("(2) source of the chosen tables")
for i in B.RULE_TABLES["ko"]:
    x = byid[i]
    how = ("caption" if x["caption"]
           else "no caption, section title used")
    print(f"    {i}: chapter {x['ch']}, {name(x)}, {how}, "
          f"ban_hit={x['ban_hit']}")
print("    Korean tables with ban_hit on (id, chapter):",
      [(x["id"], x["ch"]) for x in tables["editions"]["ko"]
       if x["ban_hit"]])

print("(3) how table_html treats cell text")
print("   ", B.md("**worse, shown** <b>tag</b> & sign"))

# (4) put one table before chapter 14 in a copy of the manuscript
tmp = Path(tempfile.mkdtemp(prefix="ch15_"))
work = tmp / "data_housinglab"
shutil.copytree(DH / "tools", work / "tools")
for n in ("raw_en.json", "raw_es.json"):
    shutil.copy(DH / n, work / n)
raw = load(DH / "raw_ko.json")
src = Path(raw["src"]).read_text(encoding="utf-8")
i14 = src.index("# 14\uc7a5")          # heading of chapter 14
extra = ("*\ud45c 13-9. (test table)*\n\n"   # Korean "Table"
         "| a | b |\n|---|---|\n| 1 | 2 |\n\n")
(tmp / "ko_test.md").write_text(src[:i14] + extra + src[i14:],
                                encoding="utf-8")
raw["src"] = str(tmp / "ko_test.md")
(work / "raw_ko.json").write_text(
    json.dumps(raw, ensure_ascii=False), encoding="utf-8")
r = subprocess.run(
    [sys.executable, "-I", "-B",
     str(work / "tools" / "build_tables.py")],
    capture_output=True, text=True, encoding="utf-8")
assert r.returncode == 0, r.stderr
moved = {x["id"]: x
         for x in load(work / "tables.json")["editions"]["ko"]}
print("(4) same ids after one table is added at the end of ch. 13")
for i in B.RULE_TABLES["ko"]:
    a, b = byid[i], moved[i]
    print(f"    {i}: was ch.{a['ch']} {label(a)}  ->  "
          f"now ch.{b['ch']} {label(b)}")


# (5) alternative: key by (chapter, number or section title)
def key(x):
    return (x["ch"], x["no"] or x["section"])


want = [key(byid[i]) for i in B.RULE_TABLES["ko"]]
found = {key(x): x["id"] for x in moved.values()}
print("(5) ids found again by the (chapter, number/section) key:")
print("   ", [found[k] for k in want])
print("    same cells:", all(
    moved[found[k]]["rows"] == byid[i]["rows"]
    for k, i in zip(want, B.RULE_TABLES["ko"])))
shutil.rmtree(tmp)
