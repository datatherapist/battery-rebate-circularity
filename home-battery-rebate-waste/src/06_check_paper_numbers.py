"""Step 6. Compare every number quoted in the manuscript with what the scripts reproduce.
  Input : results/numbers_*.json and the results tables written by steps 1-4, 12 and 13, data/raw/ for the grid factors
  Output: results/paper_numbers_check.csv ; prints MISMATCH for any number that differs

A number matches when the reproduced value, rounded to the decimals the manuscript prints, equals the printed value.
The decimals follow the manuscript's rounding convention (Data and methods): energy, carbon and mass to two decimals,
percentages and battery sizes to one decimal, counts to whole numbers; rule-based percentages whole; operational-carbon
results to two significant figures. Run steps 1-4, 12 and 13 first (run_all.py does).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import json

import numpy as np
import pandas as pd

from common import M_DRAWS, N_DRAWS, RAW, RESULTS, SEED, load_monthly

N = {}
for f in sorted(RESULTS.glob("numbers_*.json")):
    N.update(json.loads(f.read_text()))

rows = []


def chk(where, statement, value, shown, decimals):
    # `shown` is the number as printed in the manuscript; it matches when the reproduced value rounds to it
    ok = abs(value - shown) <= 0.5 * 10 ** (-decimals) + 1e-9
    rows.append(dict(where=where, statement=statement, manuscript=shown, reproduced=round(value, max(decimals, 0) + 2), match="yes" if ok else "MISMATCH"))


d = load_monthly()
bands_tab = pd.read_csv(RESULTS / "size_band_support_vs_installs.csv").set_index("band")
mon = pd.read_csv(RESULTS / "size_band_installs_monthly.csv").set_index("month")
spread = pd.read_csv(RESULTS / "lifetime_spread_sensitivity.csv").set_index("shape")
head = pd.read_csv(RESULTS / "net_carbon_headline.csv").set_index("quantity")
state = pd.read_csv(RESULTS / "net_carbon_by_state.csv").set_index("state")
sens = pd.read_csv(RESULTS / "net_carbon_sensitivity.csv").set_index("scenario")
cyc = pd.read_csv(RESULTS / "net_carbon_breakeven_cycles.csv")
grid = pd.read_csv(RAW / "grid_emission_factors_nga.csv").set_index("state")
waste = pd.read_csv(RESULTS / "waste_kt_by_year.csv")
FLEET = "Fleet (all batteries installed July 2025 to September 2026): "
EXTRA = "Extra capacity (bought above the new benchmark size): "


def H(q, col="median"):
    return float(head.loc[q, col])


# ---- Data and methods ------------------------------------------------------------------------------
chk("Methods, Data", "program total (GWh)", N["total_MWh"] / 1000, 15.29, 2)
chk("Methods, Data", "program total, as published (GWh)", N["total_MWh"] / 1000, 15.3, 1)
chk("Methods, Data", "state capacities sum to (MWh)", N["total_MWh"], 15288, 0)
chk("Methods, Data", "implied installations Jan-Sep 2026", N["installs_implied_jan_sep_2026"], 339320, 0)
chk("Methods, Data", "WA postcode total (MWh)", N["postcode_total_MWh"], 1424, 0)
chk("Methods, Data", "WA state series to end of September (MWh)", N["state_series_sep_2026_MWh"], 1323, 0)
chk("Methods, Data", "WA postcodes", N["n_postcodes"], 310, 0)
shares = d[["pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh"]].sum(axis=1)
chk("Methods, Data", "size-band shares sum, lowest month (%)", shares.min(), 99.9, 1)
chk("Methods, Data", "size-band shares sum, highest month (%)", shares.max(), 100.1, 1)
chk("Methods, Monte Carlo", "draws for capacity, carbon and weight", N_DRAWS, 50000, 0)
chk("Methods, Monte Carlo", "draws for retirement", M_DRAWS, 10000, 0)
chk("Methods, Monte Carlo", "random seed", SEED, 20261217, 0)
bm = d.avg_size_kWh.loc["2026-05":"2026-09"].agg(["min", "max"]).mean()
chk("Methods, retirement", "midpoint of the benchmark range (kWh)", bm, 23.95, 2)
chk("Methods, retirement", "extra capacity at that midpoint (GWh)", N["extra_capacity_midpoint_GWh"], 2.38, 2)
for st, shown in (("NSW", 0.60), ("ACT", 0.60), ("VIC", 0.74), ("QLD", 0.65), ("SA", 0.21), ("WA", 0.45), ("TAS", 0.21), ("NT", 0.55)):
    chk("Methods, grid factors", f"Scope 2 factor {st} (kg CO2e per kWh)", grid.loc[st, "scope2_2026_kgCO2e_per_kWh"], shown, 2)
nat25, nat26 = grid.loc["National", "scope2_2025_kgCO2e_per_kWh"], grid.loc["National", "scope2_2026_kgCO2e_per_kWh"]
chk("Methods, grid factors", "national factor fell between editions (%)", (1 - nat26 / nat25) * 100, 5, 0)

# ---- Results: rebate rules (rule-based percentages are whole) ------------------------------------------
chk("Results, rules", "support change, first band (%)", -N["marginal_support_change_band1_pct"], 19, 0)
chk("Results, rules", "support change, second band (%)", -N["marginal_support_change_band2_pct"], 51, 0)
chk("Results, rules", "support change, third band (%)", -N["marginal_support_change_band3_pct"], 88, 0)
chk("Results, rules", "10 kWh battery loses (% of certificates)", -N["cert_change_10kWh_pct"], 19, 0)
chk("Results, rules", "40 kWh battery loses (% of certificates)", -N["cert_change_40kWh_pct"], 51, 0)
for kwh, shown in ((7, 19), (21, 30), (39, 50), (60, 58)):
    chk("Results, rules", f"total support change, {kwh} kWh battery (%)", -N[f"total_support_change_{kwh}kWh_pct"], shown, 0)
chk("Results, rules", "May cut in the base rate (%)", -N["base_rate_cut_may_pct"], 19, 0)
chk("Results, rules", "January flat cut (%)", -N["flat_cut_jan_pct"], 9.7, 1)

# ---- Results: size -------------------------------------------------------------------------------------
chk("Results, size", "average size July 2025 (kWh)", d.avg_size_kWh.iloc[0], 17.5, 1)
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
chk("Methods, size", "Durbin-Watson, two-step model", N["dw_two_step"], 2.43, 2)

# ---- Results: January comparison -----------------------------------------------------------------------
chk("Results, January", "installations December to January (%)", N["installs_change_dec_jan_pct"], -36.9, 1)
chk("Results, January", "average size December (kWh)", N["size_dec"], 30.4, 1)
chk("Results, January", "average size January (kWh)", N["size_jan"], 29.3, 1)
chk("Results, January", "average size fell by (kWh)", N["size_dec"] - N["size_jan"], 1.1, 1)
chk("Results, January", "January step (kWh)", N["jan_step"], -3.4, 1)
chk("Results, January", "January step, lower limit", N["jan_lo"], -4.4, 1)
chk("Results, January", "January step, upper limit", N["jan_hi"], -2.4, 1)
chk("Results, January", "May step with both dates (kWh)", N["may_step_two"], -16.4, 1)
chk("Results, January", "May step, lower limit", N["may_lo_two"], -17.5, 1)
chk("Results, January", "May step, upper limit", N["may_hi_two"], -15.2, 1)
chk("Results, January", "proportional effect of May's base-rate cut (kWh)", N["proportional_may_effect_kWh"], 6.6, 1)

# ---- Results: installations by size band (Table 3, Figures 4 and 5) -----------------------------------
for b, nm in (("0-14", "0-14"), ("14-28", "14-28"), ("28-50", "28-50"), ("50+", "50 or more")):
    k = b.replace("-", "_").replace("+", "plus")
    chk("Table 3", f"installations a month Feb-Mar, {nm} kWh", bands_tab.loc[b, "installs_per_month_Feb_Mar"], {"0-14": 4555, "14-28": 14651, "28-50": 26872, "50+": 1955}[b], 0)
    chk("Table 3", f"installations a month May-Aug, {nm} kWh", bands_tab.loc[b, "installs_per_month_May_Aug"], {"0-14": 4430, "14-28": 16028, "28-50": 7531, "50+": 187}[b], 0)
    chk("Table 3", f"change, {nm} kWh (%)", N[f"band_{k}_change_pct"], {"0-14": -2.7, "14-28": 9.4, "28-50": -72.0, "50+": -90.4}[b], 1)
    chk("Table 3", f"change across baselines, {nm} kWh, lowest (%)", N[f"band_{k}_change_min_pct"], {"0-14": -2.7, "14-28": 8.0, "28-50": -74.7, "50+": -92.4}[b], 1)
    chk("Table 3", f"change across baselines, {nm} kWh, highest (%)", N[f"band_{k}_change_max_pct"], {"0-14": 3.1, "14-28": 20.3, "28-50": -63.9, "50+": -88.2}[b], 1)
chk("Table 3", "installations a month Feb-Mar, all", N["installs_all_feb_mar"], 48005, 0)
chk("Table 3", "installations a month May-Aug, all", N["installs_all_may_aug"], 28172, 0)
chk("Table 3", "change, all (%)", N["band_all_change_pct"], -41.3, 1)
chk("Table 3", "change across baselines, all, lowest (%)", N["band_all_change_min_pct"], -45.2, 1)
chk("Table 3", "change across baselines, all, highest (%)", N["band_all_change_max_pct"], -30.9, 1)
chk("Results, bands", "28 kWh or more bands: installations lost a month", -N["installs_28plus_change_per_month"], 21100, -2)
chk("Results, bands", "bands below 28 kWh: installations gained a month", N["installs_below28_change_per_month"], 1300, -2)
chk("Results, bands", "share of installations 28 kWh or more, Feb-Mar (%)", N["share_28plus_feb_mar_pct"], 60.1, 1)
chk("Results, bands", "share of installations 28 kWh or more, May-Aug (%)", N["share_28plus_may_aug_pct"], 27.4, 1)
chk("Results, bands", "January against December, 0-14 kWh (%)", -N["jan_band_0_14_change_pct"], 26.9, 1)
chk("Results, bands", "January against December, 50 kWh or more (%)", -N["jan_band_50plus_change_pct"], 54.1, 1)
chk("Results, bands", "January against December fell in every band (bands that fell)",
    sum(N[f"jan_band_{k}_change_pct"] < 0 for k in ("0_14", "14_28", "28_50", "50plus")), 4, 0)
chk("Figure 4", "28-50 kWh installations, April", mon.loc["2026-04", "28-50"], 59536, 0)
chk("Figure 4", "28-50 kWh installations, May", mon.loc["2026-05", "28-50"], 4611, 0)

# ---- Results: capacity ---------------------------------------------------------------------------------
chk("Results, capacity", "April capacity (GWh)", N["capacity_apr_GWh"], 3.21, 2)
chk("Results, capacity", "May capacity (GWh)", N["capacity_may_GWh"], 0.52, 2)
chk("Results, capacity", "capacity fall April to May (%)", -N["capacity_change_pct"], 83.9, 1)
chk("Results, capacity", "installation fall April to May (%)", -N["installs_change_apr_may_pct"], 72.9, 1)
chk("Results, capacity", "average size fall April to May (%)", -N["size_change_apr_may_pct"], 40.5, 1)
chk("Results, capacity", "share of the fall explained by size (%)", N["size_share_of_log_fall_pct"], 28.5, 1)
chk("Results, capacity", "calmer periods: size fall (%)", -N["calm_size_change_pct"], 15.6, 1)
chk("Results, capacity", "calmer periods: installation fall (%)", -N["calm_installs_change_pct"], 22.7, 1)
chk("Limitations", "retrofit share April (%)", N["retrofit_apr_pct"], 54.7, 1)
chk("Limitations", "retrofit share May (%)", N["retrofit_may_pct"], 43.2, 1)

# ---- Results: extra capacity, Table 4 ------------------------------------------------------------------
chk("Results, extra capacity", "extra capacity (GWh)", N["extra_capacity_gwh_med"], 2.38, 2)
chk("Results, extra capacity", "extra capacity, lower", N["extra_capacity_gwh_lo"], 1.88, 2)
chk("Results, extra capacity", "extra capacity, upper", N["extra_capacity_gwh_hi"], 2.88, 2)
chk("Results, extra capacity", "share of December-April capacity (%)", N["extra_share_of_dec_apr_med"], 27.9, 1)
chk("Results, extra capacity", "share of program to date (%)", N["extra_share_of_total_med"], 15.6, 1)
chk("Table 4", "extra carbon (Mt CO2e)", N["extra_mtco2e_med"], 0.15, 2)
chk("Table 4", "extra carbon, lower", N["extra_mtco2e_lo"], 0.11, 2)
chk("Table 4", "extra carbon, upper", N["extra_mtco2e_hi"], 0.19, 2)
chk("Table 4", "extra mass (thousand tonnes)", N["extra_kt_med"], 29.41, 2)
chk("Table 4", "extra mass, lower", N["extra_kt_lo"], 22.00, 2)
chk("Table 4", "extra mass, upper", N["extra_kt_hi"], 37.88, 2)
chk("Table 4", "fleet carbon (Mt CO2e)", N["fleet_mtco2e_med"], 0.95, 2)
chk("Table 4", "fleet carbon, lower", N["fleet_mtco2e_lo"], 0.82, 2)
chk("Table 4", "fleet carbon, upper", N["fleet_mtco2e_hi"], 1.10, 2)
chk("Table 4", "fleet mass (thousand tonnes)", N["fleet_kt_med"], 189.64, 2)
chk("Table 4", "fleet mass, lower", N["fleet_kt_lo"], 167.78, 2)
chk("Table 4", "fleet mass, upper", N["fleet_kt_hi"], 211.35, 2)
chk("Table 4", "peak annual waste (thousand tonnes)", N["peak_kt_yr_med"], 23.16, 2)
chk("Table 4", "peak annual waste, lower", N["peak_kt_yr_lo"], 14.59, 2)
chk("Table 4", "peak annual waste, upper", N["peak_kt_yr_hi"], 35.12, 2)
chk("Table 4", "peak year", N["peak_year_med"], 2038, 0)
chk("Table 4", "peak year, lower", N["peak_year_lo"], 2036, 0)
chk("Table 4", "peak year, upper", N["peak_year_hi"], 2041, 0)
top = waste.loc[waste.waste_kt_median.idxmax()]
chk("Figure 7", "highest point of the yearly median (thousand tonnes)", top.waste_kt_median, 20.50, 2)
chk("Figure 7", "year of that highest point", top.year, 2038, 0)

# ---- Results: timing -----------------------------------------------------------------------------------
chk("Results, timing", "pre-deadline purchasing changes the peak by (%)", N["pre_deadline_purchasing_vs_even_15mo_peak_med"], 0.2, 1)
chk("Results, timing", "pre-deadline purchasing, lower", N["pre_deadline_purchasing_vs_even_15mo_peak_lo"], 0.1, 1)
chk("Results, timing", "pre-deadline purchasing, upper", N["pre_deadline_purchasing_vs_even_15mo_peak_hi"], 0.5, 1)
chk("Results, timing", "spreading to 2029 lowers the peak by (%)", -N["spread_to_2029_peak_change_med"], 6.9, 1)
chk("Results, timing", "spreading, smaller fall (%)", -N["spread_to_2029_peak_change_hi"], 2.7, 1)
chk("Results, timing", "spreading, larger fall (%)", -N["spread_to_2029_peak_change_lo"], 14.5, 1)
chk("Results, timing", "spreading delays the peak (years)", N["spread_peak_delay_yr_med"], 2, 0)
chk("Results, timing", "removing the extra capacity lowers the peak by about (%)", (1 - N["peak_kt_if_extra_removed_med"] / N["peak_kt_yr_med"]) * 100, 16, 0)

# ---- Table 5 and the text around it (mean life 12 years unless stated) --------------------------------
t5 = {3: (4.4, 0.1, -3.1, -15.6), 4: (3.4, 0.2, -6.8, -15.6), 6: (2.3, 0.4, -13.8, -15.6), 8: (1.8, 0.7, -22.8, -15.7),
      12: (1.2, 1.7, -37.3, -16.0), 20: (0.7, 5.3, -55.0, -16.9), 200: (0.1, 13.3, -67.3, -20.3)}
for k, (sd, pre, s54, ne) in t5.items():
    chk("Table 5", f"shape {k}: standard deviation of life (years)", spread.loc[k, "sd_years_at_L12"], sd, 1)
    chk("Table 5", f"shape {k}: pre-deadline purchasing (%)", spread.loc[k, "predeadline_12"], pre, 1)
    chk("Table 5", f"shape {k}: same capacity over 54 months (%)", spread.loc[k, "spread29_12"], s54, 1)
    chk("Table 5", f"shape {k}: extra capacity removed (%)", spread.loc[k, "noextra_12"], ne, 1)
s220 = spread.loc[2:20, "noextra_12"]
chk("Results, timing", "extra capacity removed, shapes 2 to 20, smallest fall (%)", -s220.max(), 15.6, 1)
chk("Results, timing", "extra capacity removed, shapes 2 to 20, largest fall (%)", -s220.min(), 16.9, 1)
chk("Results, timing", "pre-deadline purchasing when lives are almost identical (%)", spread.loc[200, "predeadline_12"], 13, 0)
p36 = spread.loc[3:6, ["predeadline_10", "predeadline_15"]].to_numpy()
chk("Results, timing", "mean lives 10 and 15, shapes 3 to 6: smallest change (%)", p36.min(), 0.0, 1)
chk("Results, timing", "mean lives 10 and 15, shapes 3 to 6: largest change (%)", p36.max(), 0.6, 1)

# ---- Results: operational carbon (Table 6), two significant figures ------------------------------------
chk("Table 6", "all batteries avoided, household view (Mt CO2e)", H(FLEET + "avoided, household view"), 8.8, 1)
chk("Table 6", "all batteries avoided, household view, lower", H(FLEET + "avoided, household view", "low_2.5"), 4.8, 1)
chk("Table 6", "all batteries avoided, household view, upper", H(FLEET + "avoided, household view", "high_97.5"), 14.7, 1)
chk("Table 6", "all batteries avoided, system view (Mt CO2e)", H(FLEET + "avoided, system view"), 2.4, 1)
chk("Table 6", "all batteries avoided, system view, lower", H(FLEET + "avoided, system view", "low_2.5"), -0.7, 1)
chk("Table 6", "all batteries avoided, system view, upper", H(FLEET + "avoided, system view", "high_97.5"), 7.4, 1)
chk("Table 6", "all batteries: share of draws above manufacturing carbon, household (%)", H(FLEET + "share of draws with net benefit, household view"), 100, 0)
chk("Table 6", "all batteries: share of draws above manufacturing carbon, system (%)", H(FLEET + "share of draws with net benefit, system view"), 73, 0)
chk("Table 6", "all batteries: typical payback, household (years)", H(FLEET + "payback time, household view"), 1.3, 1)
chk("Table 6", "all batteries: typical payback, system (years)", H(FLEET + "payback time, system view"), 4.2, 1)
chk("Table 6", "extra capacity: return, household view (times)", H(EXTRA + "carbon return, household view"), 3.1, 1)
chk("Table 6", "extra capacity: return, system view (times)", H(EXTRA + "carbon return, system view"), 0.66, 2)
chk("Table 6", "extra capacity: share of draws with a net benefit, household (%)", H(EXTRA + "share of draws with net benefit, household view"), 88, 0)
chk("Table 6", "extra capacity: share of draws with a net benefit, system (%)", H(EXTRA + "share of draws with net benefit, system view"), 37, 0)
chk("Results, carbon", "manufacturing carbon of all batteries (Mt CO2e)", H(FLEET + "manufacturing carbon (cells)"), 0.95, 2)
chk("Results, carbon", "manufacturing carbon of the extra capacity (Mt CO2e)", H(EXTRA + "manufacturing carbon (cells)"), 0.15, 2)
chk("Results, carbon", "extra capacity if cycled like the first 10 kWh, system view (times, about)",
    sens.loc["no saturation: all capacity cycled fully (S* = 1000 kWh)", "extra_return_system"], 5, 0)
chk("Results, carbon", "fleet return in South Australia, system view (times)", state.loc["SA", "return_system"], 0.9, 1)
chk("Results, carbon", "fleet return in Tasmania, system view (times)", state.loc["TAS", "return_system"], 0.9, 1)
chk("Results, carbon", "fleet return in Victoria, system view (times)", state.loc["VIC", "return_system"], 3.2, 1)
cc = cyc[(cyc.embodied_kg_per_kWh == "cells only (62)") & (cyc.view == "household") & (cyc.life_years == 12.5) & (cyc.grid_fall_per_year == 0.05)].set_index("state").cycles_per_year_needed
chk("Results, carbon", "cycles a year to repay cells, Victoria (12.5-year life)", cc["VIC"], 9, 0)
chk("Results, carbon", "cycles a year to repay cells, Western Australia", cc["WA"], 15, 0)
chk("Results, carbon", "cycles a year to repay cells, Queensland", cc["QLD"], 10, 0)
chk("Results, carbon", "cycles a year to repay cells, New South Wales", cc["NSW"], 11, 0)
chk("Results, carbon", "cycles a year to repay cells, Northern Territory", cc["NT"], 12, 0)
chk("Results, carbon", "cycles a year to repay cells, South Australia", cc["SA"], 32, 0)
chk("Results, carbon", "cycles a year to repay cells, Tasmania", cc["TAS"], 32, 0)
peak_q = "Manufacturing carbon retiring in the peak year (circularity link)"
chk("Results, carbon", "manufacturing carbon retiring in the peak year (Mt CO2e)", H(peak_q), 0.12, 2)
chk("Results, carbon", "manufacturing carbon retiring in the peak year, lower", H(peak_q, "low_2.5"), 0.07, 2)
chk("Results, carbon", "manufacturing carbon retiring in the peak year, upper", H(peak_q, "high_97.5"), 0.18, 2)

# ---- Results: Western Australia ------------------------------------------------------------------------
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
