# Known problems and open questions

Status as of 27 December 2026 (see the section at the end for what changed since 20 December). Updated after checking our data against the regulator's official downloads (see `docs/ASSUMPTIONS.md`). Problems are grouped by kind and ranked inside each group.

**Severity**
- **Critical:** must be fixed before submission to any journal.
- **Major:** a reviewer will very likely raise it. Fix it, or state it clearly as a limitation.
- **Minor:** worth fixing or noting, but it won't decide the outcome.

**Effort**
- **S:** hours.
- **M:** days.
- **L:** weeks, or needs new data or a new collaborator.

The code itself is in good order. All 81 numbers in the manuscript reproduce from a clean copy, and the tests pass (`python -m unittest discover -s tests`). Most of the problems below are about the data and the science, not the code.

---

## A. Data problems

| # | Problem | Why it matters | Severity | Fix | Effort |
|---|---|---|---|---|---|
| A1 | ~~The regulator files were read through a web reader, not downloaded.~~ **RESOLVED 20 Dec 2026.** The official files were downloaded from the regulator's website. Figures 3.1 and 3.6 and the historical file match our copies exactly, and the postcode capacity file matches (310 WA postcodes, 1,424.5 MWh). | – | Resolved | Keep the original zip (`../official_downloads/`) with the submission materials. | – |
| A2 | ~~Figure 3.2 was typed in by hand.~~ **RESOLVED 20 Dec 2026.** All five columns match the official download in every one of the 15 months. | – | Resolved | None. | – |
| A3 | **Units and definitions were inferred.** Now mostly supported: the postcode capacity file is labelled *usable capacity in kWh* and agrees with Figure 3.1 within 0.3% to March 2026, and capacity ÷ installations reproduces the published average size to within 0.2 kWh in every month. Still not stated by the regulator: the unit of Figure 3.1 itself. | A residual risk on mass and carbon per kWh (usable vs nominal). | Minor | Say in Methods that usable kWh is used (supported by the postcode file). | S |
| A4 | **Monthly installation counts are not in the report.** We estimate them as capacity ÷ average size. **Checked 20 Dec 2026:** the official postcode files give real counts, and our estimate is within 0.7% for December to April (the months behind the extra-capacity result). It is worse later (7.5% in August, 50% in September) only because the report's late months were incomplete (A5). | The extra-capacity result moves from 2.38 to 2.39 GWh with the real counts. | Minor | Use the real counts (step 7 file) in the final version. | S |
| A5 | **The report's last months were incomplete, and the later files show it.** August capacity was understated by 8.6% and **September by 102%** (385 MWh in the report, 779 MWh later). October is also incomplete in the later files. | Fleet total and peak waste are about 3.5% too low in the manuscript (about 6% if October is added). Size results are unaffected (26.0 vs 26.2 kWh in September). | Major | Rerun on the final data. The manuscript should say the totals use the report's September snapshot. `results/sensitivity_postcode_snapshot.csv`. | S |
| A6 | **The data series is very short:** 15 months, only 5 after the change. | This is the biggest statistical weakness (see B1–B3). | Major | Add the December 2026 quarter (Oct–Dec), then March 2027. | S per update |
| A7 | **The data is rounded to 0.1** in the published files. | It only affects the last digit, and is already stated in the README. | Minor | None needed. | – |
| A8 | **The WA postcode file is a later snapshot (31 Oct 2026, 1,424.5 MWh)** than the state series (Sept 2026, 1,323 MWh), and the regulator revises it. | The shares could move on a fresh download, and the two WA totals don't line up. | Minor | Download both on the same day and quote the date. Explain the gap in Methods. | S |
| A9 | **"Metro Perth" is defined as postcodes 6000–6199.** This is a rough rule, not an official boundary. | The 86% metro share depends on it. | Minor | Use the ABS Greater Capital City boundary (postcode-to-GCCSA concordance). | S |
| A10 | **WA voluntary data before July 2025 is undercounted.** It only covers batteries installed with solar, and nationally captured about 43% of the market estimate in 2024. | The "10-year WA history" overstates the jump. It is only in the exploratory figure, not the manuscript. | Minor (exploratory) | Keep it out of the paper, or show it with a clear undercount warning. | – |
| A11 | **The German figures are rough industry estimates.** Sources change in 2023 (RWTH to BSW-Solar), they may include balcony batteries, and they don't say whether size is usable or nominal. | They can't be compared one-to-one with Australian usable kWh. | Major (if Germany stays in the paper) | Use the Marktstammdatenregister (MaStR) bulk download instead. | M |
| A12 | **The German 2022 value differs:** 214,000 in the German annual figures file (BSW) and 220,000 in the exploratory file (RWTH). | It looks inconsistent to a careful reader once the Supplementary Information comparison is written. | Minor | Pick one source and use it everywhere. | S |
| A13 | **Some inputs have no recorded source:** populations (3.0 M, 83.5 M), the WA new-solar column and the German 2017–2020 values. The 65,733 WA program installations are now **verified** against the official installations file (22,793 + 42,940). | Exploratory only, but can't be published as they are. | Minor | Source the rest (ABS, Destatis) or drop them. | S |
| A14 | **Data reuse.** The regulator's copyright page says most website content is licensed **CC BY 4.0** unless marked otherwise. It doesn't name data files, and the data pages show no separate terms. | Probably allowed with attribution, but not certain. | Minor | Add the attribution line (done in the README). Ask the regulator to confirm in one email. | S |
| A15 | **Policy rules.** Verified against government pages on 20 Dec 2026: the tiers (100/60/15%), the 50 kWh cap, usable capacity, factor 8.4 for Jan–Apr 2026 and 6.8 from May 2026 (`docs/OFFICIAL_MAPPING.md`). **The 2025 factor of 9.3 was not on any CER or DCCEEW page, but the Explanatory Statement to the 2026 regulations (F2026L00093) states it (checked 27 Dec 2026, read through a summary).** Still to read: the regulation's own table, subregulation 20(7). | 9.3 feeds Figure 1a and two manuscript numbers (flat January cut −9.7%; proportional May effect 6.6 kWh). | Minor | Read the factor table in the current compilation of the Renewable Energy (Electricity) Regulations 2001. | S |
| A16 | **Scope is wider than "home".** The program and the data include households, businesses and community organisations. Commercial properties were 1.4–3.2% of installations in the months the report cites, and they responded more strongly to the change. | Our title and text say "home batteries". | Major | Say "small-scale batteries (households and small businesses)". Optionally download Figure 3.3 (residential vs commercial) and rerun on residential only. | S |
| A17 | **Data will keep being revised until about September 2027** (12-month creation period). Our September 2026 snapshot is a point in time. | Totals can still rise by several percent. | Major | State the snapshot date in the paper. Rerun after the December 2026 and later reports and freeze one version for submission. | S per update |

