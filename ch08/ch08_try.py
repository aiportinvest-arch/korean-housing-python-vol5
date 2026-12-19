# ch08_try.py — 8장 직접 해 볼 것 (합성 자료, numpy·pandas).
# (1) q1a.event_stats 를 그대로 옮겨 가짜 사건 창 72개월에 적용한다.
# (2) q1b_ib.c08_X 의 '물가 상위 25%' 표시 규칙과 InflFam 의 (가)·(나) 통계를 가짜 CPI·집 수익 307개월로 계산한다.
# 모든 숫자는 난수로 만든 합성 자료다.
import numpy as np
import pandas as pd


def event_stats(df, cols, start, end):          # q1a.py 208-216 그대로
    z = df.loc[start:end]
    out = {}
    for c in cols:
        w = np.cumprod(1 + z[c].values); pk = np.maximum.accumulate(np.r_[1.0, w])[1:]
        dd = w / pk - 1; it = int(np.argmin(dd))
        prior = pk[it]; rec = next((k - it for k in range(it, len(w)) if w[k] >= prior), None)
        out[c] = {"maxdd": float(dd.min()), "periods_to_trough": it, "periods_trough_to_recover": rec}
    return out


g = np.random.default_rng(8)
idx = pd.period_range("2000-01", periods=96, freq="M").to_timestamp("M")
# 주식: 9개월 급락 뒤 반등 / 집: 부드럽게(φ 0.8) 천천히 내려 오래 머묾
eq = np.r_[np.full(6, 0.01), np.full(9, -0.065), np.full(81, 0.017)] + 0.02 * g.standard_normal(96)
shock = np.r_[np.full(6, 0.004), np.full(20, -0.012), np.full(70, 0.003)] + 0.004 * g.standard_normal(96)
hp = np.empty(96); hp[0] = shock[0]
for t in range(1, 96):
    hp[t] = 0.8 * hp[t - 1] + 0.2 * shock[t]
df = pd.DataFrame({"HOUSE": hp, "EQ": eq}, index=idx)
ev = event_stats(df, ["HOUSE", "EQ"], "2000-04", "2005-12")
for c, nm in (("HOUSE", "집"), ("EQ", "주식")):
    o = ev[c]; r = o["periods_trough_to_recover"]
    print(f"(1) {nm}: 최대 낙폭 {o['maxdd']*100:.1f}%, 창 시작→저점 {o['periods_to_trough']}개월, "
          f"저점→회복 {'창 안 미회복' if r is None else str(r) + '개월'}")

# (2) 물가 표시: 직전 12개월(그 달 포함) 누적 로그 CPI 가 전체 표본 75분위 이상
N = 307
cpi = 0.0022 + 0.0018 * g.standard_normal(N)
cpi[80:100] += 0.003; cpi[130:150] += 0.002; cpi[250:270] += 0.004          # 고물가 국면 셋
lc = np.log1p(cpi); c12 = np.full(N, np.nan)
cs = np.concatenate([[0.0], np.cumsum(lc)]); c12[11:] = cs[12:] - cs[:-12]
thr = np.nanquantile(c12, 0.75)
flag = (c12 >= thr).astype(float)
print(f"(2) 문턱(직전 12개월 물가) {np.expm1(thr)*100:.2f}%, 표시된 달 {int(flag.sum())}개 / {N}개월 "
      f"(유효 {int(np.isfinite(c12).sum())}개월의 {flag.sum()/np.isfinite(c12).sum()*100:.1f}%)")
runs = np.diff(np.r_[0, flag, 0]); print(f"    표시 구간 수(연속 덩어리) = {int((runs == 1).sum())}")

house = 0.002 + 0.006 * g.standard_normal(N) + 0.3 * (cpi - cpi.mean())     # 물가를 30%만 따라가는 집
cash = 0.0025 + 0.0005 * g.standard_normal(N)
n = flag.sum()
mh = ((np.log1p(house) - lc) * flag).sum() / n
mc = ((np.log1p(cash) - lc) * flag).sum() / n
print(f"    (가) 표시 달 집 실질 총수익(연) = expm1(12×{mh*100:.3f}%) = {np.expm1(12*mh)*100:+.2f}%  → 잣대 0 과 비교")
print(f"    (나) 집 − 예금 = {np.expm1(12*mh)*100:+.2f} − ({np.expm1(12*mc)*100:+.2f}) = {(np.expm1(12*mh)-np.expm1(12*mc))*100:+.2f}%p → 잣대 1%p 와 비교")
print(f"    전체 기간 집 실질(연) = {np.expm1(12*np.mean(np.log1p(house)-lc))*100:+.2f}%  (고물가 달만 따로 보면 달라진다)")
