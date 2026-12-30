# Assumptions

Every assumption the analysis rests on, in one place. For each one: what we assume, why, whether it has been checked, and how much it matters.

See also [`OFFICIAL_MAPPING.md`](OFFICIAL_MAPPING.md), which maps each rule and definition to the government or company page that states it.

**Status codes**
- **Verified:** checked against an official source (the regulator's files downloaded on 20 December 2026, or its web pages read the same day).
- **Supported:** consistent with the evidence but not stated by the source.
- **Assumed:** our own choice or an outside value. No direct check yet.

Code locations are given as `file:step`. The numbers quoted here come from `results/` after running `python run_all.py`.

---

## 1. Data definitions

| # | Assumption | Status | Evidence and effect |
|---|---|---|---|
| D1 | Figure 3.1 holds **cumulative usable capacity of approved installations by state and installation date, in MWh**. The file states no unit. | Verified | The report's own description matches ("cumulative installed capacity of approved small-scale battery installations by state… and installation date") and gives totals in GWh. The postcode file is labelled "usable capacity in kWh" and agrees within 0.3% to March 2026. |
| D2 | **Average size** in Figure 3.2 is mean usable kWh per installation. | Verified | The report says "average usable battery capacity reached 36 kWh in April" and 22 kWh in May. Capacity ÷ installations from the postcode files reproduces the published average to within 0.2 kWh in every month. |
| D3 | **Monthly installations = capacity ÷ average size** (the report publishes no monthly counts). | Verified for Dec–Apr | The official counts show our estimate is within 0.7% for December to April, the months used in the extra-capacity result. It drifts later (1.1% in May, 7.5% in August, 50% in September) because the report's latest months were incomplete (D4). |
| D4 | The September-quarter report is a **snapshot that was later revised**. | Verified | The later postcode files (current to 31 October 2026) raise capacity by 8.6% for August and by **102% for September** (385 MWh in the report, 779 MWh later). Earlier months move by less than 1%. Average **size** hardly moves (26.0 against 26.2 kWh), so the size results are safe. The totals are not (see 6). |
| D5 | The 15-month series covers **every approved** battery in the program, in every state. It includes **small commercial batteries** (1.4–3.2% of installations in the months the report cites) as well as households. | Verified | 15.29 GWh against 15.3 GWh published. The program covers "households, businesses and community organisations" (DCCEEW). We therefore call them small-scale batteries, not home batteries. |
| D6 | **Western Australia = the 310 postcodes** in the regulator's WA file. | Verified | All 310 appear in the installations file. They hold 22,793 installations in July–December 2025 and 42,940 in January–October 2026, a total of 65,733. |
| D7 | **Metro Perth = postcodes 6000 to 6199.** | Assumed | A rough rule, not an official boundary. It drives the "86% metro" figure only. |
| D8 | German figures (for the Supplementary Information comparison, not a table in the paper) are **new home batteries per year from industry estimates**. | Assumed | Sources change in 2023 and don't say whether size is usable or nominal. Not used in any calculation. |

## 2. Policy rules

| # | Assumption | Status | Evidence and effect |
|---|---|---|---|
| P1 | The new tiers apply **from 1 May 2026**: certificate factor at 100% up to 14 kWh, 60% from 14 to 28 kWh, 15% from 28 to 50 kWh, borders inclusive. | Verified | DCCEEW and CER pages and the regulator's notice of 17 February 2026, all read on 20 December 2026. A 14 kWh battery sits in the lower band. |
| P2 | Certificate factors per kWh: **8.4** (January–April 2026) and **6.8** (from May 2026) are **verified**. **9.3** (July–December 2025) is stated in the Explanatory Statement to the 2026 regulations (F2026L00093, page 2 and page 5), read on 27 Dec 2026. | Verified (secondary check pending) | CER solar batteries page for 8.4 and 6.8; the 2026 Explanatory Statement for all three. It was read through a summary, so check the table in subregulation 20(7) of the Renewable Energy (Electricity) Regulations 2001 before submission. The 9.3 value only affects Figure 1a, the "flat January cut" (−9.7%) and the "proportional" May effect (6.6 kWh). |
| P3 | **No certificates above 50 kWh.** Batteries up to 100 kWh are eligible but only the first 50 kWh counts. | Verified | DCCEEW and CER: "STCs will only be provided for the first 50 kWh of usable capacity". About 0.4–6% of installations are in the 50–100 kWh band. |
| P4 | There were **two announcements**: the department said on **15 December 2025** that adjustments would start on 1 May 2026, and the regulator published the tiers on **17 February 2026**. The January 2026 factor cut started on 1 January 2026. | Verified | DCCEEW news (15 Dec 2025), CER notice, and the CER report ("the January 2026 reduction in the STC factor"). Step 9 now uses both dates. |
| P5 | The stated aims are that "the discount is encouraging households to get the **right-sized battery** for their needs" and that "the program remains sustainable", keeping the discount at **about 30%** as costs fall. | Verified | DCCEEW news (15 Dec 2025) and CER notice. A smaller average size is therefore the policy's **intended** outcome. Part of the change is also cost alignment, which we can't separate from falling prices (`docs/ISSUES.md`, B4). |
| P6 | **The policy clock is the installation date.** | Verified | "The discount… is determined by the STC Factor on the date the battery is installed" (DCCEEW). Our monthly data is also by installation date. |

## 3. How we read consumer behaviour

| # | Assumption | Status | Evidence and effect |
|---|---|---|---|
| C1 | The change in the rules is a **shift in consumer mindset, in two parts**: (a) between the announcement and the deadline, buyers *pulled purchases forward* to lock in the old rules, and (b) after the deadline, buyers *re-sized* to the new tier edges. | Supported | Both parts are visible in the data (next two rows). Motives are not observed, so this is an interpretation. |
| C2 | Anticipation (a) is **part of the policy's effect**, not noise to be removed. | Assumed | It is a deliberate framing choice. The regulation caused it. |
| C3 | Evidence for (a): **volume, not size.** The regulator says the same: "consumers and installers seek to complete installations before incentives are reduced" and "consumers installed more batteries ahead of the January 2026 reduction". March and April hold **25.3%** of all installations in the 15 months. April alone holds 15.5%, **2.3 times** the October–January monthly average. Average size in February–April did **not** rise above the trend from before the announcement: gaps of −2.1, −1.8 and −0.7 kWh, all with intervals that include zero. | Verified | `results/announcement_effect.csv`. The pre-announcement trend (July–January) is +2.2 kWh a month. |
| C4 | Evidence for (b): batteries of **28 kWh or less** went from **25.4%** of installations in April to **80.2%** in May. | Verified | Figure 3.2 (checked against the download). |
| C5 | The size step against the pre-announcement trend is **−17.8 kWh** (95% interval −22.5 to −13.1) using the 17 February date, and **−18.7 kWh** (−20.9 to −16.5) using the 15 December 2025 date (only five months to fit, so treat the interval with care). The manuscript's −15.7 kWh (−17.4 to −14.0) lies inside the first range. | Verified | Same file. The earlier worry that pre-deadline purchasing steepened the trend and overstated the step is **not supported**: if anything the manuscript's step is slightly conservative. The wider interval is honest, because only seven months are available before the announcement. |

## 4. Statistical model (steps 3 and 9)

| # | Assumption | Status | Effect |
|---|---|---|---|
| M0 | **Pre-trend months.** We fit July 2025 to January 2026 (before 17 Feb) and, as a check, July to November 2025 (before 15 Dec). | Assumed | December 2025 sits above the earlier trend (+1.4 kWh), consistent with pre-deadline purchasing before the 1 January cut. January to April are below it under both fits. |
| M1 | **Linear trend in average size** before and after 1 May 2026, with a level step at the break. | Assumed | The "step" depends on how far the pre-trend is extended (B2 in the problems list). |
| M2 | **No seasonality.** | Assumed | 15 months can't estimate it. The January comparison is exposed to it (B5). |
| M3 | Standard errors: **Newey-West, 2 lags, t distribution.** | Assumed | Likely too narrow with 15 points. A placebo test is the planned check (B3). |
| M4 | **The same linear structure fits the share above 28 kWh.** | Assumed | A share can't pass 100%; it is far from that boundary here. |

## 5. Extra capacity, carbon, mass and retirement (step 4)

| # | Assumption | Value | Status | Effect |
|---|---|---|---|---|
| W1 | The **number of installations is held fixed** in the counterfactual: the same buyers would have bought, only smaller batteries. | – | Assumed | Probably **understates** extra waste if some would not have bought at all (B8). |
| W2 | **Benchmark size without the old rules** | Uniform 21.9 to 26.0 kWh (the lowest and highest monthly average from May to September 2026) | Assumed | Drives most of the 1.9–2.9 GWh range. Post-May sizes are still subsidised and still rising (B9). |
| W3 | **Window for "extra"** | December 2025 to April 2026 | Assumed | An authors' judgment call. The window is the five months before the change. |
| W4 | **Embodied carbon** | Lognormal, median 62 kg CO2e/kWh, 90% interval 54–69 | Assumed (Peiseler et al. 2024) | Cell level only. Packs, electronics and enclosures are left out, so total embodied carbon is understated (B10). |
| W5 | **Battery mass** | Uniform 10.9–13.9 kg/kWh | Verified for one product (Sungrow SBR datasheet: 10.90 to 13.91 kg per usable kWh) | The top value is the 6.4 kWh stack with an empty module; full stacks run 10.9–11.9. One brand, LFP only. **Other leading brands fall outside this range** (read from datasheets on 20 Dec 2026): Fox ESS EQ4800 8.5–9.0, GoodWe Lynx Home F 14.9–17.6, Sigenergy about 9.0–10.6 (retailer weights). Fleet mass is then roughly 130–265 kt rather than 168–211 kt; see `results/mass_sensitivity.csv` and `docs/BATTERY_MARKET_AND_SPECS.md` (B11). |
| W6 | **Mean life** | Uniform 10–15 years | Assumed | No Australian evidence yet. The lower bound equals the 10-year warranty on the leading products (Tesla, Sigenergy, GoodWe, Fox ESS; Tesla guarantees 70% of 13.5 kWh at 10 years). No early-failure tail is modelled. German shutdown dates could replace it (B12). |
| W7 | **Retirement shape** | Weibull, shape uniform 3–6 | Assumed | Controls how sharp the peak is. |
| W8 | **Cohorts** install at the **middle of each month.** | – | Assumed | Shifts timing by under a month. |
| W9 | **Fleet = batteries installed by September 2026.** No installations after that. | – | Assumed | Understates future waste. The later data raises the fleet by 3.5% (section 6). |
| W10 | **Retirement means waste.** No reuse, second life, export or warranty swaps. | – | Assumed | Better read as "end of first life" (B13). |
| W11 | **No degradation or chemistry mix.** One mass and one carbon figure for all batteries. | – | Assumed | LFP and NMC differ (B14). |
| W12 | **Monte Carlo covers parameter uncertainty only.** | Seed 20261217, 50,000 and 10,000 draws | Assumed | Regression and data uncertainty aren't included (B15). |

## 6. How much do the data revisions matter?

Steps 8 and 15 rerun the Monte Carlo with the regulator's later numbers (`results/sensitivity_postcode_snapshot.csv`; manuscript Table 9). Medians:

| Version | Fleet (GWh) | Extra capacity (GWh) | Extra mass (kt) | Fleet mass (kt) | Peak waste (kt/yr) | Peak year (95% range) |
|---|---|---|---|---|---|---|
| Report, as used in the manuscript (15 months to September 2026) | 15.29 | 2.38 | 29.4 | 189.6 | 23.16 | 2038 (2036-2041) |
| 31 Oct 2026 postcode files: size = capacity / installations (Table 9) | 15.83 | 2.39 | 29.5 | 196.3 | 23.97 | 2038 (2036-2041) |
| 30 Nov 2026 capacity workbook, 31 Oct installations (Table 9) | 15.96 | 2.42 | 29.9 | 198.0 | 24.18 | 2038 (2036-2041) |
| Exploratory: files with report sizes and file installations, same 15 months | 15.83 | 2.40 | 29.6 | 196.3 | 23.97 | 2038 (2036-2041) |
| Exploratory: files, 16 months to October (October incomplete) | 16.24 | 2.40 | 29.6 | 201.5 | 24.59 | 2039 (2036-2041) |

**Reading:** against the report, the later versions raise the fleet total and the peak waste by 3.5% (31 Oct files) and 4.4% (30 Nov workbook), and the extra capacity by 0.4% and 1.6%. The peak year stays 2038. September 2026 capacity is 385 MWh in the report, 779 in the 31 Oct files and 842 in the 30 Nov workbook. The 30 Nov workbook holds capacity only, so installation counts for that version stay at the 31 Oct counts. The manuscript's totals should say they use the report's September snapshot.

## 7. What is still not checked

- The regulation's own table of STC factors (subregulation 20(7)): the 2025 factor of 9.3 (P2) is confirmed in the 2026 Explanatory Statement, read through a summary only.
- Battery life, the chemistry mix of the market and the carbon footprint (re-read of Peiseler 2024).
- Whether the regulator's CC BY 4.0 licence covers its data files (probable; see `OFFICIAL_MAPPING.md`, row 27).
- Everything in sections 4 and 5 is an assumption by design. The planned tests are in `docs/ISSUES.md`.

## 8. Operational carbon and net outcome (step 12)

| # | Assumption | Value | Status | Effect and note |
|---|---|---|---|---|
| N1 | **Grid factor by state** (Scope 2, location-based, annual average) | NSW/ACT 0.60, VIC 0.74, QLD 0.65, SA 0.21, WA SWIS 0.45, TAS 0.21, NT 0.55 kg CO2e/kWh (NGA Factors 2026) | **Verified** on 27 Dec 2026 against Table 1 of the department's NGA Factors 2026 workbook (first read from a third-party page on 20 Dec) | Drives the state differences. Average, not marginal, factors. |
| N2 | **Grid factor falls each year** | 2–8% a year (observed national fall 0.62 to 0.59, about 5%) | Supported for the central value | No fall: returns about 35% higher. 8% fall: about 15% lower. |
| N3 | **Cycling of usable capacity** | 0.4–0.8 full cycles a day | **Assumed.** Centred near what the Victorian C4NET smart-meter study of 4,400 homes implies (self-consumption 29% to 57%); AEMC models 1.0 | Linear effect on avoided carbon. |
| N4 | **Saturation size** S* | Uniform 8–16 kWh | **Assumed**, no measured throughput by size found | **The biggest driver for the extra capacity.** |
| N5 | **Use of capacity above S*** | 0–30% of normal cycling | **Assumed** | Same. |
| N6 | **Round-trip efficiency** | 88–95% | Supported (Fox ESS datasheet: pack above 95%; system lower) | System view only. |
| N7 | **Midday/evening grid-intensity ratio** | 0.3–1.0 | **Assumed** | System view only; at 1.0 shifting gives no benefit. |
| N8 | **Same size mix in every state** | National band shares applied to each state | Assumed | State sizes are not published. |
| N9 | **Band representative sizes** | 9, 21, 38, 62 kWh, rescaled each month so the mean equals the published average | Assumed | Only affects how saturation applies. |
| N10 | **Manufacturing carbon** | Cells only, 62 kg CO2e/kWh as Table 1 | As W4 | Pack and enclosure at +30% or +60% lowers returns by 20–40%. |
| N11 | **No end-of-life credit or burden** | – | Assumed | Recycling or reuse would change the net result. |

## 9. Added on 27 December 2026 (second review round)

| # | Assumption | Value | Status | Effect and note |
|---|---|---|---|---|
| F1 | **Full-system manufacturing footprint** (cells, packs, electronics, enclosure) | 210 ± 31 kg CO2e/kWh (Fett et al. 2023); scenarios 179, 241 and 105 | Assumed from one study, read as a working paper; check the published version | At 210 kg the extra capacity returns 0.90 times its manufacturing carbon (household view) and 0.19 (system view), against 3.1 and 0.66 at the 62 kg cell footprint. This reverses the carbon conclusion in most draws. |
| F2 | **September 2026 is in the benchmark range** (average size 26.0 kWh) | Benchmark 21.9 to 26.0 kWh | Assumed | Without September (21.9 to 25.5 kWh) the extra capacity is 2.45 GWh (2.01 to 2.88). |
| F3 | **Postcode test sample and rules** | Postcodes with at least 20 installations in every window (990), seven states, Northern Territory dropped (one qualifying postcode) | Assumed | The 20-installation rule was set before any slope was seen. The five-postcode rule for states was added after the first run. |
| F4 | **Postcode test inference** | Stacked regression, state-by-period fixed effects, CR1 cluster errors, wild cluster bootstrap (Webb weights, null imposed, 9,999 draws) | Assumed | Only seven state clusters, so the bootstrap p (0.16) is the safer reading than the CR1 p (0.01). |
| F5 | **Thresholds for the 2027 predictions** | P1 above 4.0, P2 below 24.8 kWh, P3 below 29.2%, P4 within 25% | Derived from the May to September 2026 series | A prediction counts as met only if the observed value lies beyond the whole range of the reference months. Written 27 December 2026; to be registered before the March 2027 data are published. |

## 10. Added on 30 December 2026 (checks of cause, carbon break-even and the solar precedent)

| # | Assumption or choice | Value | Status | Effect |
|---|---|---|---|---|
| G1 | **Break-date comparison** (step 18) | Step-only model with Newey-West errors (2 lags), break placed in each month from October 2025 to July 2026 | Exploratory, added after the main results | May 2026 gives the largest step (-17.0 kWh, t = -17.1). Months next to May also take in part of the May fall, and early breaks give positive steps because size rises until April. With ten candidates the smallest rank-based p is 0.1, so this describes the series and does not test it. It cannot separate the tiers from another change on 1 May. |
| G2 | **Permutation test of the postcode result** (step 18) | 19,999 shuffles of the regressor among postcodes within a state, or within a state and two-digit postcode block; seed SEED + 18; two-sided; p = (1 + count) / (1 + shuffles) | Exploratory | Treats postcodes within a group as exchangeable and ignores clustering, so it is less conservative than the wild bootstrap (7 clusters) and is not a substitute for it. Within states the main difference (-0.125) lies beyond every shuffle; with state-by-block fixed effects it falls to -0.028 (p = 0.14). |
| G3 | **Per-state slopes and leave-one-state-out** (step 18) | OLS slope of the difference within each state; sign test exact two-sided | Exploratory | Four of seven states are negative (p = 1.0); the pooled slope stays between -0.142 and -0.079 when any one state is left out, but New South Wales and Victoria carry most of it. |
| G4 | **Break-even footprint** (step 19) | Footprint grid 20 to 750 kg CO2e per kWh with the 12% lognormal spread kept; same 50,000 draws as step 12; break-even = footprint at which half of the draws repay | Derived from the step 12 model | Extra capacity: about 190 (household view) and 41 (system view); fleet: about 570 and 160. The footprint is not observed, so the carbon sign is conditional on it. |
| G5 | **Use of capacity above the usable size** (step 19) | phi fixed at 0, 0.1 ... 1.0 with all other inputs drawn as in step 12; assumed range in the main results 0 to 0.3 | Assumed, no measured throughput found | At 210 kg half of the draws repay at phi = 0.16 (household view) and 0.64 (system view). The system view needs more than twice the top of the assumed range. |
| G6 | **Solar precedent for lifetimes** | Tan et al. 2022 (model) and Salim et al. 2023 (survey of 44 installers) | Read through a summary, not in full; figures to be checked against the texts | Suggests lifetimes shorter than the 25-year standard and spread over years. Neither concerns batteries, so the waste remains a scenario. |

## 11. Added on 30 December 2026 (outside evidence for cause, lifetime and carbon)

| # | Assumption or choice | Value | Status | Effect |
|---|---|---|---|---|
| H1 | **Published manufacturing footprints** (step 20) | 58 and 92 kg CO2e per kWh (cell level, Degen et al. 2025); 62 (Peiseler et al. 2024, main); 210 (Fett et al. 2023, full system); 226 (our conversion of Jasper et al. 2022: 31 g CO2e per delivered kWh excluding use, times 7,300 cycles, each cycle taken as delivering the full capacity) | Read through summaries, not in full; the 226 kg figure is a conversion that Jasper et al. do not state | The system-view result (not repaid in most draws) holds at every footprint from 58 to 226 kg, because its break-even of 41 kg is below 58. The household result depends on the boundary: repaid in 79-90% of draws at cell-level footprints, 44% at 210 kg and 39% at 226 kg. No footprint for the extra capacity alone (without inverter and electronics) was found. |
| H2 | **Early-retirement scenario** (step 21) | Mean life drawn evenly from 20/3 to 20/2 years (6.7 to 10): 20 percentage points of capacity loss at 3 and at 2 points a year (Figgener et al. 2024); shape 3 to 6; fixed lives 7, 8, 9 years at shape 4; seed SEED + 21 | Assumed bound; field figures taken from the abstract and press reports because the journal page could not be opened | Peak 2.77 GWh a year (1.80-4.05) in 2034 (2033-2036), against 1.87 (1.21-2.77) in 2038 in the main model. Reaching 80% of capacity is not retirement and the 21 systems were monitored for up to eight years. |
| H3 | **German average new home battery** | 8.8 kWh in 2022 (stated, Figgener et al. 2022, home storage up to 30 kWh); 8.31 kWh in 2025 (derived: 4.57 GWh over about 550,000 systems) | Context only; the 2025 value uses an "about" count read through a search extract | Australia is 2.1 times the 2025 figure in July 2025, 4.4 in April 2026 and 2.6 in May 2026. Not a comparison group: tariffs, housing and incentives differ. |
| H4 | **SunWiz average sizes** (press reports) | 44 (April), 38 (May), 26.16 kWh (June 2026) | Context only; month basis not stated consistently in the press reports | The fall comes a month later than in the regulator's series (-17.8 kWh April to June against -14.9 kWh April to May); SunWiz is 2.0-7.2 kWh above in four of five shared months and 16.1 above in May. Shows the fall is not an artefact of our derivation; does not test cause. |
| H5 | **State top-up schemes** | Not modelled | Excluded | They apply to every postcode of a state, so the state-by-period effects of the postcode test absorb them. They give no untreated group. |

## 12. Added on 30 December 2026 (the 2027 test and the public cost)

| # | Assumption or choice | Value | Status | Effect |
|---|---|---|---|---|
| J1 | **Announced 2027 rules** (steps 22 and 23) | Factor 5.7 from 1 January 2027 (already scheduled) and 5.0 from 1 April 2027; 14-28 kWh at 30% from 1 March 2027; only the first 25 kWh eligible from 1 April 2027. The 28-50 kWh rate of 15% is assumed unchanged in March | Announced by the regulator on 11 December 2026 and, on its page, subject to regulations being made; not yet law | The test dates move with the regulations. The 28-50 kWh assumption for March affects only the marginal-support figures for that month |
| J2 | **The two readings and their predicted shares** | Share above 28 kWh in April to June 2027 of 7.6% (marginal rate: the 28-50 kWh band falls by the 82% that its marginal support falls) and 22.9% (total support: it falls by 34%, scaled from May 2026); midpoint 15.3% | Scenario arithmetic from the reference mix (31.0% above 28 kWh, average 25.2 kWh), not estimates | S is read only where P2 and P3 hold, and only as a classification |
| J3 | **Simulated operating characteristics** | Share above 28 kWh = reference mean 31.4% + persistent level error (tau 0, 2.5, 5 points) + effect + anticipation + noise (SD 1.95 points, times 1 or 2); under-14 level drift 10% or 25%; 20,000 draws, seed SEED + 22 | Assumed noise model built on five reference months | The false-positive and power figures check the design; they are not evidence about the rule |
| J4 | **Certificate price** (step 24) | A$40 each, excluding GST | The price at which the government buys certificates, as stated in the rules | Scales the public cost and the cost per tonne in proportion |
| J5 | **Marginal cost by size** (step 24) | Set by the assumed usable size S* (8-16 kWh) and share phi (0-0.3), not by data | Assumption | Fixes the curve of cost per tonne against size. Metered cycling by size would replace it |
| J6 | **Observed cycling anchor** | 200 to 250 equivalent full cycles a year (0.55 to 0.68 a day), as quoted in the manuscript's methods from Fett et al. 2023 | Taken from the manuscript text; the paper was not opened here | Narrows c for small systems only. Net carbon moves from 0.30 to 0.33 Mt (household) and stays at -0.05 Mt (system) |
| J7 | **Carbon prices for comparison** | ACCU A$37.50 (Argus, 23 January 2026); cost containment A$87.72 (2026-27) | Read through search extracts | Comparison only |
| J8 | **AEMO plausibility check** | 0.7 kW less evening-peak import in the June quarter 2026, over 5 hours (1600 to 2100) = 3.5 kWh a day | Read through search extracts; household samples with no battery size given | Consistency check only; it is not a constraint on any draw |

## 13. Added on 30 December 2026 (rebate design, end-of-life roadmap, value for money)

| # | Assumption or choice | Value | Status | Effect |
|---|---|---|---|---|
| K1 | **Reference demand for the design comparison** (step 25) | 100,000 installations with the size mix of February and March 2026, sizes spread evenly inside the bands 5-14, 14-28, 28-50 and 50-74 kWh; all shapes at the May to December 2026 factor of 6.8 so that only the shape differs | Scenario, not a forecast | Costs are per 100,000 reference installations, not national totals |
| K2 | **Response of buyers to a rebate shape** | Share of buyers lost as a function of the fall in support relative to the old rule, piecewise linear between the four bands of May 2026, flat at 90.4% beyond; two readings (total support; marginal rate) and four baselines drawn at random | Fitted to one episode; cause not proven; the two readings cannot be told apart yet (Spearman 0.8 against -0.4, p 0.17 and 0.79) | The ranking of shapes is the result; any single cost is not. The 2027 test is the check |
| K3 | **Downsizing** | Lost buyers above 28 kWh buy a smaller battery at the kink of the schedule. The smallest consistent share is 6.5% (February-March baseline; range 5.6% to 14.1% across baselines); the largest consistent with a monotone response is 23.1% (20.5% to 27.4%). Main run at the minimum; sensitivities at halfway and at the largest | Derived bounds, not observed | The ranking does not change; household-view costs per tonne move by up to A$8 at halfway and A$14 at the largest share (by up to A$22 when the response is halved or raised by half) |
| K4 | **Shapes beyond the data** | A hard cap at 14, 20 or 28 kWh and a cap at the usable size S* remove support above the cap altogether, which no observed rule did; the response there uses the flat end of the curve | Extrapolation | The cost per tonne of the caps is the least certain: participation falls to 24-34% (E) and 25-32% (H) of reference buyers |
| K5 | **The announced 2027 rules costed in step 25** (C' and D') | Extrapolated with the step 25 response, not the pre-registered scaling of step 22 | Alternative extrapolation; not the predictions that will be tested | D' share above 28 kWh: 14.0% (total support) and 17.5% (marginal rate), inside the pre-registered bracket (ratios 0.244 to 0.74 of the current share) but 3.5 points apart and in the opposite order. For C' the marginal-rate reading raises the share above 28 kWh to 35.5%, because buyers above 28 kWh face the same 15% marginal rate in March as in May and only the 14-28 kWh band loses buyers. P1 to P6 and S in Table 2 stand |
| K6 | **Program volume scenarios** (step 26) | Installed to September 2026 (15.29 GWh, a floor and not a forecast); 40 GWh by 2030 (government, December 2025); 59.2 GWh by 2029-30 (Clean Energy Council, on current trends); future capacity spread evenly over 51 months to December 2030 | Published targets and trends, not forecasts; read through news reports | Total tonnage scales with the scenario. The Modo 15 GWh scenario is already below the installed capacity and is not used. The AEMO 33 GWh figure was not used because its basis was not checked |
| K7 | **Program batteries only** | Pre-July 2025 home storage and non-program batteries are left out | Lower bound for home storage | Comparison with CSIRO's projection for all lithium-ion waste (136 kt a year by 2036, read as a yearly figure) is therefore a share of a larger total |
| K8 | **Collection and recycling cost per kilogram** | Low A$4.50 (B-Cycle metro collection 2.50 + sorting 1 + processing 1); mid A$8.50 (Queensland pilot lower recycler price; equals B-Cycle remote 6.50 + 2); high A$14.95 (pilot upper price) | The B-Cycle rates are for consumer batteries and the pilot prices are small-volume gate prices (15 batteries). No scheme rate for stationary storage was found | The levy scales in proportion. This is the weakest input of step 26 |
| K9 | **Real discount rates for prepaying the levy** | 0%, 3% and 7% a year; the expected Weibull discount factors are 1.000, 0.695 and 0.441 | Assumed | A prepaid levy is the paid-at-retirement levy times the factor |
| K10 | **Mass** | 10.9 to 13.9 kg per kWh (step 4), drawn with seed SEED + 26 | As step 4 | Sets the band on every levy figure |
| K11 | **Utility-scale storage cost** (step 27) | CSIRO GenCost 2025-26 final, total cost in real 2025 dollars, before subsidy: A$778, 525, 385 and 308 per kWh for 1, 2, 4 and 8 hours (A$778, 1,050, 1,540 and 2,464 per kW); household battery A$1,100 per kWh installed, excluding subsidies | Read through an automatic summary of the accessible text version, not from the PDF | The rebate is set against the whole utility cost, which favours the home battery on cost and is silent on backup, bills and network value |
| K12 | **Utility battery duty** | One full cycle a day when converting A$ per kWh of capacity to A$ per kWh moved each day | Assumed; GenCost gives no duty. The break-evens in kW and in kWh a day let the reader replace it | Moves the per-daily-kWh comparison in proportion |
| K13 | **Evening energy of a battery household** | AEMO: average import 0.7 kW lower than solar-only homes over the 5-hour peak (16:00 to 21:00), June quarter 2026 = 3.5 kWh a day | Secondary source, read through a search extract; all battery households, not the program's; an average over days, not a peak | A floor on daily discharge, because batteries keep discharging after 21:00. The comparison per kW is not like for like (an average over a window against a rated power) and is shown as secondary |
| K14 | **Floor on carbon return** (step 27) | Carbon returns of step 12 multiplied by 3.5 kWh over each draw's modelled daily discharge (median 0.43, 5-95%: 0.29-0.67) | Assumes avoided carbon is proportional to discharge | Extra capacity, household view: 1.32 (0.34-2.34) and 66% of draws above 1; system view: 0.29 and 8%. The sign of each verdict is unchanged |