## B. Model and statistics problems

| # | Problem | Why it matters | Severity | Fix | Effort |
|---|---|---|---|---|---|
| B1 | **Announcement effect (re-framed).** The department first announced the change on **15 December 2025**, the regulator published the tiers on **17 February 2026**, and it took effect on 1 May. We treat what buyers did in between as a *consumer mindset shift caused by the regulation*, in two parts: a pull-forward of purchases before the deadline, and re-sizing to the new tier edges afterwards (`docs/ASSUMPTIONS.md`, C1–C5). Checked with `src/09_announcement_effect.py` using both dates (step −17.8 kWh with the February date, −18.7 kWh with the December date): the earlier worry that pre-deadline purchasing steepened the trend and **overstated** the step is **not supported**. February–April sizes sit at or below the pre-announcement trend, and the step against that trend is −17.8 kWh (−22.5 to −13.1), larger than the manuscript's −15.7. Pre-deadline purchasing shows up in volume (March and April are 25% of all installations; April is 2.3 times the October–January average). | This is now a result to report, not a flaw. | Reframed | Add a short paragraph and the new numbers to the manuscript. Remaining caveat: motives aren't observed, so say "is consistent with", and part of April may be seasonal. | S |
| B2 | **The counterfactual trend can't run forever.** The pre-trend is +2 kWh per month, which would reach 40+ kWh within months. | The size of the "step" depends on how far the line is pushed. | Major | Present the step against the April level and against the trend, as a range. Also show a model with a flattening (log) trend. | S |
| B3 | **The inference is weak with 15 points.** Newey-West errors with 2 lags and Durbin-Watson tests are unreliable at this sample size. | The confidence intervals are probably too narrow. | Major | Add a permutation or placebo test (move the break date to every other month), or a wild bootstrap. Report the placebo distribution. | S–M |
| B4 | **There is no control group.** Every Australian state got the same change on the same day, so nothing separates the rebate effect from other things happening at the same time: falling battery prices, supply limits in April, state top-up schemes and seasons. | This is the main scientific threat to "rebate design caused the size change". | Critical | (a) Use state-level panels with different state top-ups (for example WA, NSW VPP) as partial controls. (b) Use non-rebated or commercial battery sizes as a comparison. (c) Price data. Otherwise soften the wording to "associated with". | M–L |
| B5 | **The January 2026 comparison is confounded with summer holidays.** Installations fell 37% from December to January. | The "small January step versus large May step" comparison may reflect seasons, not policy design. | Major | You can't fix this with one year of data, so state it. Recheck in January 2027. | S |
| B6 | **No seasonality is modelled.** | Same as B5. Fifteen months can't estimate seasonality. | Minor | State as a limitation. Use the 2014–2025 voluntary data for seasonal patterns, with care. | S |
| B7 | **Composition change.** Retrofit buyers fell from 54.7% (April) to 43.2% (May). Smaller batteries could partly reflect *different buyers*, not changed choices. | Part of the "step" may be a shift in who buys, not a behaviour change. | Major | Decompose: size within retrofit vs new-solar buyers, if the regulator can supply it. Otherwise give a bound. | M |
| B8 | **The extra-capacity counterfactual keeps the number of installations fixed.** It assumes everyone who bought December–April would still have bought, just smaller. | Without the generous tiers some wouldn't have bought at all, so extra waste may be *larger*. Others would have bought later, which affects timing. | Major | Add a scenario where some buyers don't buy, and a scenario where they buy later. | S |
| B9 | **The benchmark size uses after-May sizes (21.9–26.0 kWh),** which are still subsidised and still rising. | This choice drives most of the 1.9–2.9 GWh range. | Major | Add other benchmarks: pre-program size (about 17.5 kWh), international averages (Germany about 8–9 kWh), installer quotes. | S |
| B10 | **The carbon footprint is cell-level only** (62 kg CO2e/kWh, Peiseler 2024). Packs, battery management, enclosures and inverters are left out. | Embodied carbon is probably underestimated, perhaps by a third or more. | Major | Add a pack-level factor from LCA literature (for example Ecoinvent or published home ESS LCAs), and state the system boundary. | S |
| B11 | **Mass per kWh comes from a single manufacturer's datasheet** (Sungrow, 10.9–13.9 kg/kWh). **Partly checked 20 Dec 2026:** Fox ESS 8.5–9.0, GoodWe 14.9–17.6, Sigenergy about 9.0–10.6 (retailer weights); fleet mass plausibly 130–265 kt, so Table 1's interval is too narrow (`results/mass_sensitivity.csv`). Brand shares are still unknown. | It may not represent the Australian market mix (Tesla, BYD, Sigenergy and others). | Major | Sample datasheets for the top 10 brands on the regulator's approved list and weight them by market share if available. | M |
| B12 | **Battery life is assumed (uniform 10–15 years, Weibull shape 3–6)** with no Australian evidence. The 10-year lower bound equals the warranty on the leading brands; no early-failure tail is modelled. | It sets the 2038 peak year and the waste curve. | Major | Use warranty terms, field-failure studies, or German MaStR shutdown dates (the strongest option). | M–L |
| B13 | **Retirement is treated as waste.** There is no second life, reuse, export, warranty replacement, early failure (for example fires or recalls) or stockpiling. | "Waste" is really "end of first life". Reviewers in circular economy will notice straight away. | Major | Rename it end-of-first-life, or add reuse and export shares as scenarios. | S |
| B14 | **Chemistry isn't modelled** (LFP vs NMC). | Recycling value, mass and carbon differ by chemistry. It matters for the recycling story. | Minor | Add chemistry shares from the approved-product list or industry reports, as a scenario. | M |
| B15 | **The Monte Carlo includes only parameter uncertainty.** Regression and data uncertainty are left out. | The ranges in Table 1 are too narrow. | Minor | Draw the step from its sampling distribution as well, or state it. | S |
| B16 | **Table 1 peak (23 kt/yr) vs Figure 2b median curve (~20 kt/yr).** Both are correct: one is the median of each draw's peak, the other the median of each year. | It looks like an error. | Minor | Explain it in one sentence in the Figure 2 caption. | S |

