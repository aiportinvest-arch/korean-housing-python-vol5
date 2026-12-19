# 16장 실제 실행 2: ⑧ 사전 등록 탭의 '봉인 지문(앞 16자리)'을 엔진 쪽 봉인 기록(prereg9/SEAL_*.json)과 대조한다.
# seal9.py 의 봉인 규칙(파일별 sha256 → 'hash  경로' 줄을 정렬해 이은 글의 sha256)을 그대로 다시 계산하고,
# 봉인에 적힌 파일이 지금도 같은 내용인지 읽기만 해서 확인한다. 아무것도 쓰지 않는다.
# 실행: AIPORT_ROOT=<앱 루트> python ch16_seal.py
import hashlib
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 주고 다시 실행하세요.")
    sys.exit(0)
ML = Path(os.environ["AIPORT_ROOT"])
B9 = ML / "book9_realestate"
site = json.loads((ML / "book9_web" / "data_housinglab" / "seal_errata.json").read_text(encoding="utf-8"))
NAME = {"1a": "1a", "1b-la": "1b_la", "1b-i-a": "1b_i_a", "1b-i-b": "1b_i_b", "1b-ii": "1b_ii", "1b-ii v2": "1b_ii_v2", "bfix": "bfix"}


def path(rel: str) -> Path:          # seal9.py 18~19행과 같은 규칙
    return ML / rel if rel.startswith("book8_") else B9 / rel


print(f"{'묶음':9s} {'사이트 지문':17s} {'기록 지문 앞16':17s} 재계산 일치  봉인 시각(UTC)        파일  지금도 같은 파일")
for s in site["seals"]["ko"]:
    p = B9 / "prereg9" / f"SEAL_{NAME[s['bundle']]}_v1.json"
    rec = json.loads(p.read_text(encoding="utf-8"))
    files = rec["files"]
    canon = "\n".join(f"{v}  {k}" for k, v in sorted(files.items()))      # seal9.py 32~33행
    again = hashlib.sha256(canon.encode()).hexdigest()
    same_now = 0
    missing = []
    for rel, h in files.items():
        q = path(rel)
        if not q.is_file():
            missing.append(rel)
        elif hashlib.sha256(q.read_bytes()).hexdigest() == h:
            same_now += 1
    print(f"{s['bundle']:9s} {s['hash16']:17s} {rec['seal_sha256'][:16]:17s} "
          f"{str(again == rec['seal_sha256'] and again[:16] == s['hash16']):6s}  {rec['sealed_utc']:21s} {len(files):4d}  {same_now}/{len(files)}"
          + (f"  (없는 파일 {len(missing)})" if missing else ""))

# 정정 카드 두 장의 지문도 같은 기록에서 나오는지
print("정정 카드:")
for e in site["entries"]:
    if "ko" in e["editions"]:
        print(f"  {e['title']['ko'][:24]:26s} 지문 {e['seal16']}  봉인 {e.get('sealed_utc') or e['date_utc']}")
