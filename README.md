# 한국 집, 증거만큼만 믿어라 — 파이썬 코드판 5권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다. 책이 따라가는 화면은 https://aiportfolioinvesting.com/housing-lab/ko/ 입니다.

## 구성

| 폴더 | 장 | 스크립트 | 실행 결과 |
|---|---|---|---|
| `ch01/` | 1장 무엇을, 어떻게 묻나 | ch01_real.py, ch01_site.py, ch01_try.py | out/ |
| `ch02/` | 2장 집값만 보면 | ch02_null.py, ch02_real.py, ch02_try.py | out/ |
| `ch03/` | 3장 임대수익까지 더하면 | ch03_cal.py, ch03_real.py, ch03_try.py | out/ |
| `ch04/` | 4장 대출을 끼면 | ch04_ledger_tests.py, ch04_real.py, ch04_try.py | out/ |
| `ch05/` | 5장 지수가 숨기는 위험: 한 채는 더 흔들린다 | ch05_phi_ledger.py, ch05_real.py, ch05_try.py | out/ |
| `ch06/` | 6장 본전까지 몇 년 | ch06_real.py, ch06_tax.py, ch06_try.py | out/ |
| `ch07/` | 7장 부동산을 더하면 | ch07_cover.py, ch07_real.py, ch07_try.py | out/ |
| `ch08/` | 8장 위기·금리·물가 때 | ch08_infl.py, ch08_real.py, ch08_try.py | out/ |
| `ch09/` | 9장 집을 가진 가계의 포트폴리오 | ch09_real.py, ch09_try.py | out/ |
| `ch10/` | 10장 팔고 싶을 때 못 판다면 | ch10_cov.py, ch10_events.py, ch10_real.py, ch10_try.py | out/ |
| `ch11/` | 11장 전세는 무이자 대출인가: 전세 끼고 사기 | ch11_long.py, ch11_real.py, ch11_trace.py, ch11_try.py | out/ |
| `ch12/` | 12장 세입자의 보증금 | ch12_real.py, ch12_try.py | out/ |
| `ch13/` | 13장 서울과 지방, 나눠 담으면 | ch13_real.py, ch13_regions.py, ch13_try.py | out/ |
| `ch14/` | 14장 세금과 대출 규제가 바꾼 수익 | ch14_decomp.py, ch14_real.py, ch14_try.py | out/ |
| `ch15/` | 15장 계좌에서 부동산을 담는 형태 | ch15_real.py, ch15_try.py | out/ |
| `ch16/` | 16장 결론 | ch16_real.py, ch16_seal.py, ch16_try.py | out/ |
| `appendix/` | 부록 스크립트 목록 | appx_scan.py | out/ |

## 실행

환경: Python 3.10 이상(저자 환경 3.13.9), numpy, pandas 2.2 이상, scipy, numba.

```
pip install -r requirements.txt
python -B ch01/ch01_try.py
```

- `chNN_try.py` 는 앱 소스 없이 돕니다. 숫자 자료는 스크립트가 만드는 합성 자료이거나 설명용 가정입니다.
- `chNN_real.py` 와 그 밖의 스크립트 중 엔진 함수나 동결 자료를 읽는 것은 앱 원본(`book9_realestate/`, `book8_digital_asset/`)이 있는 폴더를 환경 변수 `AIPORT_ROOT` 로 알려 주어야 돕니다. 이 저장소에는 앱 원본과 자료가 들어 있지 않습니다. 원본이 없으면 해당 스크립트는 안내 문구를 찍고 끝납니다. 이때는 `out/` 의 출력을 읽으십시오.
- `out/` 의 파일은 저자의 환경에서 실제로 돌려 얻은 출력입니다.
- 스크립트는 앱의 파일에 쓰지 않도록 짰습니다. 엔진을 불러오는 스크립트는 `PYTHONDONTWRITEBYTECODE=1` 과 `NUMBA_CACHE_DIR=임시폴더` 를 주고 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

라이선스: MIT (LICENSE).