## C. Scientific framing and novelty problems

| # | Problem | Severity | Fix | Effort |
|---|---|---|---|---|
| C1 | **The data is public and small**, so the novelty must come from the question and the linkage, not the data. A Nature-family journal will expect a causal design, a global angle and new data. | Critical for Nature, fine for a field journal | Target *Resources, Conservation & Recycling* or *Journal of Cleaner Production* first. Add MaStR lifetimes and a multi-country design for Nature Sustainability / Nature Communications. | – |
| C2 | **The causal language is stronger than the design.** With no control group (B4), "rebate design shapes..." overstates. | Major | Use "is linked to" / "coincides with" (the current title already does), and keep the same tone in the abstract and discussion. | S |
| C3 | **The literature review isn't complete.** The search for "subsidy design → battery waste" papers was short. | Major | Do a systematic search (Scopus/Web of Science) on battery subsidy design, EV battery waste forecasts and home ESS end-of-life. | M |
| C4 | ~~Three references were only seen as summaries (Azimi 2026, Fares 2017, Salim 2020).~~ **RESOLVED 27 Dec 2026 in the manuscript.** Azimi and Mohammad Zadeh 2026 was replaced by Wang et al. 2025, read in full from PubMed Central; Fares and Webber 2017 and Salim 2020 were removed because no full text could be reached. | Major | None left for these three. | – |
| C5 | **The Germany comparison is descriptive only.** It doesn't test anything. | Minor | Either make it a real analysis (MaStR lifetimes and size response to the 2023 VAT cut) or move it to the Supplementary information. | M–L |
| C6 | **The policy relevance rests on the announced 2027 changes** (25 kWh limit, 1 Apr 2027), which are still "subject to regulations". | Minor | Write it as a testable prediction (pre-register it, for example on OSF) and update it when the rules are made. | S |
| C7 | **There is no recycling-capacity side.** The paper says when the waste arrives, but not whether Australia can handle it. | Minor | Add current recycler capacity (Geoscience Australia facility map, industry reports) for one-line context. | S–M |

