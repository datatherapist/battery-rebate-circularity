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

chk("Table 8", "31 October files: total (GWh)", snap.loc[V_OCT, "total_GWh"], 15.83, 2)
chk("Table 8", "31 October files: extra capacity (GWh)", snap.loc[V_OCT, "extra_capacity_GWh"], 2.39, 2)
chk("Table 8", "31 October files: peak annual waste (thousand tonnes)", snap.loc[V_OCT, "peak_kt_per_year"], 23.97, 2)
chk("Table 8", "31 October files: peak year", snap.loc[V_OCT, "peak_year"], 2038, 0)
chk("Table 8", "30 November capacity: total (GWh)", snap.loc[V_NOV, "total_GWh"], 15.96, 2)
chk("Table 8", "30 November capacity: extra capacity (GWh)", snap.loc[V_NOV, "extra_capacity_GWh"], 2.42, 2)
chk("Table 8", "30 November capacity: peak annual waste (thousand tonnes)", snap.loc[V_NOV, "peak_kt_per_year"], 24.18, 2)
chk("Table 8", "30 November capacity: peak year", snap.loc[V_NOV, "peak_year"], 2038, 0)
chk("Table 8", "30 November capacity: peak year, lower", snap.loc[V_NOV, "peak_year_2_5"], 2036, 0)
chk("Table 8", "30 November capacity: peak year, upper", snap.loc[V_NOV, "peak_year_97_5"], 2041, 0)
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
chk("Table 8", "31 October files: peak year, lower", snap.loc[V_OCT, "peak_year_2_5"], 2036, 0)
chk("Table 8", "31 October files: peak year, upper", snap.loc[V_OCT, "peak_year_97_5"], 2041, 0)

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

T = pd.DataFrame(rows)
T.to_csv(RESULTS / "paper_numbers_check.csv", index=False)
bad = T[T.match != "yes"]
print(T.to_string(index=False))
print(f"\n{len(T)} numbers checked, {len(bad)} mismatches")
if len(bad):
    print(bad.to_string(index=False))
    sys.exit(1)   # non-zero exit so run_all.py and the tests stop on any mismatch
