# Home battery rebate design and future battery waste: analysis code

**Data attribution:** Based on Clean Energy Regulator material licensed under a Creative Commons Attribution 4.0 licence (<https://cer.gov.au/about-us/our-policies/copyright>). The regulator's statement does not name data files; confirm with the regulator before public release.

Code and input data behind the manuscript "Home battery sizes fell after Australia's rebate change: implications for carbon payback and future waste" (Australia's Cheaper Home Batteries Program, July 2025 to September 2026).

Authors: [to be completed]. Repository URL and archive DOI: [to be added on release]. Licence: [to be chosen]. Citation: [to be added].

## What the code does

1. Builds a monthly national table of home battery capacity, average size and size bands from the Clean Energy Regulator's published figures.
2. Measures how concentrated Western Australian batteries are across postcodes.
3. Estimates the change in average battery size and in the share of batteries above 28 kWh when the rebate tiers started on 1 May 2026 (interrupted time series, Newey-West standard errors, 2 lags, t distribution), plus a two-step model for January and May and a comparison of April with May.
4. Estimates the extra capacity installed because of the earlier rules, its carbon and mass, and when it retires (Weibull cohorts, Monte Carlo).
5. Counts installations by size band, tests how the timing result depends on the spread of battery lifetimes, and draws the manuscript's eight figures (steps 13 and 14).
6. Compares every number quoted in the manuscript (515 of them, including every table) with what the code reproduces.
7. (Optional) builds national monthly totals from the regulator's two postcode files.
8. Cross-checks the report against those later files and tests how much the results change.
9. Measures the announcement effect: what buyers did between the first signal (15 December 2025), the published tiers (17 February 2026) and the rule change (1 May 2026), which we treat as a consumer mindset shift caused by the regulation.
10. Compares our numbers with 14 figures stated in official publications.
11. Compares battery weight per kWh across brands (datasheets) and tests the mass assumption.
12. Estimates the operational carbon of the batteries (household and system views), its payback by state and size, and its sensitivity (manuscript Table 6).
13. Tests, across postcodes, whether those that bought larger systems before the announcement fell furthest, against a placebo period and with a wild cluster bootstrap (step 16, manuscript Table 7).
14. Recomputes the extra capacity and the retirement peak with later versions of the regulator's data (steps 8 and 15, manuscript Table 9), and repeats the carbon result at the full-system manufacturing footprint (step 12, Table 6).
15. Derives the reference values and thresholds of the 2027 predictions from the series (step 17, Table 2).
16. Probes the cause of the size response (step 18, manuscript Table 8 and the break-date comparison): the step in average size with the break placed in each month; a permutation test of the postcode result within states and within two-digit postcode blocks; per-state slopes. These checks are exploratory and were added after the main results.
17. Turns the carbon result into a rule (step 19, Table 6): the manufacturing footprint at which half of the draws repay their carbon, and how much capacity above the usable size households must cycle for that to happen.
18. Places that rule on footprints published by other studies (step 20): 58 and 92 kg (cells, Degen et al. 2025), 62 (Peiseler et al. 2024), 210 (Fett et al. 2023) and 226 kg (our conversion of Jasper et al. 2022), and checks on which side of the break-even each falls.
19. Reruns the retirement model with lives at the early end of the field evidence on home-battery ageing (step 21), and sets Australian average sizes beside German averages and a second Australian source (SunWiz, as reported in the press).
20. Builds the support schedule by size band and month, including the announced changes of 1 January, 1 March and 1 April 2027, the two readings of how households respond (to the marginal rate or to total support), and simulated false-positive and power checks for the 2027 predictions (step 22). Also tests, over the four size bands of May 2026, whether the order of the falls follows total or marginal support.
21. The executable 2027 test (step 23): evaluates P1 to P6, the timing conditions T1 and T2, the reading S and the decision rule on the regulator's 2027 data once they are saved as `data/raw/cer_monthly_2027.csv` (a template is in `data/raw/cer_monthly_2027_TEMPLATE.csv`). Without that file it runs a demonstration on simulated and hand-built series that checks the code returns the verdict each was built for.
22. The public cost per net tonne of CO2e (step 24): certificates at A$40 for the extra capacity and for all batteries, the cost of one more kWh by battery size under each rule, a re-run of the carbon model at the observed German cycling rate, and a plausibility check against AEMO's evening-peak figures.
23. Alternative rebate shapes (step 25): eight schedules (the old flat rate, the May 2026 tiers, the announced March and April 2027 shapes, and hard caps at 14, 20 and 28 kWh and at the usable size) and the two announced 2027 rules at their own factors, each costed per 100,000 reference installations with the size mix of February and March 2026. The buyers' response is fitted to the four size bands of May 2026 under both readings (total support, marginal rate) and four baselines; the share of lost buyers who downsize is bounded from the data. Gives retained installations, public cost, net carbon and cost per net tonne, and tests the ranking under six sensitivity settings.
24. An end-of-life roadmap and stewardship levy (step 26): the retirement of program batteries under the installed capacity (15.29 GWh), the government's 40 GWh target for 2030 and the Clean Energy Council's 59.2 GWh trend, as tonnes a year with the step 12 lifetime draws and three purchase profiles; and the levy per kWh (and per kg) that would prefund collection and recycling at three sourced cost levels, paid at retirement or prepaid at 0, 3 and 7% a year real, against the support per kWh and the household price. Also the end-of-life liability of the extra capacity.
25. Value for money (step 27): the rebate per modelled cycled kWh, per kWh that AEMO's evening-peak figure implies a battery household moves into the evening each day, and the evening reduction in kW at which the rebate would equal the whole cost of a 2- or 4-hour utility-scale battery (CSIRO GenCost 2025-26). Also re-scales the carbon returns of step 12 to the evening-window figure as a floor on discharge.

## Quick start

```
pip install -r requirements.txt
python run_all.py                    # all steps, about 1 minute
python run_all.py --no-exploratory   # only what the manuscript uses
python -m unittest discover -s tests -v
```

The tests check the input files, the helper functions, and run the whole analysis from a clean copy. Set `SKIP_SLOW=1` to skip the 30-second full run.

**Before relying on the results, read [`docs/ISSUES.md`](docs/ISSUES.md)**, the list of known problems with the data, models and science, with fixes and priorities.

Everything runs in 20 to 30 seconds on a laptop. Python 3.13 with the versions in `requirements-tested.txt` was used; Python 3.11 with numpy 1.26, pandas 2.2, scipy 1.13 and matplotlib 3.9 gives identical results. The scripts need only numpy, pandas, scipy and matplotlib, and no network access.

`results/paper_numbers_check.csv` should end with every row marked `yes`. A row marked `MISMATCH` means a number in the manuscript no longer matches the code; step 6 then exits with an error and `run_all.py` stops.

## Layout

| Path | Contents |
|---|---|
| `data/raw/` | Input tables: the regulator's figures (verified against its official downloads), the national monthly totals built from its postcode files, and the German annual home-battery figures for the planned Supplementary Information comparison (no calculation in the paper uses them) |
| `data/data_sources.csv`, `data/DATA_SOURCES.md` | Links and notes for every source |
| `data/regulator_files_manifest.csv` | SHA-256 checksum, size, source page and use of each original file downloaded from the regulator |
| `src/` | Analysis steps 0 to 17, run in the order `run_all.py` lists (steps 12 to 14, 16 and 17 run before steps 8 and 6) |
| `results/` | Tables and `numbers_*.json` written by the steps |
| `figures/` | The eight manuscript figures (`fig_1_...` to `fig_8_...`), the net-carbon figure (not in the manuscript) and the exploratory figure |
| `exploratory/` | Western Australia against Germany per head; a further comparison that is not in the manuscript |
| `tests/` | Data checks, helper tests and a full reproduction test |
| `docs/OFFICIAL_MAPPING.md` | Each policy rule and data definition mapped to the official page that states it |
| `docs/ENVIRONMENTAL_OUTCOME.md` | The environmental outcome: net carbon result, payback by size and state, sensitivity, what is assumed |
| `docs/MANUSCRIPT_REVISION.md` | Every change the manuscript needs after the latest analysis, with replacement text |
| `docs/BATTERY_MARKET_AND_SPECS.md` | Which brands lead the market, datasheet specifications and weights, warranty and expected life, recycling arrangements, and what the paper does and does not say about decarbonisation and ASRS |
| `docs/ASSUMPTIONS.md` | Every assumption, with its status (verified, supported, assumed) and its effect |
| `docs/ISSUES.md` | Known problems and open questions, ranked, with fixes |

## Steps

| Step | Script | Reads | Writes |
|---|---|---|---|
| 0 (optional) | `src/00_compare_with_download.py <folder>` | freshly downloaded regulator CSV files | a printed comparison only |
| 1 | `src/01_build_monthly_dataset.py` | `data/raw/qcmr-q3-2026-figure-3-1.csv`, `data/raw/cer_size_bands_transcribed.csv` | `results/australia_home_batteries_monthly.csv` |
| 2 | `src/02_wa_postcodes.py` | `data/raw/cer_wa_postcode_battery_capacity_kWh.csv`, Figure 3.1 file | `results/wa_postcode_summary.csv` |
| 3 | `src/03_size_step_its.py` | step 1 table, `data/raw/qcmr-q3-2026-figure-3-6.csv` | `rebate_certificates.csv`, `its_size_step.csv`, `its_two_step.csv`, `state_ratios.csv`, `paper_monthly_data.csv` |
| 4 | `src/04_extra_capacity_and_waste.py` | step 1 table | `paper_monte_carlo_results.csv` (Table 1 and the timing results), `retirement_scenarios_fixed.csv`, `retirement_curves_12y.csv`, `waste_kt_by_year.csv` |
| 6 | `src/06_check_paper_numbers.py` | `results/numbers_*.json`, the tables from steps 8, 12, 13, 16, 17, 18 and 19, `data/raw/grid_emission_factors_nga.csv` | `results/paper_numbers_check.csv` |
| 7 (optional) | `src/07_derive_postcode_totals.py <folder>` | the two national postcode CSV files from the regulator | `data/raw/cer_national_monthly_from_postcode_files.csv` |
| 8 | `src/08_cross_check_and_sensitivity.py` | step 1 table, the step 7 and step 15 files | `cross_check_postcode_vs_report.csv`, `sensitivity_postcode_snapshot.csv` (manuscript Table 9), `sensitivity_benchmark_range.csv` |
| 9 | `src/09_announcement_effect.py` | step 1 table, the step 7 file | `announcement_effect.csv`, `numbers_09.json` |
| 10 | `src/10_check_against_official_statements.py` | step 1 table, the step 7 file, Figure 3.6 file | `official_benchmarks.csv` |
| 11 | `src/11_battery_specs_and_mass.py` | `data/raw/battery_product_specs.csv` (typed from datasheets), step 1 table | `battery_kg_per_kwh_by_brand.csv`, `mass_sensitivity.csv` |
| 12 | `src/12_net_carbon_outcome.py` | step 1 table, `data/raw/grid_emission_factors_nga.csv`, Table 1 results | `net_carbon_headline.csv`, `net_carbon_by_state.csv`, `net_carbon_by_size.csv`, `net_carbon_breakeven_cycles.csv`, `net_carbon_sensitivity.csv`, `net_carbon_system_footprint.csv` (Table 6, full-system footprint rows), `figures/paper_fig3_net_carbon.png` |
| 13 | `src/13_size_bands_and_lifetime_spread.py` | step 1 table, `results/numbers_03.json` | `size_band_installs_monthly.csv`, `size_band_response_baselines.csv`, `size_band_support_vs_installs.csv`, `lifetime_spread_sensitivity.csv`, `numbers_13.json` (manuscript Tables 3 and 5) |
| 14 | `src/14_paper_figures.py` | the tables from steps 1, 4 and 13 | `figures/fig_1_support_per_kwh.png` to `figures/fig_8_retirement_timing.png`, one file per manuscript figure, 3.5 inches wide |
| 15 (optional) | `src/15_derive_later_postcode_capacity.py <workbook>` | the regulator's capacity workbook as at 30 November 2026 | `data/raw/cer_national_monthly_capacity_later_version.csv` |
| 16 | `src/16_postcode_test.py [<folder>]` | `data/raw/cer_postcode_windows.csv` (built from the two 31 October postcode CSV files when a folder is given) | `results/postcode_test.csv`, `numbers_16.json` (manuscript Table 7) |
| 17 | `src/17_prediction_thresholds.py` | step 1 table | `prediction_thresholds.csv`, `numbers_17.json` (manuscript Table 2) |
| 18 | `src/18_cause_tests.py` | step 1 table, `data/raw/cer_postcode_windows.csv` | `placebo_break_dates.csv`, `postcode_permutation.csv`, `postcode_by_state.csv`, `numbers_18.json` (manuscript Table 8, size results, Limitations) |
| 19 | `src/19_carbon_breakeven.py` | the model of step 12 (read from `src/12_net_carbon_outcome.py`), step 1 table, `data/raw/grid_emission_factors_nga.csv` | `net_carbon_breakeven_footprint.csv`, `net_carbon_breakeven_footprint_half.csv`, `net_carbon_usefulness_threshold.csv`, `numbers_19.json` (manuscript Table 6, last four rows) |
| 20 | `src/20_carbon_published_footprints.py` | the model of step 12 (read from `src/12_net_carbon_outcome.py`), step 1 table, `data/raw/grid_emission_factors_nga.csv` | `net_carbon_published_footprints.csv`, `numbers_20.json` (manuscript Results, carbon; Limitations) |
| 21 | `src/21_field_anchors.py` | step 1 table, `data/raw/field_anchors_published.csv` | `lifetime_field_anchor_scenarios.csv`, `lifetime_field_anchor_mc.csv`, `size_context.csv`, `sunwiz_vs_cer_size.csv`, `numbers_21.json` (manuscript Results, retirement and outside series; Limitations) |
| 22 | `src/22_predictions_2027.py` | step 1 table, step 3 and 13 outputs, `results/prediction_thresholds.csv` | `predictions_2027_support.csv`, `predictions_2027_scenarios.csv`, `predictions_2027_power.csv`, `predictions_2027_signal_classification.csv`, `predictions_2027_band_order.csv`, `numbers_22.json` (manuscript Table 2 text, Decision rule, Results band paragraph, Limitations) |
| 23 | `src/23_test_2027.py` | step 22 numbers, `data/raw/cer_monthly_2027.csv` (when it exists) | `test_2027_demo.csv`, `test_2027_demo_verdicts.csv`, `numbers_23.json`; `test_2027_result.csv` once the real data exist |
| 24 | `src/24_cost_per_tonne.py` | the model of step 12 (read from `src/12_net_carbon_outcome.py`), step 22 numbers, `data/raw/carbon_price_reference.csv`, `data/raw/field_throughput_published.csv` | `public_cost_extra_capacity.csv`, `public_cost_whole_program.csv`, `public_cost_marginal_by_size.csv`, `throughput_anchor_sensitivity.csv`, `numbers_24.json` (manuscript Results, public cost; Table 10) |
| 25 | `src/25_design_frontier.py` | the model of step 12, `results/size_band_support_vs_installs.csv` and `size_band_response_baselines.csv` (step 13), `results/predictions_2027_scenarios.csv` (step 22) | `design_response_function.csv`, `design_response_fit.csv`, `design_downsizing_bounds.csv`, `design_frontier.csv`, `design_frontier_sensitivity.csv`, `design_vs_step22.csv`, `figures/fig_design_frontier.png`, `numbers_25.json` (manuscript Results, RQ4; Table 11; Figure 9) |
| 26 | `src/26_eol_roadmap.py` | the model of step 12, `data/raw/end_of_life_costs_and_arisings_published.csv`, `program_volume_scenarios_published.csv`, `gencost_storage_costs_published.csv` | `eol_roadmap_by_year.csv`, `eol_roadmap_summary.csv`, `eol_roadmap_timing_profiles.csv`, `eol_levy_cases.csv`, `eol_levy_extra_capacity.csv`, `figures/fig_eol_roadmap.png`, `numbers_26.json` (Results, RQ5; Table 12; Figure 10) |
| 27 | `src/27_value_for_money.py` | the model of step 12, `data/raw/gencost_storage_costs_published.csv`, `data/raw/field_throughput_published.csv` | `value_for_money_by_size.csv`, `value_for_money_by_rule.csv`, `value_for_money_cycling_check.csv`, `figures/fig_value_for_money.png`, `numbers_27.json` (Results, RQ6; Table 13; Figure 11) |
| exploratory | `exploratory/wa_vs_germany.py` | `exploratory/inputs_wa_vs_germany.csv` | `results/exploratory_wa_vs_germany_home_batteries.csv`, `figures/exploratory_wa_vs_germany_home_batteries.png` |

Files in `results/` and `figures/` are regenerated each run and can be deleted.

## Settings that matter

- One random seed, 20261217, set in `src/common.py`. Draws: 50,000 for extra capacity, carbon and mass; 10,000 for retirement.
- Carbon intensity: lognormal with median 62 kg CO2e per kWh. Its spread is set from the stated 54 to 69 range as a 90% interval, sigma = log(69/54) / (2 x 1.645). Mass per kWh: uniform from 10.9 to 13.9 kg. Benchmark size without the earlier rules: uniform from 21.9 to 26.0 kWh. Mean life: uniform from 10 to 15 years. Weibull shape: uniform from 3 to 6.
- The monthly table is rounded to 0.1 in the regulator's files. All downstream numbers use the rounded values, so an exact re-derivation from unrounded data would differ in the last digit.
- Installations are not published monthly. They are estimated as capacity divided by average size (January to September 2026: 339,320, against about 340,000 published).

## Data caveats

- **Checked against the official files on 20 December 2026.** The regulator's files were downloaded from its website and compared with every file in `data/raw/` using step 0: all match, including the hand-typed size-band file. The original zip is kept outside the repository (`../official_downloads/`) because the regulator states no reuse licence. `data/regulator_files_manifest.csv` lists the SHA-256 checksum of each original file. Copies of the same files attached to the author's chat on 27 December 2026 are byte-identical to the zip's.
- **The September-quarter report was a snapshot that the regulator later revised.** The later postcode files (current to 31 October 2026) show August 8.6% and September 102% higher in capacity. Average size is unaffected. Fleet totals in the manuscript are about 3.5% low. Step 8 reports the effect (`results/sensitivity_postcode_snapshot.csv`); the headline extra-capacity result moves from 2.38 to 2.39 GWh.
- **All assumptions are listed in [`docs/ASSUMPTIONS.md`](docs/ASSUMPTIONS.md), and [`docs/OFFICIAL_MAPPING.md`](docs/OFFICIAL_MAPPING.md) maps each policy rule and data definition to the government or company page that states it.** Our totals agree with 14 figures stated in the regulator's and the department's own publications (`results/official_benchmarks.csv`).
- The Western Australian postcode file is revised by the regulator. Our copy is current to 31 October 2026 (1,424.5 MWh over 310 postcodes). An older copy gave lower totals, so shares can move on a later download.
- The regulator's pages state no reuse licence. Check its Copyright notice before making `data/raw/` public.
- The German annual figures (`data/raw/germany_home_batteries_annual.csv`), for the German sales comparison planned for the Supplementary Information (not in the paper's tables), were copied by hand from the sources listed in `data/DATA_SOURCES.md`; each was checked against its source on 17 December 2026. No script reads this file. The sources do not say whether the average capacity is usable or nominal.
- Inputs for the exploratory figure are hand-entered. The 2017 to 2020 German values came from a market review that cites a market-research firm; populations and the Western Australian solar series have no recorded source, and none of them is in the manuscript (see `data/DATA_SOURCES.md`). The 65,733 Western Australian program installations (22,793 in 2025 and 42,940 in 2026) are probably derived from the regulator's installations-by-postcode file, but that was not recorded.
- Announced changes from 1 March and 1 April 2027 (11 December 2026, subject to regulations) are not in the analysis.

## Notes on earlier versions

- An early check compared a national 2024 total of 31,305 batteries with a 72,500 figure. The source of the 72,500 was not recorded; the check is in neither the manuscript nor this repository. The 31,305 is the regulator's historical voluntary total and is in `data/raw/`.
- The carbon spread uses sigma = log(69/54) / (2 x 1.645). An earlier step used a different value and was corrected before the numbers in the manuscript were produced.

## Use of AI

The code was drafted and run with the assistance of Claude (Anthropic) and has to be reviewed by the authors before release. Disclose this in the manuscript according to the target journal's policy.
