"""Capítulo 13, mapas: recalcula la parte coreana de la herramienta
del sitio build_regions.py (precios por provincia, cuatro capas de
distritos de Seúl) con las mismas fórmulas y compara con el
regions.json del sitio. Correr la herramienta reescribiría ese
archivo, así que solo se copian las fórmulas. Sin veredictos."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Defina AIPORT_ROOT (carpeta raíz de la app) y repita.")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
GEO = ROOT / "book9_realestate" / "data9" / "geo"
SITE = ROOT / "book9_web" / "data_housinglab" / "regions.json"
REF, START = "202606", "201606"


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def rone(stat):     # build_regions.py lines 11-15
    out = {}
    rows = J(GEO / "rone" / f"rone_{stat}_MM.json")["rows"]
    for r in rows:
        k = r.get("CLS_FULLNM") or r.get("CLS_NM") or ""
        out[(k, r["WRTTIME_IDTFR_ID"])] = r["DTA_VAL"]
    return out


price, idx, jr, conv = (rone(s) for s in (
    "A_2024_00060", "A_2024_00045",
    "A_2024_00072", "A_2024_00156"))
# Nombre oficial de provincia (código) -> nombre corto R-ONE, español
SIDO = {
    "11": ("\uc11c\uc6b8", "Seúl"),
    "21": ("\ubd80\uc0b0", "Busan"),
    "22": ("\ub300\uad6c", "Daegu"),
    "23": ("\uc778\ucc9c", "Incheon"),
    "24": ("\uad11\uc8fc", "Gwangju"),
    "25": ("\ub300\uc804", "Daejeon"),
    "26": ("\uc6b8\uc0b0", "Ulsan"),
    "29": ("\uc138\uc885", "Sejong"),
    "31": ("\uacbd\uae30", "Gyeonggi"),
    "32": ("\uac15\uc6d0", "Gangwon"),
    "33": ("\ucda9\ubd81", "Chungcheong del Norte"),
    "34": ("\ucda9\ub0a8", "Chungcheong del Sur"),
    "35": ("\uc804\ubd81", "Jeolla del Norte"),
    "36": ("\uc804\ub0a8", "Jeolla del Sur"),
    "37": ("\uacbd\ubd81", "Gyeongsang del Norte"),
    "38": ("\uacbd\ub0a8", "Gyeongsang del Sur"),
    "39": ("\uc81c\uc8fc", "Jeju"),
}
SEOUL = "\uc11c\uc6b8"                # la palabra "Seúl" en coreano
JOINT = "\uc804\ub0a8\uad11\uc8fc"    # etiqueta Jeonnam-Gwangju
# nombre coreano del distrito -> romanizado
GUEN = {
    "\uc885\ub85c\uad6c": "Jongno", "\uc911\uad6c": "Jung",
    "\uc6a9\uc0b0\uad6c": "Yongsan",
    "\uc131\ub3d9\uad6c": "Seongdong",
    "\uad11\uc9c4\uad6c": "Gwangjin",
    "\ub3d9\ub300\ubb38\uad6c": "Dongdaemun",
    "\uc911\ub791\uad6c": "Jungnang",
    "\uc131\ubd81\uad6c": "Seongbuk",
    "\uac15\ubd81\uad6c": "Gangbuk", "\ub3c4\ubd09\uad6c": "Dobong",
    "\ub178\uc6d0\uad6c": "Nowon",
    "\uc740\ud3c9\uad6c": "Eunpyeong",
    "\uc11c\ub300\ubb38\uad6c": "Seodaemun",
    "\ub9c8\ud3ec\uad6c": "Mapo", "\uc591\ucc9c\uad6c": "Yangcheon",
    "\uac15\uc11c\uad6c": "Gangseo", "\uad6c\ub85c\uad6c": "Guro",
    "\uae08\ucc9c\uad6c": "Geumcheon",
    "\uc601\ub4f1\ud3ec\uad6c": "Yeongdeungpo",
    "\ub3d9\uc791\uad6c": "Dongjak", "\uad00\uc545\uad6c": "Gwanak",
    "\uc11c\ucd08\uad6c": "Seocho", "\uac15\ub0a8\uad6c": "Gangnam",
    "\uc1a1\ud30c\uad6c": "Songpa",
    "\uac15\ub3d9\uad6c": "Gangdong",
}
sido = {}
for f in J(GEO / "geo_kr_sido.geojson")["features"]:
    short, en = SIDO[f["properties"]["SIDO_CD"]]
    v = price.get((short, REF))
    if v is None:                       # Gwangju, Jeonnam
        v = price.get((f"{JOINT}>{short}", REF))
    # miles de wones -> 100 millones de wones
    sido[en] = (f["properties"]["SIDO_NM"],
                round(v / 1e5, 3) if v is not None else None)

GU = [f["properties"]["SIGUNGU_NM"] for f in
      J(GEO / "geo_kr_seoul_gu.geojson")["features"]]


def keys(tbl):
    k = {a.split(">")[-1]: a for (a, t) in tbl
         if a.startswith(SEOUL + ">") and a.split(">")[-1] in GU}
    assert len(k) == 25
    return k


kp, ki, kj, kc = keys(price), keys(idx), keys(jr), keys(conv)
jongno = "\uc885\ub85c\uad6c"
lastc = max(t for (k, t) in conv if k == kc[jongno] and t <= REF)
mine = {
    "kr_gu_price": {g: round(price[(kp[g], REF)] / 1e5, 3)
                    for g in GU},
    "kr_gu_growth": {g: round((idx[(ki[g], REF)]
                               / idx[(ki[g], START)] - 1) * 100, 2)
                     for g in GU},
    "kr_gu_jeonse": {g: round(jr[(kj[g], REF)], 2) for g in GU},
    "kr_gu_conv": {g: round(conv[(kc[g], lastc)], 2) for g in GU}}

site = {l["id"]: l for l in J(SITE)["layers"]}
print(f"mes de la tasa de conversión {lastc}, distritos {len(GU)}, "
      f"provincias {len(sido)}")
UNIT = {"kr_sido_price": "100 millones de wones",
        "kr_gu_price": "100 millones de wones",
        "kr_gu_growth": "%, nominal 10 años",
        "kr_gu_jeonse": "%", "kr_gu_conv": "%"}


def show(lid, vals, sitevals):
    """vals: {nombre: (clave del sitio, valor)}"""
    diff = max(abs(v - sitevals[k]) for k, v in vals.values()
               if v is not None)
    top = sorted(((v, e) for e, (k, v) in vals.items()
                  if v is not None), reverse=True)
    fig = site[lid]["fig"]
    print(f"\n[{lid}] unidad {UNIT[lid]}, figura {fig}, mayor "
          f"diferencia con el sitio {diff:.3g}")
    print("  3 mayores:", ", ".join(f"{k} {v:g}" for v, k in top[:3]))
    print("  3 menores:", ", ".join(f"{k} {v:g}" for v, k in top[-3:]))
    vs = sorted(v for v, _ in top)
    m = len(vs)
    med = vs[m // 2] if m % 2 else (vs[m // 2 - 1] + vs[m // 2]) / 2
    print(f"  mediana {med:g}")


show("kr_sido_price", sido, site["kr_sido_price"]["values"])
for lid, vals in mine.items():
    show(lid, {GUEN[g]: (g, v) for g, v in vals.items()},
         site[lid]["values"])

# renta aproximada (capítulo 3): tasa de conversión x razón
gy = {GUEN[g]: mine["kr_gu_conv"][g] * mine["kr_gu_jeonse"][g] / 100
      for g in GU}
s = sorted(gy.items(), key=lambda x: x[1])
print("\n[renta bruta aprox. = tasa de conversión x razón jeonse]")
print("  3 menores:", ", ".join(f"{k} {v:.2f}%" for k, v in s[:3]))
print("  3 mayores:", ", ".join(f"{k} {v:.2f}%" for k, v in s[-3:]))
import numpy as np                                    # noqa: E402
x = np.array([mine["kr_gu_price"][g] for g in GU])
y = np.array([mine["kr_gu_jeonse"][g] for g in GU])
print(f"[correlación de precio y razón jeonse por distrito] "
      f"{np.corrcoef(x, y)[0, 1]:+.2f} (25 distritos, descriptivo)")