## D. Code and reproducibility

| # | Problem | Severity | Fix | Effort |
|---|---|---|---|---|
| D1 | **No licence chosen.** | Critical (before making it public) | Choose one (for example MIT for code, CC BY 4.0 for derived data) and add `LICENSE`. | S |
| D2 | **The repository is public on GitHub (one commit, "first commit"), but has no archive DOI.** | Critical (before submission) | Archive a release on Zenodo and put the DOI in the manuscript. The author has to do this: the DOI exists only once the archive is made. | S |
| D3 | **Author names, citation and repository URL are placeholders** in the README and manuscript. | Major | Fill them in after co-authors agree. Add `CITATION.cff`. | S |
| D4 | **Package versions aren't pinned in `requirements.txt`.** The tested versions are listed separately. It was tested on Python 3.13 and on 3.11 (numpy 1.26, pandas 2.2). | Minor | Fine for now. Optionally add a lock file. | S |
| D5 | **The figures use the default font**, which differs slightly from the figures in the manuscript draft. | Minor | Set the journal font in `src/style.py` before final figures. | S |
| D6 | **Steps are numbered scripts, not a package.** This is fine for a paper repository. Don't rename them, because the README and manuscript refer to them. | – | None. | – |

## E. Ethics, authorship and governance

| # | Problem | Severity | Fix |
|---|---|---|---|
| E1 | **Dr Zaman hasn't agreed to co-author** and hasn't contributed yet. | Critical | Contact him with the draft. Agree on roles (CRediT statement). |
| E2 | **Employer clearance (TCS)** for outside publication isn't confirmed. Competing interests aren't confirmed either. | Critical | Get written clearance and complete the competing interests statement. |
| E3 | **AI-assisted analysis and writing.** The code and text were drafted with Claude. | Major | Both authors must review all code and text. Disclose according to the journal's AI policy (already drafted). |
| E4 | **The data licence** (see A14). | Major | Check before making the repository public. |

---

## F. Environmental outcome (added 20 Dec 2026, step 12)

| # | Problem | Why it matters | Severity | Fix | Effort |
|---|---|---|---|---|---|
| F1 | **Battery throughput by size is assumed.** | It decides whether the extra capacity repays its carbon (return 0.04 to 5 in the system view across the sensitivity range). | Critical | Obtain smart-meter or AEMO throughput by battery size; replace S*, phi and c. | M |
| F2 | **Annual-average grid factors are used, not marginal or hourly ones.** | The benefit of shifting depends on the evening-to-midday gap, which averages hide. | Major | Use AEMO hourly dispatch emission intensity by state. | M |
| F3 | ~~State grid factors are from a third-party transcription.~~ **RESOLVED 27 Dec 2026.** The seven state factors and the national factor in `data/raw/grid_emission_factors_nga.csv` were checked against Table 1 of the department's NGA Factors 2026 workbook. | – | Step 6 now checks the printed values against this file. | – |
| F4 | **Manufacturing carbon is cells only.** | Pack and enclosure at +30% to +60% cut returns by 20 to 40%. | Major | Pack-level life-cycle inventory for the leading brands. | M-L |
| F5 | **No end-of-life burden or credit.** | Recycling and reuse affect the net result and the circularity story. | Major | Add recycling and reuse scenarios (needs recovery data). | M |
| F6 | **Same size mix in all states.** | State sizes are not published. | Minor | Use the postcode files for state-level size. | M |

