# Step 3. How did battery size respond to the rebate change?
#   Input : results/australia_home_batteries_monthly.csv (step 1)
#           data/raw/qcmr-q3-2026-figure-3-6.csv         (retrofit shares)
#   Output: results/rebate_certificates.csv, its_size_step.csv, its_two_step.csv,
#           state_ratios.csv, paper_monthly_data.csv, numbers_03.json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd
from scipy import stats

from common import RAW, RESULTS, load_monthly, month_label, ols, save_numbers

d = load_monthly()
state_cols = [c for c in d if c.startswith("MWh_") and c != "MWh_national"]
num = {}

# ---- 1. Rebate rules: certificates per battery ---------------------------------
# Certificate factor per usable kWh: 9.3 (2025), 8.4 (Jan-Apr 2026), 6.8 from 1 May 2026.
# From 1 May 2026: 100% of the factor up to 14 kWh, 60% from 14 to 28 kWh, 15% from 28 to 50 kWh.
RATE_2025, RATE_EARLY_2026, RATE_MAY_2026 = 9.3, 8.4, 6.8


def certs_early_2026(k):
    return RATE_EARLY_2026 * min(k, 50)


def certs_from_may(k):
    return RATE_MAY_2026 * (min(k, 14) + .6 * max(min(k, 28) - 14, 0) + .15 * max(min(k, 50) - 28, 0))


rows = []
for k in (10, 14, 20, 28, 40, 50):
    rows.append(dict(usable_kWh=k, certs_jan_apr_2026=round(certs_early_2026(k), 1),
                     certs_from_may_2026=round(certs_from_may(k), 1),
                     change_pct=round((certs_from_may(k) / certs_early_2026(k) - 1) * 100, 1)))
