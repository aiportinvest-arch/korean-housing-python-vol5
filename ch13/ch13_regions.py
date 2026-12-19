"""13장 지도 값 — 사이트 도구 build_regions.py 의 한국 부분(시도 평균가·서울 25구 4층)을 같은 식으로 다시 계산해
사이트가 읽는 regions.json 과 대조한다. build_regions.py 는 실행하면 regions.json 을 다시 쓰므로 부르지 않고 식만 옮겼다.
서술 통계(판정 없음)."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 환경 변수(앱 루트 폴더)를 지정하고 다시 실행하십시오."); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
GEO = ROOT / "book9_realestate" / "data9" / "geo"
SITE = ROOT / "book9_web" / "data_housinglab" / "regions.json"
REF, START = "202606", "201606"


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def rone(stat):                       # build_regions.py 11~15행과 같은 식: (지역 이름, 'YYYYMM') → 값
    out = {}
    for r in J(GEO / "rone" / f"rone_{stat}_MM.json")["rows"]:
        out[(r.get("CLS_FULLNM") or r.get("CLS_NM") or "", r["WRTTIME_IDTFR_ID"])] = r["DTA_VAL"]
    return out


price, idx, jr, conv = (rone(s) for s in ("A_2024_00060", "A_2024_00045", "A_2024_00072", "A_2024_00156"))
SHORT = {"서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천", "광주광역시": "광주", "대전광역시": "대전",
         "울산광역시": "울산", "세종특별자치시": "세종", "경기도": "경기", "강원특별자치도": "강원", "강원도": "강원", "충청북도": "충북",
         "충청남도": "충남", "전북특별자치도": "전북", "전라북도": "전북", "전라남도": "전남", "경상북도": "경북", "경상남도": "경남", "제주특별자치도": "제주"}
sido = {}
for f in J(GEO / "geo_kr_sido.geojson")["features"]:
    p = f["properties"]; nm = p.get("SIDO_NM") or p.get("CTPRVN_NM") or p.get("name"); sh = SHORT.get(nm, nm)
    v = price.get((sh, REF))
    if v is None and sh in ("광주", "전남"):
        v = price.get((f"전남광주>{sh}", REF))
    sido[nm] = round(v / 1e5, 3) if v is not None else None      # 천 원 → 억 원

GU = [f["properties"]["SIGUNGU_NM"] for f in J(GEO / "geo_kr_seoul_gu.geojson")["features"]]


def keys(tbl):
    k = {a.split(">")[-1]: a for (a, t) in tbl if a.startswith("서울>") and a.split(">")[-1] in GU}
    assert len(k) == 25
    return k


kp, ki, kj, kc = keys(price), keys(idx), keys(jr), keys(conv)
lastc = max(t for (k, t) in conv if k == kc["종로구"] and t <= REF)
mine = {"kr_sido_price": sido,
        "kr_gu_price": {g: round(price[(kp[g], REF)] / 1e5, 3) for g in GU},
        "kr_gu_growth": {g: round((idx[(ki[g], REF)] / idx[(ki[g], START)] - 1) * 100, 2) for g in GU},
        "kr_gu_jeonse": {g: round(jr[(kj[g], REF)], 2) for g in GU},
        "kr_gu_conv": {g: round(conv[(kc[g], lastc)], 2) for g in GU}}

site = {l["id"]: l for l in J(SITE)["layers"]}
print(f"전환율 기준 달 {lastc}, 서울 구 {len(GU)}개, 시도 {len(sido)}개")
for lid, vals in mine.items():
    sv = site[lid]["values"]
    diff = max(abs(vals[k] - sv[k]) for k in vals if vals[k] is not None)
    top = sorted(((v, k) for k, v in vals.items() if v is not None), reverse=True)
    print(f"\n[{lid}] 단위 {site[lid]['unit']}, 그림 {site[lid]['fig']}, 사이트 값과 최대 차이 {diff:.3g}")
    print("  위 3:", ", ".join(f"{k} {v:g}" for v, k in top[:3]))
    print("  아래 3:", ", ".join(f"{k} {v:g}" for v, k in top[-3:]))
    vs = sorted(v for v, _ in top); m = len(vs)
    print(f"  중앙값 {vs[m // 2] if m % 2 else (vs[m // 2 - 1] + vs[m // 2]) / 2:g}")

# 임대수익률 근사(3장): 전환율 × 전세가율
gy = {g: mine["kr_gu_conv"][g] * mine["kr_gu_jeonse"][g] / 100 for g in GU}
s = sorted(gy.items(), key=lambda x: x[1])
print("\n[근사 총임대수익률 = 전환율 × 전세가율] 낮은 3:", ", ".join(f"{k} {v:.2f}%" for k, v in s[:3]),
      "/ 높은 3:", ", ".join(f"{k} {v:.2f}%" for k, v in s[-3:]))
import numpy as np                                             # noqa: E402
x = np.array([mine["kr_gu_price"][g] for g in GU]); y = np.array([mine["kr_gu_jeonse"][g] for g in GU])
print(f"[구별 매매가와 전세가율의 상관] {np.corrcoef(x, y)[0, 1]:+.2f} (25개 구, 서술)")