## Suggested order of work

1. **This week (S):** A1, A2, A3, A15, A14, D1, D2, E1, E2.
2. **Before a field-journal submission:** B1, B2, B3, B8, B9, B10, B13, B16, C2, C3, C4. Update with the December quarter data (A6).
3. **For a Nature-family attempt:** B4 (control design), B12 + A11 + C5 (German MaStR lifetimes), B11, B7, C7.

---

## Changes on 27 December 2026

- Added step 13 (installations by size band, and how the timing result depends on the spread of battery lifetimes: manuscript Tables 3 and 5) and step 14 (the manuscript's eight single-column figures). The old two-figure script (`05_figures.py`) and its multi-panel figures are gone.
- Step 6 then checked 206 values instead of 81 (373 after the second round below): every table, the size-band, lifetime-spread and operational-carbon results, the draw counts and seed, and the grid factors. It stops the run on any mismatch. The manuscript's wording was also updated: "pre-deadline purchasing" replaces "rush", and the numbers follow the manuscript's rounding rule (two decimals for energy, carbon and mass; one for percentages and sizes).
- Fixed in the manuscript: the extra capacity's carbon return in the system view is 0.655, which rounds to 0.66, not 0.65 as the first draft printed.
- `data/regulator_files_manifest.csv` records the SHA-256 checksum of each original regulator file. Copies of the same files attached on 27 December 2026 are byte-identical.
- Still open in this repository: the licence (D1), the author names and citation (D3), the archive DOI (D2), the throughput data behind the carbon result (F1), and the items that need new data (B4, B7, B12).

## Changes on 27 December 2026, second round (response to the simulated review)

- **Postcode test run (step 16).** The test specified in the manuscript was run on the regulator's postcode files current to 31 October 2026: 2,501 postcodes, 990 with at least 20 installations in every window, seven states (the Northern Territory has one qualifying postcode and is dropped, a rule added after the first run). The policy slope is -0.087 per 10 kWh (95% CI -0.122 to -0.052) and the difference from the placebo is -0.125 (-0.208 to -0.042) under cluster-robust inference (p = 0.01), but the wild cluster bootstrap p is 0.16, and an exploratory variant that takes the regressor from the first window of each pair gives no difference (-0.003). **Partial support only.** It addresses part of B3 and B4 (no control group) but does not remove them. Results: `results/postcode_test.csv`.
- **Later data versions (steps 8 and 15).** The 30 November 2026 capacity workbook (capacity only) and the 31 October postcode files raise the program total by 4.4% and 3.5%, the extra capacity by 1.6% and 0.4%, and leave the peak year at 2038 (A5, A17; manuscript Table 9). The benchmark without September gives 2.45 GWh (2.01-2.88) (B9 in part).
- **Full-system footprint (step 12).** At 210 kg CO2e per kWh (Fett et al. 2023) the extra capacity returns 0.90 times its manufacturing carbon in the household view and 0.19 times in the system view, against 3.1 and 0.66 at the cell-level 62 kg. **The carbon conclusion changes:** it holds at the cell-level footprint only (B10, F4).
- **Prediction thresholds (step 17).** The reference values for P1 to P4 are derived from the series, and a prediction counts as met only if the observed value lies beyond the whole range of the reference months. P1 becomes "above 4.0", P2 "below 24.8 kWh", P3 "below 29.2%", P4 "within 25%" (the old 15% band was broken by August 2026 itself).
- Step 6 now checks 373 values (see `results/paper_numbers_check.csv`), including every cell of Tables 6 to 8.
- `data/regulator_files_manifest.csv` has a row for the 30 November capacity workbook. It is the only copy, so the byte-identity column reads "not applicable"; the download date was not recorded.
- Still open: the archive DOI (D2), the licence (D1), the registration address for the predictions, author details (D3, E1, E2), and the throughput data behind the carbon result (F1).

## Changes on 30 December 2026 (response to the four weaknesses named in the summary assessment)

- **Cause is not proven (step 18).** It cannot be fixed with these data, because every state changed on the same day and no comparison group exists. Three exploratory checks were added and reported as they came out. (1) With the break placed in each month from October 2025 to July 2026, May 2026 gives by far the largest step in average size (-17.0 kWh, t = -17.1; June -10.9, April -8.9). This describes the series and cannot separate the tiers from another change on 1 May. (2) A permutation test within states puts the main postcode difference (-0.125) beyond all 19,999 shuffles, but with fixed effects for each state and two-digit postcode block it falls to -0.028 (p = 0.14), so the association holds between areas and not among neighbouring postcodes. (3) By state, four of seven slopes are negative (sign test p = 1.0); New South Wales and Victoria carry most of the pooled slope. The wild-bootstrap p of 0.16 stays the headline. The real test is the pre-specified March and April 2027 comparison (Table 2).
- **The carbon answer flips (step 19).** It cannot be removed, because the footprint is not observed. It is now a rule: for the extra capacity, half of the draws repay at about 190 kg CO2e per kWh in the household view and 41 kg in the system view (fleet: 570 and 160), against 62 kg for cells and 210 +/- 31 kg for the full system. At 210 kg the system view needs phi of 0.64, more than twice the assumed top of 0.3. The existing statement that the extra capacity would return "negligible" carbon with no use above the usable size was replaced by the computed values (0.41 and 0.11 times at 62 kg).
- **The waste is modelled, not observed.** Not fixable now: no retirement data exist for these batteries, and no public German register data on retired home batteries were found. The manuscript now cites the rooftop-solar precedent (Tan et al. 2022; Salim et al. 2023), says plainly that it is small, not peer reviewed in one case, and not about batteries, and calls the waste a scenario. Both were read through a summary and need checking against the texts.
- **The timing result and arithmetic.** Reframed, not removed: the manuscript now says the quantity result follows by construction, and names the three results that are not arithmetic (the size response, how little timing matters, and the lifetime spread below which it would matter).
- The manuscript's Table 8 is now the further postcode checks, and the data-version comparison is Table 9. Step 6 now checks 461 values (88 added).
- Still open: the archive DOI (D2), the licence (D1), author details (D3, E1, E2), the throughput data behind the carbon result (F1), the control group (B4) and observed lifetimes (B12, A11).

## Changes on 30 December 2026, second round (the three gaps named for a Nature-level paper)

- **A credible cause. Not closed.** No comparison group exists, because every state changed on the same day, and the data that could give one were not reachable from the analysis environment (the German market register, Battery-Charts and Energy-Charts were refused by its network rules). Added, as context and not as a control: German average sizes (Australia 2.6 to 4.4 times the German 2025 average around the tiers) and a second Australian source (SunWiz, as reported in the press), which shows the same fall one month later (44 to 26.2 kWh against 36.8 to 21.9 in the regulator's series). State top-up schemes are absorbed by the state-by-period effects and give no untreated group. The real test remains the pre-specified March and April 2027 changes; `docs/PREREGISTRATION.md` is a draft of what to register before those data appear.
- **An observed outcome. Not closed.** No retirement data exist for these batteries, and the German register's decommissioning records were not reachable. Narrowed: a scenario with lives at the early end of the field evidence (Figgener et al. 2024: 2-3 points of capacity loss a year) moves the median peak from 2038 to 2034 and raises it by 48% (step 21). It is a bound, because reaching 80% of capacity is not retirement and the systems were monitored for up to eight years.
- **A result that does not flip. Reframed, not removed (step 20).** Published footprints run from 58 to 226 kg CO2e per kWh. The system-view result (the extra capacity is not repaid in most draws) holds at all of them, because its break-even of 41 kg is below the lowest. The household result depends on the accounting boundary (cells only, or the whole system), because its break-even of 190 kg lies between the two groups. No footprint for the extra capacity alone, and no measured throughput by battery size, was found.
- **Checks.** Step 6 now checks 515 values (54 added). DOIs of Degen et al. 2025 (10.1111/jiec.13594), Figgener et al. 2024 and Jasper et al. 2022 resolve to the intended papers; the first and third were read through summaries and the second through its abstract and press reports. The pv magazine titles were taken from their web addresses, and the journal page of Figgener et al. 2024 could not be opened.
- Still open: the archive DOI (D2), the licence (D1), author details (D3, E1, E2), the registration address for the predictions, the exact access dates, measured throughput by size (F1), the control group (B4) and observed lifetimes (B12, A11).