pd.DataFrame(rows).to_csv(RESULTS / "rebate_certificates.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
marg = [RATE_MAY_2026, RATE_MAY_2026 * .6, RATE_MAY_2026 * .15]
for i, x in enumerate(marg, 1):
    num[f"marginal_support_change_band{i}_pct"] = (x / RATE_EARLY_2026 - 1) * 100
num["cert_change_10kWh_pct"] = (certs_from_may(10) / certs_early_2026(10) - 1) * 100
num["cert_change_40kWh_pct"] = (certs_from_may(40) / certs_early_2026(40) - 1) * 100
jan_cut_pct = (RATE_EARLY_2026 / RATE_2025 - 1) * 100       # flat cut, January 2026
may_cut_pct = (RATE_MAY_2026 / RATE_EARLY_2026 - 1) * 100   # cut to the base rate, May 2026
num["flat_cut_jan_pct"] = jan_cut_pct
num["base_rate_cut_may_pct"] = may_cut_pct
print("marginal support change by band (%):", [round(num[f'marginal_support_change_band{i}_pct'], 1) for i in (1, 2, 3)])

# ---- 2. Segmented regression (interrupted time series), Newey-West errors -------
# Y_t = b0 + b1*T + b2*X + b3*(T-T0)*X ; T = months from July 2025, X = 1 from May 2026 (T0 = 10)
T = np.arange(15.)


def its(y, keep, outcome, spec):
    X1 = (T >= 10).astype(float)
    X = np.c_[np.ones(15), T, X1, (T - 10) * X1]
    b, se, e, df = ols(X[keep], y[keep])
    t = stats.t.ppf(.975, df)
    dw = (np.diff(e) ** 2).sum() / (e ** 2).sum()
    return dict(outcome=outcome, specification=spec, months=int(keep.sum()),
                trend_per_month=b[1], trend_lo=b[1] - t * se[1], trend_hi=b[1] + t * se[1],
                step_may=b[2], step_lo=b[2] - t * se[2], step_hi=b[2] + t * se[2],
                slope_change=b[3], durbin_watson=dw)


allm = np.ones(15, bool)
noApr = allm.copy(); noApr[9] = False
noSep = allm.copy(); noSep[14] = False
noAprMay = allm.copy(); noAprMay[[9, 10]] = False
res = []
for col, name in (("avg_size_kWh", "average size (kWh)"), ("over28", "share above 28 kWh (pp)")):
    for spec, keep in (("all months", allm), ("without April", noApr),
                       ("without September", noSep), ("without April and May", noAprMay)):
        res.append(its(d[col].values, keep, name, spec))
R = pd.DataFrame(res)
R.round(3).to_csv(RESULTS / "its_size_step.csv", index=False)
print(R.round(2).to_string(index=False))
s = R[R.outcome == "average size (kWh)"].set_index("specification")
o = R[R.outcome == "share above 28 kWh (pp)"].set_index("specification")
num.update(size_trend_per_month=s.loc["all months", "trend_per_month"],
           size_step=s.loc["all months", "step_may"], size_step_lo=s.loc["all months", "step_lo"],
           size_step_hi=s.loc["all months", "step_hi"],
           size_step_sens_min=s.drop("all months").step_may.min(), size_step_sens_max=s.drop("all months").step_may.max(),
           over28_step=o.loc["all months", "step_may"], over28_step_lo=o.loc["all months", "step_lo"],
           over28_step_hi=o.loc["all months", "step_hi"],
           dw_min=R.durbin_watson.min(), dw_max=R.durbin_watson.max())
num["size_apr_kWh"] = d.avg_size_kWh["2026-04"]; num["size_may_kWh"] = d.avg_size_kWh["2026-05"]
num["over28_apr_pct"] = d.over28["2026-04"]; num["over28_may_pct"] = d.over28["2026-05"]

# ---- 3. Two steps: flat cut in January 2026 and tiers in May 2026 ---------------
rows2 = []
for col, name in (("avg_size_kWh", "average size (kWh)"), ("over28", "share above 28 kWh (pp)")):
    y = d[col].values
    J = (T >= 6) * 1.; X1 = (T >= 10) * 1.
    X = np.c_[np.ones(15), T, J, X1, (T - 10) * X1]
    b, se, e, df = ols(X, y)
    t = stats.t.ppf(.975, df)
    rows2.append(dict(outcome=name, trend_per_month=b[1], step_jan=b[2], jan_lo=b[2] - t * se[2], jan_hi=b[2] + t * se[2],
                      step_may=b[3], may_lo=b[3] - t * se[3], may_hi=b[3] + t * se[3],
                      durbin_watson=(np.diff(e) ** 2).sum() / (e ** 2).sum()))
R2 = pd.DataFrame(rows2)
R2.round(3).to_csv(RESULTS / "its_two_step.csv", index=False)
print(R2.round(2).to_string(index=False))
r2 = R2.iloc[0]
num.update(jan_step=r2.step_jan, jan_lo=r2.jan_lo, jan_hi=r2.jan_hi, may_step_two=r2.step_may,
           may_lo_two=r2.may_lo, may_hi_two=r2.may_hi, dw_two_step=r2.durbin_watson,
           proportional_may_effect_kWh=-(r2.step_jan * may_cut_pct / jan_cut_pct))
dec, jan = d.loc["2025-12"], d.loc["2026-01"]
num.update(installs_change_dec_jan_pct=(jan.n / dec.n - 1) * 100, size_dec=dec.avg_size_kWh, size_jan=jan.avg_size_kWh)

# ---- 4. April to May: how much of the fall in capacity is smaller batteries? ----
a, b = d.loc["2026-04"], d.loc["2026-05"]
tot_log = np.log(b.MWh_national / a.MWh_national)
size_log = np.log(b.avg_size_kWh / a.avg_size_kWh)
num.update(capacity_apr_GWh=a.MWh_national / 1000, capacity_may_GWh=b.MWh_national / 1000,
           capacity_change_pct=(b.MWh_national / a.MWh_national - 1) * 100,
           installs_change_apr_may_pct=(b.n / a.n - 1) * 100,
           size_change_apr_may_pct=(b.avg_size_kWh / a.avg_size_kWh - 1) * 100,
           size_share_of_log_fall_pct=size_log / tot_log * 100)

# ---- 5. Calmer periods: November-February against June-August -------------------
p, q = d.loc["2025-11":"2026-02"], d.loc["2026-06":"2026-08"]
size_p = p.MWh_national.sum() * 1e3 / p.n.sum()
size_q = q.MWh_national.sum() * 1e3 / q.n.sum()
num.update(calm_size_change_pct=(size_q / size_p - 1) * 100, calm_installs_change_pct=(q.n.mean() / p.n.mean() - 1) * 100)
pd.DataFrame({"june_aug_over_nov_feb": (q[state_cols].mean() / p[state_cols].mean()).values,
              "may_over_apr": (b[state_cols] / a[state_cols]).astype(float).values},
             index=[c.replace("MWh_", "") for c in state_cols]).round(3).to_csv(RESULTS / "state_ratios.csv")

# ---- 6. Who was buying? Retrofit share of installations -------------------------
rt = pd.read_csv(RAW / "qcmr-q3-2026-figure-3-6.csv")
rt.index = month_label(rt.pop("Year - Month"))
num["retrofit_apr_pct"] = rt.loc["2026-04", "Retrofit installations"]
num["retrofit_may_pct"] = rt.loc["2026-05", "Retrofit installations"]

d.round(2).to_csv(RESULTS / "paper_monthly_data.csv")
for k, v in num.items():
    print(f"{k:34s} {v:10.3f}")
save_numbers("03", num)
