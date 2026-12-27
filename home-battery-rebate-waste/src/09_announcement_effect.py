"""Step 9. The announcement effect: did consumers change behaviour between the announcement and the rule change?
The department first said on 15 December 2025 that the rebate would be adjusted from 1 May 2026; the regulator
published the tiers on 17 February 2026; they took effect on 1 May 2026.
We treat anything consumers did differently in between as part of the policy response (a shift in mindset
caused by the regulation change), not as noise. Two things can show it:
  (a) size: do March and April batteries sit above the trend that held before the announcement?
  (b) volume: how many batteries were pulled forward into the weeks before the deadline?
  Input : results/australia_home_batteries_monthly.csv (step 1), data/raw/cer_national_monthly_from_postcode_files.csv (step 7)
  Output: results/announcement_effect.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd
from scipy import stats

from common import RAW, RESULTS, load_monthly, save_numbers

d = load_monthly()
P = pd.read_csv(RAW / "cer_national_monthly_from_postcode_files.csv", index_col="month")
y = d.avg_size_kWh.values
T = np.arange(15.)


def pre_trend(fit, last):
    """Straight line through the first `fit` months; forecast with a 95% prediction interval up to month index `last`."""
    X = np.c_[np.ones(fit), T[:fit]]
    beta = np.linalg.solve(X.T @ X, X.T @ y[:fit])
    s2 = ((y[:fit] - X @ beta) ** 2).sum() / (fit - 2)
    tcrit = stats.t.ppf(.975, fit - 2)
    out = []
    for t in range(fit, last + 1):
        x = np.array([1, T[t]])
        pred = x @ beta
        se = np.sqrt(s2 * (1 + x @ np.linalg.inv(X.T @ X) @ x))
        out.append(dict(month=d.index[t], actual_kWh=y[t], pre_announcement_trend_kWh=pred,
                        gap_kWh=y[t] - pred, gap_lo=y[t] - pred - tcrit * se, gap_hi=y[t] - pred + tcrit * se))
    return beta[1], pd.DataFrame(out).set_index("month")


# Two possible dates for "before the announcement":
#  - first public signal: 15 December 2025 (the department says adjustments will start on 1 May 2026): fit July to November 2025
#  - detailed rules: 17 February 2026 (the regulator publishes the tiers): fit July 2025 to January 2026
slope_dec, R_dec = pre_trend(5, 10)
slope, R = pre_trend(7, 10)
R_dec.insert(0, "fit_window", "Jul-Nov 2025 (before 15 Dec 2025 signal)")
R.insert(0, "fit_window", "Jul 2025-Jan 2026 (before 17 Feb 2026 rules)")
pd.concat([R_dec, R]).round(2).to_csv(RESULTS / "announcement_effect.csv")
print(f"trend before the 15 Dec 2025 signal : {slope_dec:.2f} kWh per month")
print(R_dec.round(1).to_string())
print(f"\ntrend before the 17 Feb 2026 rules : {slope:.2f} kWh per month")
print(R.round(1).to_string())

ins = P.national_installations
share_mar_apr = ins.loc["2026-03":"2026-04"].sum() / ins.loc["2025-07":"2026-09"].sum() * 100
share_apr = ins.loc["2026-04"] / ins.loc["2025-07":"2026-09"].sum() * 100
base = ins.loc["2025-10":"2026-01"].mean()
le28 = lambda m: d.loc[m, "pct_0_14kWh"] + d.loc[m, "pct_14_28kWh"]
num = dict(
    pre_trend_per_month=slope, gap_mar=R.gap_kWh["2026-03"], gap_apr=R.gap_kWh["2026-04"],
    pre_trend_per_month_dec_signal=slope_dec, gap_dec_signal_dec=R_dec.gap_kWh["2025-12"], gap_dec_signal_jan=R_dec.gap_kWh["2026-01"], gap_dec_signal_feb=R_dec.gap_kWh["2026-02"], gap_dec_signal_mar=R_dec.gap_kWh["2026-03"], gap_dec_signal_apr=R_dec.gap_kWh["2026-04"], step_vs_dec_signal_trend=R_dec.gap_kWh["2026-05"], step_dec_lo=R_dec.gap_lo["2026-05"], step_dec_hi=R_dec.gap_hi["2026-05"],
    step_vs_pre_announcement_trend=R.gap_kWh["2026-05"], step_lo=R.gap_lo["2026-05"], step_hi=R.gap_hi["2026-05"],
    share_installs_mar_apr_pct=share_mar_apr, share_installs_apr_pct=share_apr,
    april_installs_over_oct_jan_average=ins.loc["2026-04"] / base,
    share_up_to_28kwh_apr_pct=le28("2026-04"), share_up_to_28kwh_may_pct=le28("2026-05"))
print()
for k_, v in num.items():
    print(f"{k_:36s} {v:10.2f}")
save_numbers("09", num)
