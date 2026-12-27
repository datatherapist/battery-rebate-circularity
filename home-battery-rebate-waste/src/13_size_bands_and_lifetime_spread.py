import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
# Step 13. Installations by size band, and how the timing result depends on the spread of battery lifetimes.
#   Input : results/australia_home_batteries_monthly.csv (step 1), results/numbers_03.json (step 3)
#   Output: results/size_band_installs_monthly.csv, size_band_response_baselines.csv,
#           size_band_support_vs_installs.csv, lifetime_spread_sensitivity.csv, numbers_13.json
#   Must run after step 3 and before step 14 (the figures).
import json
import warnings
from math import gamma

import numpy as np
import pandas as pd

from common import RESULTS, load_monthly, prof, save_numbers

warnings.filterwarnings("ignore")   # very large Weibull shapes overflow harmlessly to a retirement probability of 1
d = load_monthly()
num = {}

# ---- A. Installations by size band --------------------------------------------------------------
# Installations in a band = implied installations (capacity / average size) x the band's share of installations.
# The shares are the regulator's Figure 3.2 series; September 2026 is left out of the comparison below because
# capacity in every state fell by 36-71% from August, which suggests registrations are still arriving.
bands = {"0-14": "pct_0_14kWh", "14-28": "pct_14_28kWh", "28-50": "pct_28_50kWh", "50+": "pct_50_100kWh"}
cnt = pd.DataFrame({b: d.n * d[c] / 100 for b, c in bands.items()})
cnt["all"] = d.n
cnt.round(1).to_csv(RESULTS / "size_band_installs_monthly.csv")

post = cnt.loc["2026-05":"2026-08"].mean()
baselines = {
    "Feb": cnt.loc["2026-02"],
    "Feb-Mar": cnt.loc["2026-02":"2026-03"].mean(),
    "Jan-Mar": cnt.loc["2026-01":"2026-03"].mean(),
    "Dec-Apr": cnt.loc["2025-12":"2026-04"].mean(),
}
rows = []
for name, b in baselines.items():
    r = (post / b - 1) * 100
    rows.append(dict(baseline=name, **{k: round(float(r[k]), 1) for k in ["0-14", "14-28", "28-50", "50+", "all"]}))
resp = pd.DataFrame(rows)
resp.to_csv(RESULTS / "size_band_response_baselines.csv", index=False)
print("Change in mean monthly installations, May-Aug 2026 against each baseline (%)")
print(resp.to_string(index=False))

# Certificates per battery before (8.4 per kWh up to 50 kWh) and after 1 May 2026 (6.8, tiered at 14 and 28 kWh)
n3 = json.loads((RESULTS / "numbers_03.json").read_text())


def stc_before(s):
    return 8.4 * np.minimum(s, 50)


def stc_after(s):
    return 6.8 * (np.minimum(s, 14) + 0.6 * np.clip(s - 14, 0, 14) + 0.15 * np.clip(s - 28, 0, 22))


rep = {"0-14": 7, "14-28": 21, "28-50": 39, "50+": 60}          # representative size of each band, kWh
marg = {"0-14": n3["marginal_support_change_band1_pct"], "14-28": n3["marginal_support_change_band2_pct"],
        "28-50": n3["marginal_support_change_band3_pct"], "50+": 0.0}   # no support above 50 kWh before or after
base = baselines["Feb-Mar"]
tab = pd.DataFrame({"band": list(rep), "representative_kWh": list(rep.values())})
tab["total_support_change_pct"] = [(stc_after(s) / stc_before(s) - 1) * 100 for s in rep.values()]
tab["marginal_support_change_pct"] = tab.band.map(marg)
tab["installs_per_month_Feb_Mar"] = tab.band.map(base.round(0))
tab["installs_per_month_May_Aug"] = tab.band.map(post.round(0))
tab["change_installs_pct"] = ((tab.installs_per_month_May_Aug / tab.installs_per_month_Feb_Mar - 1) * 100).round(1)
tab["change_installs_abs"] = (tab.installs_per_month_May_Aug - tab.installs_per_month_Feb_Mar).round(0)
tab.round(2).to_csv(RESULTS / "size_band_support_vs_installs.csv", index=False)
print("\n" + tab.round(1).to_string(index=False))

