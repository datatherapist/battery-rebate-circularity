"""Step 6. Compare every number quoted in the manuscript with what the scripts reproduce.
  Input : results/numbers_*.json (written by steps 1-4)
  Output: results/paper_numbers_check.csv ; prints MISMATCH for any number that differs
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import json

import pandas as pd

from common import RESULTS

N = {}
for f in sorted(RESULTS.glob("numbers_*.json")):
    N.update(json.loads(f.read_text()))

rows = []


def chk(where, statement, value, shown, decimals):
    # `shown` is the number as printed in the manuscript; it matches when the reproduced value rounds to it
    ok = abs(value - shown) <= 0.5 * 10 ** (-decimals) + 1e-9
    rows.append(dict(where=where, statement=statement, manuscript=shown, reproduced=round(value, decimals + 2), match="yes" if ok else "MISMATCH"))


# Methods: data
chk("Methods, Data", "program total (GWh)", N["total_MWh"] / 1000, 15.3, 1)
chk("Methods, Data", "implied installations Jan-Sep 2026", N["installs_implied_jan_sep_2026"], 339320, 0)
chk("Methods, Data", "WA postcode total (MWh)", N["postcode_total_MWh"], 1424, 0)
chk("Methods, Data", "WA state series to end of September (MWh)", N["state_series_sep_2026_MWh"], 1323, 0)
chk("Methods, Data", "WA postcodes", N["n_postcodes"], 310, 0)
# Results: rebate rules
chk("Results, rules", "support change, first band (%)", -N["marginal_support_change_band1_pct"], 19, 0)
chk("Results, rules", "support change, second band (%)", -N["marginal_support_change_band2_pct"], 51, 0)
chk("Results, rules", "support change, third band (%)", -N["marginal_support_change_band3_pct"], 88, 0)
chk("Results, rules", "10 kWh battery loses (% of certificates)", -N["cert_change_10kWh_pct"], 19, 0)
chk("Results, rules", "40 kWh battery loses (% of certificates)", -N["cert_change_40kWh_pct"], 51, 0)
# Results: size
chk("Results, size", "size trend (kWh per month)", N["size_trend_per_month"], 2.0, 1)
chk("Results, size", "average size April 2026 (kWh)", N["size_apr_kWh"], 36.8, 1)
chk("Results, size", "average size May 2026 (kWh)", N["size_may_kWh"], 21.9, 1)
chk("Results, size", "size step against trend (kWh)", N["size_step"], -15.7, 1)
chk("Results, size", "size step, lower limit", N["size_step_lo"], -17.4, 1)
chk("Results, size", "size step, upper limit", N["size_step_hi"], -14.0, 1)
chk("Results, size", "share above 28 kWh, April (%)", N["over28_apr_pct"], 74.6, 1)
chk("Results, size", "share above 28 kWh, May (%)", N["over28_may_pct"], 19.9, 1)
chk("Results, size", "share above 28 kWh, step (pp)", N["over28_step"], -57.9, 1)
chk("Results, size", "share above 28 kWh, step lower limit", N["over28_step_lo"], -63.5, 1)
chk("Results, size", "share above 28 kWh, step upper limit", N["over28_step_hi"], -52.4, 1)
chk("Results, size", "size step range when months left out, least negative", N["size_step_sens_max"], -14.3, 1)
chk("Results, size", "size step range when months left out, most negative", N["size_step_sens_min"], -15.9, 1)
chk("Methods, size", "Durbin-Watson, lowest", N["dw_min"], 1.60, 2)
chk("Methods, size", "Durbin-Watson, highest", N["dw_max"], 1.88, 2)
# Results: January comparison
chk("Results, January", "installations December to January (%)", N["installs_change_dec_jan_pct"], -37, 0)
chk("Results, January", "average size December (kWh)", N["size_dec"], 30.4, 1)
chk("Results, January", "average size January (kWh)", N["size_jan"], 29.3, 1)
chk("Results, January", "January step (kWh)", N["jan_step"], -3.4, 1)
chk("Results, January", "January step, lower limit", N["jan_lo"], -4.4, 1)
chk("Results, January", "January step, upper limit", N["jan_hi"], -2.4, 1)
chk("Results, January", "May step with both dates (kWh)", N["may_step_two"], -16.4, 1)
chk("Results, January", "May step, lower limit", N["may_lo_two"], -17.5, 1)
chk("Results, January", "May step, upper limit", N["may_hi_two"], -15.2, 1)
chk("Results, January", "proportional effect of May's base-rate cut (kWh)", N["proportional_may_effect_kWh"], 6.6, 1)
chk("Methods, size", "Durbin-Watson, two-step model", N["dw_two_step"], 2.43, 2)
# Results: capacity
chk("Results, capacity", "April capacity (GWh)", N["capacity_apr_GWh"], 3.21, 2)
chk("Results, capacity", "May capacity (GWh)", N["capacity_may_GWh"], 0.52, 2)
chk("Results, capacity", "capacity fall April to May (%)", -N["capacity_change_pct"], 84, 0)
chk("Results, capacity", "installation fall April to May (%)", -N["installs_change_apr_may_pct"], 73, 0)
chk("Results, capacity", "average size fall April to May (%)", -N["size_change_apr_may_pct"], 40, 0)
chk("Results, capacity", "share of the fall explained by size (%)", N["size_share_of_log_fall_pct"], 28, 0)
chk("Results, capacity", "calmer periods: size fall (%)", -N["calm_size_change_pct"], 16, 0)
chk("Results, capacity", "calmer periods: installation fall (%)", -N["calm_installs_change_pct"], 23, 0)
chk("Limitations", "retrofit share April (%)", N["retrofit_apr_pct"], 54.7, 1)
chk("Limitations", "retrofit share May (%)", N["retrofit_may_pct"], 43.2, 1)
# Results: extra capacity, Table 1
chk("Results, extra capacity", "extra capacity (GWh)", N["extra_capacity_gwh_med"], 2.4, 1)
chk("Results, extra capacity", "extra capacity, lower", N["extra_capacity_gwh_lo"], 1.9, 1)
chk("Results, extra capacity", "extra capacity, upper", N["extra_capacity_gwh_hi"], 2.9, 1)
chk("Results, extra capacity", "share of December-April capacity (%)", N["extra_share_of_dec_apr_med"], 28, 0)
chk("Results, extra capacity", "share of program to date (%)", N["extra_share_of_total_med"], 16, 0)
chk("Table 1", "extra carbon (Mt CO2e)", N["extra_mtco2e_med"], 0.15, 2)
chk("Table 1", "extra carbon, lower", N["extra_mtco2e_lo"], 0.11, 2)
chk("Table 1", "extra carbon, upper", N["extra_mtco2e_hi"], 0.19, 2)
chk("Table 1", "extra mass (kt)", N["extra_kt_med"], 29, 0)
chk("Table 1", "extra mass, lower", N["extra_kt_lo"], 22, 0)
chk("Table 1", "extra mass, upper", N["extra_kt_hi"], 38, 0)
chk("Table 1", "fleet carbon (Mt CO2e)", N["fleet_mtco2e_med"], 0.95, 2)
chk("Table 1", "fleet carbon, lower", N["fleet_mtco2e_lo"], 0.82, 2)
chk("Table 1", "fleet carbon, upper", N["fleet_mtco2e_hi"], 1.10, 2)
chk("Table 1", "fleet mass (kt)", N["fleet_kt_med"], 190, 0)
chk("Table 1", "fleet mass, lower", N["fleet_kt_lo"], 168, 0)
chk("Table 1", "fleet mass, upper", N["fleet_kt_hi"], 211, 0)
chk("Table 1", "peak annual waste (kt)", N["peak_kt_yr_med"], 23, 0)
chk("Table 1", "peak annual waste, lower", N["peak_kt_yr_lo"], 15, 0)
chk("Table 1", "peak annual waste, upper", N["peak_kt_yr_hi"], 35, 0)
chk("Table 1", "peak year", N["peak_year_med"], 2038, 0)
chk("Table 1", "peak year, lower", N["peak_year_lo"], 2036, 0)
chk("Table 1", "peak year, upper", N["peak_year_hi"], 2041, 0)
# Results: timing
chk("Results, timing", "rush changes the peak by (%)", N["rush_vs_even_15mo_peak_med"], 0.2, 1)
chk("Results, timing", "rush, lower", N["rush_vs_even_15mo_peak_lo"], 0.1, 1)
chk("Results, timing", "rush, upper", N["rush_vs_even_15mo_peak_hi"], 0.5, 1)
chk("Results, timing", "spreading to 2029 lowers the peak by (%)", -N["spread_to_2029_peak_change_med"], 7, 0)
chk("Results, timing", "spreading, smaller fall (%)", -N["spread_to_2029_peak_change_hi"], 3, 0)
chk("Results, timing", "spreading, larger fall (%)", -N["spread_to_2029_peak_change_lo"], 15, 0)
chk("Results, timing", "spreading delays the peak (years)", N["spread_peak_delay_yr_med"], 2, 0)
chk("Results, timing", "removing the extra capacity lowers the peak by (%)", (1 - N["peak_kt_if_extra_removed_med"] / N["peak_kt_yr_med"]) * 100, 16, 0)
# Results: Western Australia
chk("Results, Western Australia", "postcodes holding 45% of capacity (top 20)", N["top20_share_pct"], 45, 0)
chk("Results, Western Australia", "share in postcodes 6000-6199 (%)", N["share_6000_6199_pct"], 86, 0)
chk("Results, Western Australia", "share outside 6000-6199 (%)", N["share_outside_6000_6199_pct"], 14, 0)
chk("Results, Western Australia", "postcodes outside 6000-6199", N["n_postcodes_outside_6000_6199"], 188, 0)

T = pd.DataFrame(rows)
T.to_csv(RESULTS / "paper_numbers_check.csv", index=False)
bad = T[T.match != "yes"]
print(T.to_string(index=False))
print(f"\n{len(T)} numbers checked, {len(bad)} mismatches")
if len(bad):
    print(bad.to_string(index=False))
    sys.exit(1)   # non-zero exit so run_all.py and the tests stop on any mismatch
