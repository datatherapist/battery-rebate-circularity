"""Step 21. Anchors from field and register evidence: retirement timing, German battery sizes and a second source for the size fall.
  Input : results/australia_home_batteries_monthly.csv (step 1), data/raw/field_anchors_published.csv (typed from the sources named there)
  Output: results/lifetime_field_anchor_scenarios.csv, results/lifetime_field_anchor_mc.csv, results/size_context.csv, numbers_21.json

No retirement data exist yet for batteries installed under this program, and the German register's decommissioning records could not be
reached from this machine. The nearest observed evidence is field ageing: Figgener et al. (2024) measured 21 home storage systems in
German households for up to eight years and report that systems lose about two to three percentage points of usable capacity a year,
with single systems reaching 80% of nominal capacity after five to seven years. Time to 80% is not time to retirement, and these were
first-generation products, so this step treats it as an early-retirement scenario beside the main range of 10 to 15 years:
  (A) mean life 7, 8 and 9 years with Weibull shapes 4 and 6 (fixed scenarios), and a Monte Carlo with mean life uniform 6.7 to 10 years
      (20 points of capacity divided by 3 and by 2 points a year) and shape uniform 3 to 6, the same draws count as step 4;
  (B) the average size of newly installed home batteries in Germany, 8.8 kWh in 2022 and about 8.3 kWh in 2025, beside Australia's;
  (C) the regulator's monthly sizes against the industry analyst SunWiz's monthly sizes as reported in the press.
Exploratory: added after the main results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import M_DRAWS, RAW, RESULTS, SEED, load_monthly, prof, save_numbers

d = load_monthly()
w = d.MWh_national.values / 1000
t0 = 2025.5 + np.arange(15) / 12 + 1 / 24
anch = pd.read_csv(RAW / "field_anchors_published.csv", dtype={"period": str})
num = {}

# ---- (A) retirement timing if lifetimes follow the field-ageing anchor ---------------------------------------
rows = []
for L in (7, 8, 9, 10, 12, 15):
    for k in (4, 6):
        y, A = prof(t0, w, L, k)
        rows.append(dict(mean_life_years=L, weibull_shape=k, peak_actual_GWh=float(A.max()), peak_year_actual=float(y[A.argmax()])))
S = pd.DataFrame(rows)
S.to_csv(RESULTS / "lifetime_field_anchor_scenarios.csv", index=False)
print(S.round(3).to_string(index=False))
for L in (7, 8, 9):
    q = S[(S.mean_life_years == L) & (S.weibull_shape == 4)].iloc[0]
    num[f"peak_year_L{L}_k4"] = float(q.peak_year_actual)
    num[f"peak_GWh_L{L}_k4"] = float(q.peak_actual_GWh)

lo, hi = 20 / 3.0, 20 / 2.0                       # years to lose 20 points of capacity at 3 and at 2 points a year
rng = np.random.default_rng(SEED + 21)
M = M_DRAWS
L = rng.uniform(lo, hi, M)
k = rng.uniform(3, 6, M)
pk = np.empty(M); py = np.empty(M)
for i in range(M):
    y, A = prof(t0, w, L[i], k[i]); pk[i] = A.max(); py[i] = y[A.argmax()]
q = lambda x: (float(np.median(x)), float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)))
MC = pd.DataFrame([dict(quantity="peak annual retirements, GWh", median=q(pk)[0], low_2_5=q(pk)[1], high_97_5=q(pk)[2]),
                   dict(quantity="peak year", median=q(py)[0], low_2_5=q(py)[1], high_97_5=q(py)[2])])
MC.to_csv(RESULTS / "lifetime_field_anchor_mc.csv", index=False)
print(MC.round(2).to_string(index=False))
num.update(life_lo_years=lo, life_hi_years=hi, mc_peak_GWh_median=q(pk)[0], mc_peak_GWh_lo=q(pk)[1], mc_peak_GWh_hi=q(pk)[2],
           mc_peak_year_median=q(py)[0], mc_peak_year_lo=q(py)[1], mc_peak_year_hi=q(py)[2])
main = pd.read_csv(RESULTS / "paper_monte_carlo_results.csv")
print(main.to_string(index=False)[:900])

# ---- (B) German average size against Australian ---------------------------------------------------------------
g = anch[anch.series == "germany_average_new_home_battery_kWh"].set_index("period")["value"]
au = d.avg_size_kWh
ctx = pd.DataFrame([
    dict(item="Germany 2022 (average new home system)", kWh=float(g["2022"])),
    dict(item="Germany 2025 (average new home system, derived)", kWh=float(g["2025"])),
    dict(item="Australia July 2025", kWh=float(au.loc["2025-07"])),
    dict(item="Australia April 2026", kWh=float(au.loc["2026-04"])),
    dict(item="Australia May 2026", kWh=float(au.loc["2026-05"])),
    dict(item="Australia September 2026", kWh=float(au.loc["2026-09"])),
])
ctx["multiple_of_germany_2025"] = ctx.kWh / float(g["2025"])
ctx.to_csv(RESULTS / "size_context.csv", index=False)
print(ctx.round(2).to_string(index=False))
num.update(de_2022=float(g["2022"]), de_2025=float(g["2025"]), au_may_over_de=float(au.loc["2026-05"]) / float(g["2025"]),
           au_apr_over_de=float(au.loc["2026-04"]) / float(g["2025"]), au_jul25_over_de=float(au.loc["2025-07"]) / float(g["2025"]))

# ---- (C) second source for the size fall ------------------------------------------------------------------------
sw = anch[anch.series == "sunwiz_average_size_kWh"].set_index("period")["value"].astype(float)
cmp_ = pd.DataFrame({"sunwiz_reported_month": sw})
cmp_["cer_installation_month"] = [float(au.loc[p]) if p in au.index else np.nan for p in cmp_.index]
cmp_["difference"] = cmp_.sunwiz_reported_month - cmp_.cer_installation_month
cmp_.to_csv(RESULTS / "sunwiz_vs_cer_size.csv")
print(cmp_.round(2).to_string())
num["sunwiz_apr_to_jun"] = float(sw["2026-06"] - sw["2026-04"])
num["cer_apr_to_may"] = float(au.loc["2026-05"] - au.loc["2026-04"])
num["sunwiz_apr"] = float(sw["2026-04"]); num["sunwiz_may"] = float(sw["2026-05"]); num["sunwiz_jun"] = float(sw["2026-06"])
save_numbers("21", num)
