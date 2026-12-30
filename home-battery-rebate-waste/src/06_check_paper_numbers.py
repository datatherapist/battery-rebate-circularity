"""Step 6. Compare every number quoted in the manuscript with what the scripts reproduce.
  Input : results/numbers_*.json and the results tables written by steps 1-4, 8, 12, 13, 16 and 17, data/raw/ for the grid factors
  Output: results/paper_numbers_check.csv ; prints MISMATCH for any number that differs

A number matches when the reproduced value, rounded to the decimals the manuscript prints, equals the printed value.
The decimals follow the manuscript's rounding convention (Data and methods): energy, carbon and mass to two decimals,
percentages and battery sizes to one decimal, counts to whole numbers; rule-based percentages whole; operational-carbon
results to two significant figures. Run steps 1-4, 8, 12, 13, 16 and 17 first (run_all.py does).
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

# ---- Data versions, benchmark range, postcode test, system-level footprint, prediction thresholds -------
snap = pd.read_csv(RESULTS / "sensitivity_postcode_snapshot.csv").set_index("version")
V_REP = "report as used in the manuscript (15 months to Sept 2026)"
V_OCT = "31 Oct 2026 files only: size = capacity / installations, 15 months"
V_NOV = "30 Nov 2026 capacity, 31 Oct installations: size = capacity / installations, 15 months"
xc = pd.read_csv(RESULTS / "cross_check_postcode_vs_report.csv", index_col=0)
later = pd.read_csv(RAW / "cer_national_monthly_capacity_later_version.csv", index_col="month")
oct_ = pd.read_csv(RAW / "cer_national_monthly_from_postcode_files.csv", index_col="month")
chk("Methods, Data", "31 October files, total for the same 15 months (MWh)", snap.loc[V_OCT, "total_GWh"] * 1000, 15827, 0)
chk("Methods, Data", "31 October files against the report (%)", (snap.loc[V_OCT, "total_GWh"] / snap.loc[V_REP, "total_GWh"] - 1) * 100, 3.5, 1)
chk("Methods, Data", "30 November capacity file, total for the same 15 months (MWh)", snap.loc[V_NOV, "total_GWh"] * 1000, 15963, 0)
chk("Methods, Data", "30 November capacity file against the report (%)", (snap.loc[V_NOV, "total_GWh"] / snap.loc[V_REP, "total_GWh"] - 1) * 100, 4.4, 1)
chk("Methods, Data", "September 2026 in the report (MWh)", xc.loc["2026-09", "report_MWh"], 385, 0)
chk("Methods, Data", "September 2026 in the 30 November file (MWh)", later.loc["2026-09", "national_usable_MWh"], 842, 0)
chk("Methods, Data", "Western Australian total to October, 30 November file against 31 October file (%)",
    (later.loc[:"2026-10", "WA_usable_MWh_postcodes_in_31_Oct_file"].sum() / oct_.loc[:"2026-10", "WA_usable_MWh"].sum() - 1) * 100, 3.6, 1)
chk("Methods, extra capacity", "average size of September 2026 in the report (kWh)", d.avg_size_kWh.loc["2026-09"], 26.0, 1)
chk("Methods, extra capacity", "average size of September 2026 in the 31 October files (kWh)", xc.loc["2026-09", "avg_size_postcode_files_kWh"], 26.2, 1)
bmk = pd.read_csv(RESULTS / "sensitivity_benchmark_range.csv").set_index("benchmark")
mayaug = bmk.iloc[1]
chk("Methods, extra capacity", "upper end of the benchmark without September (kWh)", d.avg_size_kWh.loc["2026-05":"2026-08"].max(), 25.5, 1)
chk("Methods, extra capacity", "extra capacity with the May-August benchmark (GWh)", mayaug.extra_capacity_GWh, 2.45, 2)
chk("Methods, extra capacity", "extra capacity with the May-August benchmark, lower (GWh)", mayaug.lo_2_5, 2.01, 2)
chk("Methods, extra capacity", "extra capacity with the May-August benchmark, upper (GWh)", mayaug.hi_97_5, 2.88, 2)

chk("Table 9", "31 October files: total (GWh)", snap.loc[V_OCT, "total_GWh"], 15.83, 2)
chk("Table 9", "31 October files: extra capacity (GWh)", snap.loc[V_OCT, "extra_capacity_GWh"], 2.39, 2)
chk("Table 9", "31 October files: peak annual waste (thousand tonnes)", snap.loc[V_OCT, "peak_kt_per_year"], 23.97, 2)
chk("Table 9", "31 October files: peak year", snap.loc[V_OCT, "peak_year"], 2038, 0)
chk("Table 9", "30 November capacity: total (GWh)", snap.loc[V_NOV, "total_GWh"], 15.96, 2)
chk("Table 9", "30 November capacity: extra capacity (GWh)", snap.loc[V_NOV, "extra_capacity_GWh"], 2.42, 2)
chk("Table 9", "30 November capacity: peak annual waste (thousand tonnes)", snap.loc[V_NOV, "peak_kt_per_year"], 24.18, 2)
chk("Table 9", "30 November capacity: peak year", snap.loc[V_NOV, "peak_year"], 2038, 0)
chk("Table 9", "30 November capacity: peak year, lower", snap.loc[V_NOV, "peak_year_2_5"], 2036, 0)
chk("Table 9", "30 November capacity: peak year, upper", snap.loc[V_NOV, "peak_year_97_5"], 2041, 0)
chk("Results, data versions", "extra capacity, 31 October files against the report (%)", (snap.loc[V_OCT, "extra_capacity_GWh"] / snap.loc[V_REP, "extra_capacity_GWh"] - 1) * 100, 0.4, 1)
chk("Results, data versions", "extra capacity, 30 November file against the report (%)", (snap.loc[V_NOV, "extra_capacity_GWh"] / snap.loc[V_REP, "extra_capacity_GWh"] - 1) * 100, 1.6, 1)
chk("Results, data versions", "peak annual waste, 31 October files against the report (%)", (snap.loc[V_OCT, "peak_kt_per_year"] / snap.loc[V_REP, "peak_kt_per_year"] - 1) * 100, 3.5, 1)
chk("Results, data versions", "peak annual waste, 30 November file against the report (%)", (snap.loc[V_NOV, "peak_kt_per_year"] / snap.loc[V_REP, "peak_kt_per_year"] - 1) * 100, 4.4, 1)

# Table 7: postcode test (shown values as printed in the manuscript)
pt = pd.read_csv(RESULTS / "postcode_test.csv")
TABLE7 = [
    ("main: at least 20 installations in each window", 990, [-0.087, -0.122, -0.052, 0.038, -0.027, 0.102, -0.125, -0.208, -0.042], 0.16),
    ("at least 10 installations", 1273, [-0.072, -0.093, -0.052, 0.019, -0.048, 0.086, -0.091, -0.165, -0.018], 0.29),
    ("at least 40 installations", 653, [-0.100, -0.114, -0.085, 0.069, 0.022, 0.115, -0.168, -0.219, -0.117], 0.03),
    ("weighted by installations", 990, [-0.100, -0.123, -0.077, 0.070, 0.034, 0.105, -0.170, -0.222, -0.117], 0.04),
    ("regressor in logs", 990, [-0.207, -0.288, -0.126, 0.091, -0.054, 0.236, -0.298, -0.487, -0.109], 0.11),
    ("no state fixed effects", 990, [-0.085, -0.132, -0.039, 0.078, -0.028, 0.185, -0.164, -0.301, -0.027], 0.12),
    ("exploratory: regressor from the first window of each pair", 990, [-0.129, -0.171, -0.087, -0.126, -0.262, 0.011, -0.003, -0.100, 0.093], 0.95),
    ("exploratory: placebo that does not overlap the regressor window", 793, [-0.103, -0.133, -0.072, 0.030, -0.004, 0.065, -0.133, -0.197, -0.069], 0.04),
]
for spec, npc, vals, pshown in TABLE7:
    g = pt[pt.specification == spec].set_index("estimate")
    chk("Table 7", f"{spec}: postcodes", g.loc["policy", "postcodes"], npc, 0)
    got = [g.loc[e, c] for e in ("policy", "placebo", "policy minus placebo") for c in ("slope", "ci_low", "ci_high")]
    for lab, v, shown in zip(("policy slope", "policy lower", "policy upper", "placebo slope", "placebo lower", "placebo upper",
                              "difference", "difference lower", "difference upper"), got, vals):
        chk("Table 7", f"{spec}: {lab}", v, shown, 3)
    chk("Table 7", f"{spec}: bootstrap p, difference", g.loc["policy minus placebo", "p_wild_bootstrap"], pshown, 2)
chk("Results, postcode test", "postcodes in the files", N["n_postcodes_total"], 2501, 0)
chk("Results, postcode test", "postcodes in the main sample", N["n_postcodes_main"], 990, 0)
chk("Results, postcode test", "states in the main sample", N["n_states"], 7, 0)
chk("Results, postcode test", "bootstrap p, policy slope", N["postcode_pol_p_wild"], 0.03, 2)
chk("Results, postcode test", "cluster-robust p, difference", N["postcode_diff_p_t"], 0.01, 2)

# Table 6 extension: system-level footprint of 210 kg per kWh (Fett et al. 2023)
fp = pd.read_csv(RESULTS / "net_carbon_system_footprint.csv")


def FP(kg, group, view, col):
    r_ = fp[(fp.kg_per_kWh == kg) & (fp.group == group) & (fp.view == view)].iloc[0]
    return float(r_[col])


XT, AL = "extra capacity", "all batteries"
HH, SY = "household view", "system view"
for tag, kg_, group, view, med_, lo_, hi_, share_ in (
        ("extra, household, 210", 210.0, XT, HH, 0.90, 0.15, 2.2, 44), ("extra, system, 210", 210.0, XT, SY, 0.19, -0.078, 1.0, 3),
        ("all, household, 210", 210.0, AL, HH, 2.7, 1.5, 4.7, 100), ("all, system, 210", 210.0, AL, SY, 0.74, -0.22, 2.3, 37)):
    dd = 3 if lo_ == -0.078 else (2 if abs(med_) < 1 else 1)
    chk("Table 6", f"{tag}: return", FP(kg_, group, view, "return_median"), med_, 2 if med_ < 1 else 1)
    chk("Table 6", f"{tag}: lower", FP(kg_, group, view, "return_lo_2_5"), lo_, 3 if lo_ == -0.078 else (2 if abs(lo_) < 1 else 1))
    chk("Table 6", f"{tag}: upper", FP(kg_, group, view, "return_hi_97_5"), hi_, 1)
    chk("Table 6", f"{tag}: share of draws with a net benefit (%)", FP(kg_, group, view, "share_of_draws_net_benefit_pct"), share_, 0)
chk("Results, carbon", "extra capacity, cells at 105 kg per kWh, household view (times)", FP(105.0, XT, HH, "return_median"), 1.8, 1)
chk("Results, carbon", "extra capacity, cells at 105 kg per kWh, system view (times)", FP(105.0, XT, SY, "return_median"), 0.39, 2)
chk("Results, carbon", "extra capacity at 179 kg per kWh, household view (times)", FP(179.0, XT, HH, "return_median"), 1.1, 1)
chk("Results, carbon", "extra capacity at 241 kg per kWh, household view (times)", FP(241.0, XT, HH, "return_median"), 0.79, 2)
chk("Results, carbon", "system-level footprint of 210 against 62 (times)", 210 / 62, 3.4, 1)
chk("Methods, carbon", "cells at half of 210 (kg per kWh)", 210 / 2, 105, 0)
chk("Limitations", "extra capacity household return with 30% added to the footprint (times)", sens.loc["pack and enclosure add 30% to manufacturing carbon", "extra_return_household"], 2.4, 1)
chk("Limitations", "extra capacity household return with 60% added to the footprint (times)", sens.loc["pack and enclosure add 60% to manufacturing carbon", "extra_return_household"], 1.9, 1)
chk("Results, carbon", "extra capacity at 179 kg per kWh, system view (times)", FP(179.0, XT, SY, "return_median"), 0.23, 2)
chk("Results, carbon", "extra capacity at 241 kg per kWh, system view (times)", FP(241.0, XT, SY, "return_median"), 0.17, 2)
chk("Methods, carbon", "full-system footprint less one standard deviation (kg per kWh)", 210 - 31, 179, 0)
chk("Methods, carbon", "full-system footprint plus one standard deviation (kg per kWh)", 210 + 31, 241, 0)
chk("Methods, extra capacity", "September 2026 capacity in the 31 October files (MWh)", xc.loc["2026-09", "postcode_files_MWh"], 779, 0)
chk("Table 9", "31 October files: peak year, lower", snap.loc[V_OCT, "peak_year_2_5"], 2036, 0)
chk("Table 9", "31 October files: peak year, upper", snap.loc[V_OCT, "peak_year_97_5"], 2041, 0)

# Table 2: reference values and thresholds
chk("Table 2", "P1 ratio of May-Aug means", N["p1_ratio_of_means"], 3.6, 1)
chk("Table 2", "P1 lowest monthly ratio", N["p1_ratio_monthly_min"], 3.0, 1)
chk("Table 2", "P1 highest monthly ratio (threshold)", N["p1_ratio_monthly_max"], 4.0, 1)
chk("Table 2", "P2 lowest monthly average size Jul-Sep (kWh, threshold)", N["p2_size_min"], 24.8, 1)
chk("Table 2", "P2 highest monthly average size Jul-Sep (kWh)", N["p2_size_max"], 26.0, 1)
chk("Table 2", "P2 rise in average size May to September (kWh a month)", N["p2_size_slope_may_sep"], 0.95, 2)
chk("Table 2", "P3 lowest share above 28 kWh Jul-Sep (%, threshold)", N["p3_share_min"], 29.2, 1)
chk("Table 2", "P3 highest share above 28 kWh Jul-Sep (%)", N["p3_share_max"], 32.8, 1)
chk("Table 2", "P4 mean monthly installations below 14 kWh", N["p4_mean_under14"], 4430, 0)
chk("Table 2", "P4 largest monthly fall from the mean (%)", N["p4_dev_min_pct"], -15.6, 1)
chk("Table 2", "P4 largest monthly rise above the mean (%)", N["p4_dev_max_pct"], 6.8, 1)
chk("Table 2", "P4 band (%)", N["p4_band_pct"], 25, 0)

# Conclusions and abstract: ranges across the four baselines, rounded to whole percentages
chk("Conclusions", "28-50 kWh, smallest fall across baselines (%)", -N["band_28_50_change_max_pct"], 64, 0)
chk("Conclusions", "28-50 kWh, largest fall across baselines (%)", -N["band_28_50_change_min_pct"], 75, 0)
chk("Conclusions", "50 kWh or more, smallest fall across baselines (%)", -N["band_50plus_change_max_pct"], 88, 0)
chk("Conclusions", "50 kWh or more, largest fall across baselines (%)", -N["band_50plus_change_min_pct"], 92, 0)

# ---- Added after the main results: cause checks (step 18) and break-even rule (step 19) --------------------
# Break dates, national series, step-only model with Newey-West errors (Results, size; Limitations)
pb = pd.read_csv(RESULTS / "placebo_break_dates.csv")
pbs = pb[(pb.outcome == "average size (kWh)") & (pb["sample"] == "all 15 months")].set_index("break_month")
chk("Results, break dates", "May 2026 step, step-only model (kWh)", N["placebo_may_step"], -17.0, 1)
chk("Results, break dates", "May 2026 t statistic", N["placebo_may_t"], -17.1, 1)
chk("Results, break dates", "candidate break months", N["placebo_n_candidates"], 10, 0)
chk("Results, break dates", "rank of May by absolute t (1 = largest)", N["placebo_rank_of_may_by_abs_t"], 1, 0)
chk("Results, break dates", "June 2026 step (kWh)", pbs.loc["2026-06", "step"], -10.9, 1)
chk("Results, break dates", "June 2026 t", pbs.loc["2026-06", "t"], -2.3, 1)
chk("Results, break dates", "April 2026 step (kWh)", pbs.loc["2026-04", "step"], -8.9, 1)
chk("Results, break dates", "April 2026 t", pbs.loc["2026-04", "t"], -1.8, 1)
chk("Results, break dates", "mean step for breaks in Oct to Dec 2025 (kWh, about 10)", pbs.loc["2025-10":"2025-12", "step"].mean(), 10, 0)
chk("Results, break dates", "largest step in the ten months before May (kWh, absolute)", N["placebo_pre_max_abs_step"], 3.4, 1)
chk("Results, break dates", "largest step before May is the January 2026 break (1 = yes)",
    float(pb[(pb.outcome == "average size (kWh)") & (pb["sample"] == "before May 2026 only")].set_index("break_month").step.abs().idxmax() == "2026-01"), 1, 0)
shr = pb[(pb.outcome == "share above 28 kWh (pp)") & (pb["sample"] == "all 15 months")].set_index("break_month")
chk("Results, break dates", "share above 28 kWh, May step (percentage points)", shr.loc["2026-05", "step"], -62.5, 1)
chk("Results, break dates", "share above 28 kWh, May t", shr.loc["2026-05", "t"], -18.5, 1)
chk("Results, break dates", "ten candidates give a smallest rank-based p of", 1 / N["placebo_n_candidates"], 0.1, 1)

# Table 8: permutation checks on the postcode test
pm = pd.read_csv(RESULTS / "postcode_permutation.csv")
chk("Table 8", "shuffles of the regressor", N["perm_shuffles"], 19999, 0)
chk("Table 8", "smallest possible permutation p", 1 / (1 + N["perm_shuffles"]), 0.00005, 5)
for i, (lab, npc, grp, pol, pla, dif, pshown) in enumerate((
        ("main design, within state", 990, 7, -0.087, 0.038, -0.125, None),
        ("main design, state and two-digit block", 979, 38, -0.040, -0.011, -0.028, 0.14),
        ("non-overlapping placebo, within state", 793, 6, -0.061, 0.030, -0.091, None),
        ("non-overlapping placebo, state and block", 782, 35, -0.014, 0.010, -0.024, 0.28),
        ("non-overlapping, at least 10 installations", 1127, 8, -0.037, 0.019, -0.055, 0.003),
        ("non-overlapping, at least 40 installations", 433, 6, -0.098, 0.031, -0.130, None))):
    r = pm.iloc[i]
    chk("Table 8", f"{lab}: postcodes", r["postcodes"], npc, 0)
    chk("Table 8", f"{lab}: groups", r["groups"], grp, 0)
    chk("Table 8", f"{lab}: policy slope", r["policy_slope"], pol, 3)
    chk("Table 8", f"{lab}: placebo slope", r["placebo_slope"], pla, 3)
    chk("Table 8", f"{lab}: difference", r["difference"], dif, 3)
    if pshown is None:
        chk("Table 8", f"{lab}: permutation p below 0.001 (1 = yes)", float(r["permutation_p"] < 0.001), 1, 0)
    else:
        chk("Table 8", f"{lab}: permutation p", r["permutation_p"], pshown, 3 if pshown < 0.01 else 2)
chk("Results, postcode test", "difference in the main design, permutation (abstract and text)", N["perm_diff_s16"], -0.125, 3)

# Per-state slopes and leave-one-state-out range (Results, postcode test)
ps = pd.read_csv(RESULTS / "postcode_by_state.csv")
q16 = ps[ps.design == "step 16 design"].set_index("state")
for st, shown, dd in (("NSW", -0.165, 3), ("VIC", -0.168, 3), ("WA", -0.230, 3), ("QLD", -0.021, 3), ("ACT", 0.072, 3), ("SA", 0.068, 3), ("TAS", 0.109, 3)):
    chk("Results, postcode test", f"state slope of the difference, {st}", q16.loc[st, "slope_within_state"], shown, dd)
for st, shown in (("NSW", -7.8), ("VIC", -4.3), ("WA", -2.3)):
    chk("Results, postcode test", f"state t statistic, {st}", q16.loc[st, "t"], shown, 1)
chk("Results, postcode test", "Tasmania postcodes", q16.loc["TAS", "postcodes"], 10, 0)
chk("Results, postcode test", "states with a negative slope", N["state_neg_s16"], 4, 0)
chk("Results, postcode test", "states in the comparison", N["state_n_s16"], 7, 0)
chk("Results, postcode test", "exact sign test p", N["state_sign_p_s16"], 1.0, 1)
chk("Results, postcode test", "non-overlapping placebo: states with a negative slope", N["state_neg_np"], 5, 0)
chk("Results, postcode test", "non-overlapping placebo: states in the comparison", N["state_n_np"], 6, 0)
chk("Results, postcode test", "non-overlapping placebo: exact sign test p", N["state_sign_p_np"], 0.22, 2)
chk("Results, postcode test", "leave-one-state-out, most negative slope", N["loo_min_s16"], -0.142, 3)
chk("Results, postcode test", "leave-one-state-out, least negative slope", N["loo_max_s16"], -0.079, 3)

# Break-even footprints and the use of capacity above the usable size (Table 6, last four rows; Results, carbon)
chk("Table 6", "break-even footprint, extra capacity, household view (kg CO2e per kWh)", N["half_footprint_extra_hh"], 190, -1)
chk("Table 6", "break-even footprint, extra capacity, system view (kg CO2e per kWh)", N["half_footprint_extra_sys"], 41, 0)
chk("Table 6", "break-even footprint, all batteries, household view (kg CO2e per kWh)", N["half_footprint_fleet_hh"], 570, -1)
chk("Table 6", "break-even footprint, all batteries, system view (kg CO2e per kWh)", N["half_footprint_fleet_sys"], 160, -1)
chk("Table 6", "phi for half of draws at 62 kg, household view", N["phi_half_62_hh"], 0.05, 2)
chk("Table 6", "phi for half of draws at 62 kg, system view", N["phi_half_62_sys"], 0.18, 2)
chk("Table 6", "phi for half of draws at 210 kg, household view", N["phi_half_210_hh"], 0.16, 2)
chk("Table 6", "phi for half of draws at 210 kg, system view", N["phi_half_210_sys"], 0.64, 2)
chk("Results, carbon", "break-even 190 lies within one standard deviation of 210 (1 = yes)", float(179 <= N["half_footprint_extra_hh"] <= 241), 1, 0)
chk("Results, carbon", "phi of 0.64 against the top of the assumed range of 0.3 (times, more than 2)", float(N["phi_half_210_sys"] / 0.3 > 2), 1, 0)
ut = pd.read_csv(RESULTS / "net_carbon_usefulness_threshold.csv")
ut["phi"] = ut.phi.round(1)
UT = ut.set_index(["phi", "footprint_kg_per_kWh", "view"]).sort_index()
chk("Results, carbon", "phi 0.3 at 210 kg: household-view draws repaid (%)", UT.loc[(0.3, 210, "household view"), "share_of_draws_repaid_pct"], 99, 0)
chk("Results, carbon", "phi 0.3 at 210 kg: system-view draws repaid (%)", UT.loc[(0.3, 210, "system view"), "share_of_draws_repaid_pct"], 15, 0)
chk("Results, carbon", "no use above the usable size at 62 kg: household return (times)", UT.loc[(0.0, 62, "household view"), "return_median"], 0.41, 2)
chk("Results, carbon", "no use above the usable size at 62 kg: system return (times)", UT.loc[(0.0, 62, "system view"), "return_median"], 0.11, 2)
chk("Results, carbon", "full use above the usable size at 62 kg: system return (times, about five)", UT.loc[(1.0, 62, "system view"), "return_median"], 5, 0)
chk("Results, carbon", "mean of the assumed usable size S* (kWh)", (8 + 16) / 2, 12, 0)

# ---- Added for the outside evidence: published footprints (step 20) and field anchors (step 21) ------------
# Extra capacity at published footprints (Results, carbon). 58 and 92 kg: Degen et al. 2025; 210: Fett et al. 2023;
# 226: Jasper et al. 2022 as converted in step 20. The 62 kg rows are checked against Table 6 above.
for kg, ret_hh, sh_hh, ret_sys, sh_sys in [(58, 3.3, 90, 0.70, 40), (92, 2.1, 79, 0.44, 24), (226, 0.84, 39, 0.18, 2)]:
    chk("Results, published footprints", f"extra capacity at {kg} kg: household return (times)", N[f"extra_hh_{kg}_return"], ret_hh, 2 if ret_hh < 1 else 1)
    chk("Results, published footprints", f"extra capacity at {kg} kg: household share of draws repaid (%)", N[f"extra_hh_{kg}_share"], sh_hh, 0)
    chk("Results, published footprints", f"extra capacity at {kg} kg: system return (times)", N[f"extra_sys_{kg}_return"], ret_sys, 2)
    chk("Results, published footprints", f"extra capacity at {kg} kg: system share of draws repaid (%)", N[f"extra_sys_{kg}_share"], sh_sys, 0)
chk("Results, published footprints", "the 62 kg household return agrees with Table 6 (times)", N["extra_hh_62_return"], 3.1, 1)
chk("Results, published footprints", "the 210 kg household return agrees with Table 6 (times)", N["extra_hh_210_return"], 0.90, 2)
chk("Results, published footprints", "fleet at 58 kg: system return (times)", N["fleet_sys_58_return"], 2.7, 1)
chk("Results, published footprints", "fleet at 58 kg: system share of draws repaid (%)", N["fleet_sys_58_share"], 74, 0)
chk("Results, published footprints", "system-view break-even below the lowest published footprint (1 = yes)", N["system_view_breakeven_below_all_published"], 1, 0)
chk("Results, published footprints", "household-view break-even inside the published range (1 = yes)", N["household_breakeven_inside_published_range"], 1, 0)
chk("Results, published footprints", "lowest published footprint (kg CO2e per kWh)", N["lowest_published_footprint"], 58, 0)
chk("Methods, carbon", "Jasper et al. 2022 converted: 31 g per delivered kWh x 7,300 cycles (kg per kWh)", 31 * 7300 / 1000, 226, 0)
chk("Methods, carbon", "Jasper conversion in the repository (kg per kWh)", N["jasper_upper_bound_kg_per_kWh"], 226, 0)

# Early-retirement scenario anchored on field ageing (Results, retirement; Discussion; Limitations)
chk("Results, field anchor", "life lower bound: 20 points at 3 points a year (years)", N["life_lo_years"], 6.7, 1)
chk("Results, field anchor", "life upper bound: 20 points at 2 points a year (years)", N["life_hi_years"], 10, 0)
chk("Results, field anchor", "peak year, mean life 7 years, shape 4", N["peak_year_L7_k4"], 2033, 0)
chk("Results, field anchor", "peak annual volume, mean life 7 years, shape 4 (GWh)", N["peak_GWh_L7_k4"], 2.95, 2)
chk("Results, field anchor", "peak year, mean life 8 years, shape 4", N["peak_year_L8_k4"], 2034, 0)
chk("Results, field anchor", "peak annual volume, mean life 8 years, shape 4 (GWh)", N["peak_GWh_L8_k4"], 2.59, 2)
chk("Results, field anchor", "peak year, mean life 9 years, shape 4", N["peak_year_L9_k4"], 2035, 0)
chk("Results, field anchor", "peak annual volume, mean life 9 years, shape 4 (GWh)", N["peak_GWh_L9_k4"], 2.31, 2)
chk("Results, field anchor", "field-anchored peak, median (GWh a year)", N["mc_peak_GWh_median"], 2.77, 2)
chk("Results, field anchor", "field-anchored peak, lower end (GWh a year)", N["mc_peak_GWh_lo"], 1.80, 2)
chk("Results, field anchor", "field-anchored peak, upper end (GWh a year)", N["mc_peak_GWh_hi"], 4.05, 2)
chk("Results, field anchor", "field-anchored peak year, median", N["mc_peak_year_median"], 2034, 0)
chk("Results, field anchor", "field-anchored peak year, lower end", N["mc_peak_year_lo"], 2033, 0)
chk("Results, field anchor", "field-anchored peak year, upper end", N["mc_peak_year_hi"], 2036, 0)
chk("Results, field anchor", "main-model peak, median (GWh a year)", N["peak_gwh_yr_med"], 1.87, 2)
chk("Results, field anchor", "main-model peak year, median", N["peak_year_med"], 2038, 0)
chk("Results, field anchor", "field-anchored peak above the main model (%)", (N["mc_peak_GWh_median"] / N["peak_gwh_yr_med"] - 1) * 100, 48, 0)
chk("Results, field anchor", "years earlier than the main model", N["peak_year_med"] - N["mc_peak_year_median"], 4, 0)

# Outside size series (Results, cause): German level and the second Australian source
chk("Results, outside series", "Germany, average new home battery, 2022 (kWh)", N["de_2022"], 8.8, 1)
chk("Results, outside series", "Germany, average new home battery, 2025, derived (kWh)", N["de_2025"], 8.3, 1)
chk("Results, outside series", "Australia July 2025 over Germany 2025 (times)", N["au_jul25_over_de"], 2.1, 1)
chk("Results, outside series", "Australia April 2026 over Germany 2025 (times)", N["au_apr_over_de"], 4.4, 1)
chk("Results, outside series", "Australia May 2026 over Germany 2025 (times)", N["au_may_over_de"], 2.6, 1)
chk("Results, outside series", "SunWiz average size April 2026 (kWh)", N["sunwiz_apr"], 44, 0)
chk("Results, outside series", "SunWiz average size May 2026 (kWh)", N["sunwiz_may"], 38, 0)
chk("Results, outside series", "SunWiz average size June 2026 (kWh)", N["sunwiz_jun"], 26.2, 1)
chk("Results, outside series", "SunWiz change April to June (kWh)", N["sunwiz_apr_to_jun"], -17.8, 1)
chk("Results, outside series", "regulator change April to May (kWh)", N["cer_apr_to_may"], -14.9, 1)

sw = pd.read_csv(RESULTS / "sunwiz_vs_cer_size.csv").dropna(subset=["difference"]).set_index("period")
chk("Results, outside series", "SunWiz above the regulator's series, smallest of four months (kWh)", sw.drop("2026-05")["difference"].min(), 2.0, 1)
chk("Results, outside series", "SunWiz above the regulator's series, largest of four months (kWh)", sw.drop("2026-05")["difference"].max(), 7.2, 1)
chk("Results, outside series", "SunWiz above the regulator's series in May 2026 (kWh)", sw.loc["2026-05", "difference"], 16.1, 1)
chk("Results, outside series", "months in which both series are reported", len(sw), 5, 0)
chk("Results, outside series", "Germany 2025 derived: 4.57 GWh over about 550,000 systems (kWh)", 4.57e6 / 550000, 8.3, 1)


# 2027 test (steps 22 and 23): reference values, scenarios, simulated operating characteristics, band order
import math
pw = pd.read_csv(RESULTS / "predictions_2027_power.csv")


def pwv(scen, tau, noise, col):
    r = pw[pw.scenario.str.startswith(scen) & (pw.tau_points == tau) & (pw.noise_multiplier == noise)]
    return float(r[col].iloc[0]) * 100


none_ = "no rule effect"
tot_ = "total-support rule"
chk("Table 2, P5", "factor before 1 January 2027 (certificates per kWh)", N["factor_dec_2026"], 6.8, 1)
chk("Table 2, P5", "factor from 1 January 2027", N["factor_jan_2027"], 5.7, 1)
chk("Table 2, P5", "factor from 1 April 2027", N["factor_apr_2027"], 5.0, 1)
chk("Table 2, P5", "rise in the share above 28 kWh in April 2026 on February-March (points)", N["anticipation_max_pts"], 15.2, 1)
chk("Table 2, P6", "reference 14-28 kWh installations a month, May to August 2026 mean", mon.loc["2026-05":"2026-08", "14-28"].mean(), 16028, 0)
chk("Table 2, P6", "rise in the 14-28 kWh band in May 2026 (%)", N["band_14_28_change_pct"], 9.4, 1)
chk("Table 2, P6", "fall in marginal support in the 14-28 kWh band in May 2026 (%)", -N["marginal_support_change_band2_pct"], 51, 0)
chk("Decision rule", "midpoint share above 28 kWh for reading S (%)", N["share_midpoint_pct"], 15.3, 1)
chk("Decision rule", "share above 28 kWh under the marginal-rate reading (%)", N["share_marginal_rule_pct"], 7.6, 1)
chk("Decision rule", "share above 28 kWh under the total-support reading (%)", N["share_total_rule_pct"], 22.9, 1)
chk("Decision rule", "fall in the 28-50 kWh band under the marginal-rate reading (%)", N["fall_marginal_rule_pct"], 82, 0)
chk("Decision rule", "fall in the 28-50 kWh band under the total-support reading (%)", N["fall_total_rule_pct"], 34, 0)
chk("Results, band order", "Spearman correlation with the cut in total support", N["band_order_rho_total"], 0.8, 1)
chk("Results, band order", "exact one-sided p, total support", N["band_order_p_total"], 0.17, 2)
chk("Results, band order", "Spearman correlation with the cut in marginal support", N["band_order_rho_marginal"], -0.4, 1)
chk("Results, band order", "exact one-sided p, marginal support", N["band_order_p_marginal"], 0.79, 2)
chk("Results, band order", "orderings of four bands", math.factorial(4), 24, 0)
chk("Decision rule", "P2 and P3 met with no effect, level drift 0 (%)", pwv(none_, 0.0, 1.0, "p_P2_and_P3"), 5.0, 1)
chk("Decision rule", "P2 and P3 met with no effect, level drift 2.5 points (%)", pwv(none_, 2.5, 1.0, "p_P2_and_P3"), 24.3, 1)
chk("Decision rule", "P2 and P3 met with no effect, level drift 5 points (%)", pwv(none_, 5.0, 1.0, "p_P2_and_P3"), 35.5, 1)
chk("Decision rule", "replicated verdict with no effect, drift 0 (%)", pwv(none_, 0.0, 1.0, "p_P2_P3_and_timing"), 2.8, 1)
chk("Decision rule", "replicated verdict with no effect, drift 2.5 (%)", pwv(none_, 2.5, 1.0, "p_P2_P3_and_timing"), 6.9, 1)
chk("Decision rule", "replicated verdict with no effect, drift 5 (%)", pwv(none_, 5.0, 1.0, "p_P2_P3_and_timing"), 5.2, 1)
chk("Decision rule", "all four conditions met under the total-support rule, drift 0 (%)", pwv(tot_, 0.0, 1.0, "p_P2_P3_and_timing"), 99.0, 1)
chk("Decision rule", "all four conditions met under the total-support rule, drift 2.5 (%)", pwv(tot_, 2.5, 1.0, "p_P2_P3_and_timing"), 94.1, 1)
chk("Decision rule", "all four conditions met under the total-support rule, drift 5 (%)", pwv(tot_, 5.0, 1.0, "p_P2_P3_and_timing"), 77.9, 1)
chk("Decision rule", "placebo passes, drift of 10% (%)", N["p4_pass_log_tau_0_10"] * 100, 96.6, 1)
chk("Decision rule", "placebo passes, drift of 25% (%)", N["p4_pass_log_tau_0_25"] * 100, 67.6, 1)
chk("Decision rule", "uninformative from drift, lower end (%)", 100 - N["p4_pass_log_tau_0_10"] * 100, 3, 0)
chk("Decision rule", "uninformative from drift, upper end (%)", 100 - N["p4_pass_log_tau_0_25"] * 100, 32, 0)
chk("Decision rule", "S names the true reading, shift of 2.5 points (%)", N["signal_correct_total_tau2_5"] * 100, 99.8, 1)
chk("Decision rule", "S names the true reading, shift of 5 points (%)", N["signal_correct_total_tau5"] * 100, 93.2, 1)
chk("Limitations", "P2 and P3 met with no effect, smallest of the settings (%)", pw[pw.scenario.str.startswith(none_)].p_P2_and_P3.min() * 100, 5, 0)
chk("Limitations", "P2 and P3 met with no effect, largest of the settings (%)", pw[pw.scenario.str.startswith(none_)].p_P2_and_P3.max() * 100, 36, 0)
chk("Limitations", "replicated verdict with no effect, smallest of the settings (%)", pw[pw.scenario.str.startswith(none_)].p_P2_P3_and_timing.min() * 100, 3, 0)
chk("Limitations", "replicated verdict with no effect, largest of the settings (%)", pw[pw.scenario.str.startswith(none_)].p_P2_P3_and_timing.max() * 100, 10, 0)
chk("Discussion, marginal against total", "fall in total support from April 2027, 7 kWh battery (%)", -N["apr27_total_change_7kWh_pct"], 12, 0)
chk("Discussion, marginal against total", "fall in total support from April 2027, 39 kWh battery (%)", -N["apr27_total_change_39kWh_pct"], 24, 0)
chk("Discussion, marginal against total", "share above 28 kWh, marginal-rate reading (%, to the nearest whole)", N["share_marginal_rule_pct"], 8, 0)
chk("Discussion, marginal against total", "share above 28 kWh, total-support reading (%, to the nearest whole)", N["share_total_rule_pct"], 23, 0)

# Public cost per tonne (step 24); Table 10 and the text of the cost section
chk("Results, public cost", "support for the extra capacity (A$ billion)", N["cost_median_bn"], 0.75, 2)
chk("Results, public cost", "support for the extra capacity, lower end (A$ billion)", N["cost_p05_bn"], 0.59, 2)
chk("Results, public cost", "support for the extra capacity, upper end (A$ billion)", N["cost_p95_bn"], 0.91, 2)
chk("Results, public cost", "support per extra kWh (A$)", N["support_per_extra_kwh_median"], 314, 0)
chk("Results, public cost", "support per kWh from January to April 2026 (A$)", N["marg_support_to_apr26_A_per_kWh"], 336, 0)
chk("Results, public cost", "extra capacity in the months counted (GWh)", N["extra_gwh_median"], 2.38, 2)
chk("Table 10", "household view: draws with a positive net (%)", N["share_positive_hh"] * 100, 88, 0)
chk("Table 10", "household view: cost per net tonne, median of positive draws (A$)", N["cost_per_t_median_among_positive_hh"], 2100, -2)
chk("Table 10", "household view: interquartile range, lower (A$)", N["cost_per_t_p25_among_positive_hh"], 1400, -2)
chk("Table 10", "household view: interquartile range, upper (A$)", N["cost_per_t_p75_among_positive_hh"], 4300, -2)
chk("Table 10", "system view: draws with a positive net (%)", N["share_positive_sys"] * 100, 37, 0)
chk("Table 10", "system view: cost per net tonne, median of positive draws (A$)", N["cost_per_t_median_among_positive_sys"], 6700, -2)
chk("Table 10", "system view: interquartile range, lower (A$)", N["cost_per_t_p25_among_positive_sys"], 3600, -2)
chk("Table 10", "system view: interquartile range, upper (A$)", N["cost_per_t_p75_among_positive_sys"], 15200, -2)
chk("Table 10", "all batteries, household view (A$ per net tonne)", N["fleet_A_per_t_hh"], 619, 0)
chk("Table 10", "all batteries, system view (A$ per net tonne)", N["fleet_A_per_t_sys"], 3400, -2)
chk("Table 10", "one more kWh at 10 kWh, household view (A$ per net tonne)", N["marg_A_per_t_hh_10kWh"], 334, 0)
chk("Table 10", "one more kWh at 10 kWh, household view, draws positive (%)", N["marg_share_pos_hh_10kWh"] * 100, 95, 0)
chk("Table 10", "one more kWh at 10 kWh, system view (A$ per net tonne)", N["marg_A_per_t_sys_10kWh"], 1100, -2)
chk("Table 10", "one more kWh at 10 kWh, system view, draws positive (%)", N["marg_share_pos_sys_10kWh"] * 100, 69, 0)
chk("Table 10", "one more kWh at 20 kWh or above, household view (A$ per net tonne)", N["marg_A_per_t_hh_20kWh"], 2400, -2)
chk("Table 10", "one more kWh at 20 kWh or above, household view, draws positive (%)", N["marg_share_pos_hh_20kWh"] * 100, 81, 0)
chk("Table 10", "one more kWh at 20 kWh or above, system view (A$ per net tonne)", N["marg_A_per_t_sys_20kWh"] if "marg_A_per_t_sys_20kWh" in N else float(pd.read_csv(RESULTS / "public_cost_marginal_by_size.csv").query("rule == 'to April 2026' and size_kWh == 20").median_A_per_net_t_sys.iloc[0]), 7700, -2)
chk("Table 10", "one more kWh at 20 kWh or above, system view, draws positive (%)", N["marg_share_pos_sys_20kWh"] * 100, 33, 0)
chk("Results, public cost", "system view: draws with no net carbon above the usable size (%)", 100 - N["marg_share_pos_sys_20kWh"] * 100, 67, 0)
chk("Results, public cost", "support for one more kWh at 40 kWh from May 2026 (A$)", N["marg_support_28_may26_A_per_kWh"], 41, 0)
chk("Results, public cost", "cost per net tonne in times the ACCU price", N["times_accu_hh"], 57, 0)
chk("Results, public cost", "ACCU price (A$ per tonne)", N["accu_spot_A_per_t"], 37.50, 2)
chk("Results, public cost", "cost containment price, 2026-27 (A$ per tonne)", N["cost_containment_A_per_t"], 87.72, 2)
chk("Results, public cost", "cost per net tonne in times the cost containment price", N["cost_per_t_median_among_positive_hh"] / N["cost_containment_A_per_t"], 24, 0)
chk("Results, public cost", "system view: median net carbon of the extra capacity (Mt)", N["net_sys_median_Mt"], -0.05, 2)
chk("Results, public cost", "all batteries: modelled support (A$ billion)", N["fleet_cost_bn"], 4.8, 1)
chk("Results, throughput", "observed cycling, lower end (cycles a day)", N["c_obs_lo"], 0.55, 2)
chk("Results, throughput", "observed cycling, upper end (cycles a day)", N["c_obs_hi"], 0.68, 2)
chk("Results, throughput", "household view net carbon, main model (Mt)", N["main_hh_net_Mt"], 0.30, 2)
chk("Results, throughput", "household view net carbon, observed cycling (Mt)", N["obs_hh_net_Mt"], 0.33, 2)
chk("Results, throughput", "system view net carbon, observed cycling (Mt)", N["obs_sys_net_Mt"], -0.05, 2)
chk("Results, throughput", "AEMO evening-peak window, reduction in import times five hours (kWh a day)", N["aemo_window_kWh_per_day"], 3.5, 1)
chk("Results, throughput", "modelled discharge per installation, median (kWh a day)", N["model_discharge_kWh_per_day_median"], 8.2, 1)
chk("Results, throughput", "modelled discharge per installation, lower end (kWh a day)", N["model_discharge_kWh_per_day_p05"], 5.2, 1)
chk("Results, throughput", "modelled discharge per installation, upper end (kWh a day)", N["model_discharge_kWh_per_day_p95"], 12.1, 1)
chk("Results, throughput", "draws below the AEMO window (%)", N["share_draws_below_aemo_window"] * 100, 0.02, 2)
tp = pd.read_csv(RAW / "field_throughput_published.csv").set_index("series")
chk("Results, throughput", "AEMO June quarter 2026 reduction in evening-peak import (kW)", float(tp.loc["aemo_evening_peak_import_reduction_kW_Q2_2026", "value"]), 0.7, 1)
chk("Results, throughput", "AEMO September quarter 2026 reduction in evening-peak import (%)", float(tp.loc["aemo_evening_peak_import_reduction_percent_Q3_2026", "value"]), 74, 0)
chk("Results, throughput", "evening-peak window (hours)", float(tp.loc["aemo_evening_peak_window_hours", "value"]), 5, 0)


# ---- RQ4: alternative rebate shapes (step 25; Table 11 and the Results text) ----------------------------------------------------------
fr = pd.read_csv(RESULTS / "design_frontier_sensitivity.csv")
for tag, nm, a_, b_ in (("A", "old shape", 100, 848), ("B", "May 2026 tiers", 59, 295), ("D", "April 2027 shape at the 2026 factor", 41, 159),
                         ("E", "cap at 14 kWh", 34, 117), ("H", "cap at the cycling limit", 32, 95), ("Dp", "April 2027 rule at its own factor 5.0", 41, 117)):
    chk("Table 11", f"{nm}: buyers still buying per 100 reference installations (total-support reading)", N[f"d{tag}_T_installs_retained_per_100k_median"] / 1000, a_, 0)
    chk("Table 11", f"{nm}: public cost per 100,000 reference installations (A$ million)", N[f"d{tag}_T_public_cost_A_million_median"], b_, 0)
for tag, nm, hh, sy in (("A", "old shape", 562, 1900), ("B", "May 2026 tiers", 360, 1200), ("D", "April 2027 shape at the 2026 factor", 290, 960),
                         ("E", "cap at 14 kWh", 264, 870), ("H", "cap at the cycling limit", 229, 750), ("Dp", "April 2027 rule at its own factor 5.0", 213, 710)):
    chk("Table 11", f"{nm}: A$ per net tonne, household view", N[f"d{tag}_T_A_per_net_t_hh"], hh, 0)
    chk("Table 11", f"{nm}: A$ per net tonne, system view", N[f"d{tag}_T_A_per_net_t_sys"], sy, -2 if sy >= 1000 else -1)
chk("Results, RQ4", "marginal-rate reading: buyers still buying with a cap at 14 kWh (per 100)", N["dE_M_installs_retained_per_100k_median"] / 1000, 24, 0)
chk("Results, RQ4", "marginal-rate reading: buyers still buying with a cap at the cycling limit (per 100)", N["dH_M_installs_retained_per_100k_median"] / 1000, 25, 0)
chk("Results, RQ4", "marginal-rate reading: A$ per net tonne with a cap at 14 kWh, household view", N["dE_M_A_per_net_t_hh"], 258, 0)
chk("Results, RQ4", "marginal-rate reading: A$ per net tonne with a cap at the cycling limit, household view", N["dH_M_A_per_net_t_hh"], 227, 0)
chk("Results, RQ4", "cap at the cycling limit: net carbon per 100,000 installations (Mt)", N["dH_T_net_household_Mt_median"], 0.41, 2)
chk("Results, RQ4", "old shape: net carbon per 100,000 installations (Mt)", N["dA_T_net_household_Mt_median"], 1.51, 2)
chk("Results, RQ4", "cap at the cycling limit: share of the old shape's net carbon (%)", 100 * N["dH_T_net_household_Mt_median"] / N["dA_T_net_household_Mt_median"], 27, 0)
chk("Results, RQ4", "cap at the cycling limit: share of the old shape's public cost (%)", 100 * N["dH_T_public_cost_A_million_median"] / N["dA_T_public_cost_A_million_median"], 11, 0)
chk("Results, RQ4", "smallest share of lost large-battery buyers who must have bought a smaller one, February-March baseline (%)", 100 * N["downsizing_min_feb_mar"], 6.5, 1)
chk("Results, RQ4", "largest share consistent with a monotone response, February-March baseline (%)", 100 * N["downsizing_max_feb_mar"], 23.1, 1)
chk("Results, RQ4", "model share above 28 kWh under the May 2026 rule (%)", N["dB_T_share_above_28kWh_pct_median"], 27.3, 1)
chk("Results, RQ4", "April 2027 rule, total-support reading: share above 28 kWh (%)", N["dDp_T_share_above_28kWh_pct_median"], 14.0, 1)
chk("Results, RQ4", "April 2027 rule, marginal-rate reading: share above 28 kWh (%)", N["dDp_M_share_above_28kWh_pct_median"], 17.5, 1)
chk("Results, RQ4", "March 2027 rule, marginal-rate reading: share above 28 kWh (%)", N["dCp_M_share_above_28kWh_pct_median"], 35.5, 1)
order_main = None
n_same = 0
n_runs = 0
for (sc, rd), g in fr[fr.design.isin(list("ABCDEFGH"))].groupby(["scenario", "reading"]):
    for col in ("A_per_net_t_hh", "A_per_net_t_sys"):
        o = "".join(g.sort_values(col).design)
        if sc.startswith("main") and rd == "total support" and col == "A_per_net_t_hh":
            order_main = o
        rows_o = (sc, rd, col, o)
        n_runs += 1
        n_same += int(o == "HEDCFBGA")
chk("Results, RQ4", "sensitivity runs (scenario x reading x view) with the main run's ranking HEDCFBGA, of 22", n_same, 22, 0)
chk("Results, RQ4", "main ranking by A$ per net tonne is H, E, D, C, F, B, G, A (1 = yes)", float(order_main == "HEDCFBGA"), 1, 0)

# ---- RQ5: end-of-life roadmap and stewardship levy (step 26; Table 12 and the Results text) --------------------------------------------
for tag, nm, tot, pk, lo, hi, yr, ylo, yhi in (("inst", "installed to September 2026", 189, 23.15, 14.57, 34.80, 2038, 2036, 2041),
                                                ("gov40", "40 GWh by 2030", 495, 53.86, 36.31, 73.32, 2040, 2037, 2043),
                                                ("cec59", "59.2 GWh by 2029-30", 732, 80.08, 53.93, 108.96, 2040, 2038, 2043)):
    chk("Table 12", f"{nm}: total battery mass (thousand tonnes)", N[f"{tag}_total_mass_kt_median"], tot, 0)
    chk("Table 12", f"{nm}: peak annual waste, median (thousand tonnes)", N[f"{tag}_peak_kt_per_year_median"], pk, 2)
    chk("Table 12", f"{nm}: peak annual waste, lower end (thousand tonnes)", N[f"{tag}_peak_kt_low"], lo, 2)
    chk("Table 12", f"{nm}: peak annual waste, upper end (thousand tonnes)", N[f"{tag}_peak_kt_high"], hi, 2)
    chk("Table 12", f"{nm}: peak year, median", N[f"{tag}_peak_year_median"], yr, 0)
    chk("Table 12", f"{nm}: peak year, lower end", N[f"{tag}_peak_year_low"], ylo, 0)
    chk("Table 12", f"{nm}: peak year, upper end", N[f"{tag}_peak_year_high"], yhi, 0)
chk("Results, RQ5", "40 GWh case: waste in 2036 (thousand tonnes)", N["gov40_kt_2036_median"], 30.41, 2)
chk("Results, RQ5", "40 GWh case: waste in 2036 as a share of CSIRO's all-lithium-ion projection for 2036 (%)", N["gov40_share_of_csiro_2036_projection_pct"], 22.4, 1)
chk("Results, RQ5", "installed to September 2026: waste in 2036 as a share of CSIRO's projection (%)", N["inst_share_of_csiro_2036_projection_pct"], 12.4, 1)
chk("Results, RQ5", "CSIRO projection for 2036 (thousand tonnes)", N["csiro_2036_t"] / 1000, 136, 0)
chk("Results, RQ5", "40 GWh case: cumulative waste to 2040 (thousand tonnes)", N["gov40_cum_kt_to_2040_median"], 281, 0)
chk("Results, RQ5", "purchase profile rising: 40 GWh peak (thousand tonnes)", N["timing_rising_peak_kt_median"], 51.8, 1)
chk("Results, RQ5", "purchase profile declining: 40 GWh peak (thousand tonnes)", N["timing_declining_peak_kt_median"], 56.6, 1)
chk("Results, RQ5", "purchase profile rising: peak year", N["timing_rising_peak_year_median"], 2040, 0)
chk("Results, RQ5", "purchase profile declining: peak year", N["timing_declining_peak_year_median"], 2040, 0)
for c, kg, v0, v3, v7, p3, l0, l3 in (("low", 4.50, 56, 39, 24, 14, 2.2, 1.5), ("mid", 8.50, 105, 73, 46, 27, 4.2, 2.9), ("high", 14.95, 185, 129, 81, 47, 7.4, 5.1)):
    chk("Table 12", f"levy {c} case: cost per kilogram (A$)", N[f"cost_{c}_A_per_kg"], kg, 2)
    chk("Table 12", f"levy {c} case: paid at retirement (A$ per kWh)", N[f"levy_{c}_0pct_levy_A_per_kWh_median"], v0, 0)
    chk("Table 12", f"levy {c} case: prepaid at 3% a year real (A$ per kWh)", N[f"levy_{c}_3pct_levy_A_per_kWh_median"], v3, 0)
    chk("Table 12", f"levy {c} case: prepaid at 7% a year real (A$ per kWh)", N[f"levy_{c}_7pct_levy_A_per_kWh_median"], v7, 0)
    chk("Table 12", f"levy {c} case: prepaid at 3% as a share of first-tier support at factor 6.8 (%)", N[f"levy_{c}_3pct_pct_of_first_tier_support_now"], p3, 0)
    chk("Table 12", f"levy {c} case: liability of a 40 GWh program, undiscounted (A$ billion)", N[f"levy_{c}_0pct_liability_A_bn_gov40_undiscounted"], l0, 1)
    chk("Table 12", f"levy {c} case: liability of a 40 GWh program, prepaid at 3% (A$ billion)", N[f"levy_{c}_3pct_prepaid_A_bn_gov40"], l3, 1)
chk("Results, RQ5", "first-tier support per kWh at factor 6.8 (A$)", N["support_per_kwh_now"], 272, 0)
chk("Results, RQ5", "first-tier support per kWh at factor 5.0 (A$)", N["support_per_kwh_apr27"], 200, 0)
chk("Results, RQ5", "extra capacity: mass (thousand tonnes)", N["extra_mid_mass_kt_median"], 29.38, 2)
for c, m, lo_, hi_, pc in (("low", 132, 99, 171, 18), ("mid", 250, 186, 323, 33), ("high", 439, 328, 568, 59)):
    chk("Results, RQ5", f"extra capacity, {c} cost case: end-of-life liability (A$ million)", N[f"extra_{c}_liability_A_million_median"], m, 0)
    chk("Results, RQ5", f"extra capacity, {c} cost case: lower end (A$ million)", N[f"extra_{c}_liability_A_million_low"], lo_, 0)
    chk("Results, RQ5", f"extra capacity, {c} cost case: upper end (A$ million)", N[f"extra_{c}_liability_A_million_high"], hi_, 0)
    chk("Results, RQ5", f"extra capacity, {c} cost case: share of its public cost (%)", N[f"extra_{c}_liability_pct_of_public_cost"], pc, 0)
chk("Results, RQ5", "extra capacity: public cost from certificates (A$ million)", N["extra_mid_public_cost_A_million"], 749, 0)

# ---- RQ6: value for money (step 27; Table 13 and the Results text) --------------------------------------------------------------------
chk("Results, RQ6", "GenCost utility battery, 2 hours: total cost (A$ per kWh)", N["utility_2h_per_kwh"], 525, 0)
chk("Results, RQ6", "GenCost utility battery, 4 hours: total cost (A$ per kWh)", N["utility_4h_per_kwh"], 385, 0)
chk("Results, RQ6", "GenCost utility battery, 8 hours: total cost (A$ per kWh)", N["utility_8h_per_kwh"], 308, 0)
chk("Results, RQ6", "GenCost utility battery, 2 hours: total cost (A$ per kW)", N["utility_2h_per_kw"], 1050, 0)
chk("Results, RQ6", "GenCost utility battery, 4 hours: total cost (A$ per kW)", N["utility_4h_per_kw"], 1540, 0)
chk("Results, RQ6", "GenCost household battery, installed, excluding subsidies (A$ per kWh)", N["home_price_per_kwh"], 1100, 0)
chk("Results, RQ6", "AEMO evening-peak import reduction (kW)", N["evening_kw"], 0.7, 1)
chk("Results, RQ6", "AEMO window times reduction (kWh a day)", N["evening_kwh_per_day"], 3.5, 1)
for tag, nm, size in (("old", "old rule", 32.24), ("may26", "May 2026 rule", 25.43), ("apr27", "April 2027 rule", 25.43)):
    if tag != "apr27":
        chk("Table 13", f"{nm}: average size of the mix priced (kWh)", N[f"{tag}_average_size_kWh"] if f"{tag}_average_size_kWh" in N else float(pd.read_csv(RESULTS / "value_for_money_by_rule.csv").set_index("rule").average_size_kWh.iloc[0]), size, 2)
vm = pd.read_csv(RESULTS / "value_for_money_by_rule.csv").set_index("rule")
VM = {"old": vm.iloc[0], "may26": vm.iloc[1], "apr27": vm.iloc[2]}
for tag, nm, sup, cy, lo_, hi_, ev, be4, be2 in (("old", "old rule", 10633, 710, 566, 1030, 3038, 6.9, 10.1), ("may26", "May 2026 rule", 5163, 374, 305, 519, 1475, 3.4, 4.9),
                                                 ("apr27", "April 2027 rule", 3124, 226, 185, 314, 893, 2.0, 3.0)):
    r_ = VM[tag]
    chk("Table 13", f"{nm}: support per installation (A$)", r_.support_per_install_A, sup, 0)
    chk("Table 13", f"{nm}: support per modelled cycled kWh, median (A$)", r_.support_per_cycled_kWh_A_median, cy, 0)
    chk("Table 13", f"{nm}: support per modelled cycled kWh, 5th percentile (A$)", r_.support_per_cycled_kWh_A_p5, lo_, 0)
    chk("Table 13", f"{nm}: support per modelled cycled kWh, 95th percentile (A$)", r_.support_per_cycled_kWh_A_p95, hi_, 0)
    chk("Table 13", f"{nm}: support per kWh moved into the evening each day (A$)", r_.support_per_observed_daily_evening_kWh_A, ev, 0)
    chk("Table 13", f"{nm}: evening reduction at which support equals a 4-hour utility battery (kW)", r_.breakeven_evening_reduction_kW_4h, be4, 1)
    chk("Table 13", f"{nm}: evening reduction at which support equals a 2-hour utility battery (kW)", r_.breakeven_evening_reduction_kW_2h, be2, 1)
chk("Results, RQ6", "May 2026 rule: support per evening kWh as a multiple of the 4-hour utility cost", VM["may26"].ratio_per_observed_daily_kWh_to_utility_4h, 3.8, 1)
chk("Results, RQ6", "April 2027 rule: support per evening kWh as a multiple of the 4-hour utility cost", VM["apr27"].ratio_per_observed_daily_kWh_to_utility_4h, 2.3, 1)
chk("Results, RQ6", "May 2026 rule: support per cycled kWh as a share of the 4-hour utility cost", VM["may26"].ratio_per_cycled_kWh_to_utility_4h, 0.97, 2)
chk("Results, RQ6", "May 2026 rule: observed 0.7 kW as a share of the 3.4 kW break-even (%)", 100 * 0.7 / VM["may26"].breakeven_evening_reduction_kW_4h, 21, 0)
chk("Results, RQ6", "May 2026 rule: smallest size at which support per cycled kWh passes the 4-hour utility cost (kWh)", VM["may26"].first_size_above_utility_4h_per_cycled_kWh, 24, 0)
chk("Results, RQ6", "May 2026 rule: support as a share of the installed household price (%)", VM["may26"].support_share_of_household_price_pct, 18, 0)
ck = pd.read_csv(RESULTS / "value_for_money_cycling_check.csv").set_index("quantity")
chk("Results, RQ6", "modelled discharge per installation, median (kWh a day)", ck.model_daily_discharge_per_battery_kWh_median.iloc[0], 8.2, 1)
chk("Results, RQ6", "observed evening kWh as a share of modelled discharge, median", ck.scale_observed_over_model_median.iloc[0], 0.43, 2)
chk("Results, RQ6", "observed evening kWh as a share of modelled discharge, 5th percentile", ck.scale_observed_over_model_p5.iloc[0], 0.29, 2)
chk("Results, RQ6", "observed evening kWh as a share of modelled discharge, 95th percentile", ck.scale_observed_over_model_p95.iloc[0], 0.67, 2)
for q, (m_, s_, lo_, hi_, sh_) in {"fleet household": (9.24, 3.92, 3.10, 5.10, 100), "fleet system": (2.51, 1.12, -0.21, 2.64, 54),
                                   "extra capacity household": (3.06, 1.32, 0.34, 2.34, 66), "extra capacity system": (0.66, 0.29, -0.06, 1.10, 8)}.items():
    r_ = ck.loc[q]
    chk("Results, RQ6", f"{q}: carbon return in the model (times)", r_.return_model_median, m_, 2)
    chk("Results, RQ6", f"{q}: carbon return if discharge is only the evening-window floor (times)", r_.return_scaled_to_observed_median, s_, 2)
    chk("Results, RQ6", f"{q}: lower end at the floor (times)", r_.return_scaled_p5, lo_, 2)
    chk("Results, RQ6", f"{q}: upper end at the floor (times)", r_.return_scaled_p95, hi_, 2)
    chk("Results, RQ6", f"{q}: draws above 1 at the floor (%)", r_.share_above_1_scaled_pct, sh_, 0)

T = pd.DataFrame(rows)
T.to_csv(RESULTS / "paper_numbers_check.csv", index=False)
bad = T[T.match != "yes"]
print(T.to_string(index=False))
print(f"\n{len(T)} numbers checked, {len(bad)} mismatches")
if len(bad):
    print(bad.to_string(index=False))
    sys.exit(1)   # non-zero exit so run_all.py and the tests stop on any mismatch