# January 2026 against December 2025: the flat 9.7% cut, with no tiers, for comparison
jan = (cnt.loc["2026-01"] / cnt.loc["2025-12"] - 1) * 100
print("\nChange in installations, January 2026 against December 2025 (%)")
print(jan.round(1).to_string())
for b in ("0-14", "14-28", "28-50", "50+", "all"):
    num["jan_band_" + b.replace("-", "_").replace("+", "plus") + "_change_pct"] = float(jan[b])

lost28 = (post["28-50"] + post["50+"]) - (base["28-50"] + base["50+"])
below28 = (post["0-14"] + post["14-28"]) - (base["0-14"] + base["14-28"])
print(f"\ninstallations a month in the 28+ kWh bands: {lost28:+.0f}; below 28 kWh: {below28:+.0f}")
for b in ("0-14", "14-28", "28-50", "50+", "all"):
    key = b.replace("-", "_").replace("+", "plus")
    num[f"band_{key}_change_pct"] = float(((post[b] / base[b]) - 1) * 100)
    num[f"band_{key}_change_min_pct"] = float(resp[b].min())
    num[f"band_{key}_change_max_pct"] = float(resp[b].max())
num["installs_28plus_change_per_month"] = float(lost28)
num["installs_below28_change_per_month"] = float(below28)
num["share_28plus_feb_mar_pct"] = float((base["28-50"] + base["50+"]) / base["all"] * 100)
num["share_28plus_may_aug_pct"] = float((post["28-50"] + post["50+"]) / post["all"] * 100)
num["installs_all_feb_mar"] = float(base["all"])
num["installs_all_may_aug"] = float(post["all"])
for b, s in rep.items():
    num[f"total_support_change_{s}kWh_pct"] = float((stc_after(s) / stc_before(s) - 1) * 100)

# ---- B. How narrow must the spread of lifetimes be before timing matters? ---------------------------
w = d.MWh_national.values / 1000                    # GWh in each of the 15 monthly cohorts
tot = w.sum()
t0 = 2025.5 + np.arange(15) / 12 + 1 / 24           # cohort mid-month, decimal years
tl = 2025.5 + np.arange(54) / 12 + 1 / 24           # 54 even cohorts, July 2025 to December 2029
pre = d.loc["2025-12":"2026-04"]
bm_lo, bm_hi = d.avg_size_kWh.loc["2026-05":"2026-09"].agg(["min", "max"])
bm = (bm_lo + bm_hi) / 2                            # midpoint of the benchmark range used in step 4
extra_m = (pre.avg_size_kWh.values - bm) * pre.n.values / 1e6        # GWh a month, December to April
w_ne = w.copy()
w_ne[5:10] -= extra_m                               # December 2025 is cohort 5


def cv(k):
    # coefficient of variation of a Weibull lifetime with shape k
    return (gamma(1 + 2 / k) / gamma(1 + 1 / k) ** 2 - 1) ** 0.5


rows = []
for k in [2, 3, 4, 6, 8, 12, 20, 50, 200]:
    r = dict(shape=k, cv=round(cv(k), 2))
    for L in (10, 12, 15):
        _, A = prof(t0, w, L, k)
        _, U = prof(t0, np.full(15, tot / 15), L, k)
        _, S = prof(tl, np.full(54, tot / 54), L, k)
        _, N = prof(t0, w_ne, L, k)
        r[f"predeadline_{L}"] = round((A.max() / U.max() - 1) * 100, 1)
        r[f"spread29_{L}"] = round((S.max() / A.max() - 1) * 100, 1)
        r[f"noextra_{L}"] = round((N.max() / A.max() - 1) * 100, 1)
    r["sd_years_at_L12"] = round(cv(k) * 12, 1)
    rows.append(r)
sens = pd.DataFrame(rows)
sens.to_csv(RESULTS / "lifetime_spread_sensitivity.csv", index=False)
print(f"\nbenchmark midpoint {bm:.2f} kWh; extra capacity {extra_m.sum():.3f} GWh; total {tot:.3f} GWh")
print("Change in the largest annual retirement volume (%), by Weibull shape and mean life")
print(sens.to_string(index=False))
for k in (3, 6, 12, 20, 200):
    s = sens[sens["shape"] == k].iloc[0]
    for L in (10, 12, 15):
        num[f"predeadline_k{k}_L{L}_pct"] = float(s[f"predeadline_{L}"])
        num[f"spread29_k{k}_L{L}_pct"] = float(s[f"spread29_{L}"])
        num[f"noextra_k{k}_L{L}_pct"] = float(s[f"noextra_{L}"])
num["extra_capacity_midpoint_GWh"] = float(extra_m.sum())
save_numbers("13", num)
