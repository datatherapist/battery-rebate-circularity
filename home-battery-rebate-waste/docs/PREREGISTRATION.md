# Pre-registration draft: predictions for the March and April 2027 rule changes

**Status.** Second draft, prepared on 30 December 2026 (the first draft of the same day set P1 to P4; this one adds P5, P6 and S and the operating characteristics of section 6). It is not yet registered. It only counts as pre-registration once it is uploaded, with a time stamp, to a registry (for example the Open Science Framework) before the regulator publishes any data for February 2027 or later, and once the registration address is added to the manuscript (the line "Pre-specified predictions"). Uploading needs the authors' own accounts and cannot be done from this repository.

**What is fixed here.** The rule changes, the outcomes, the thresholds, the data and the decision rule below. Nothing in this file may be changed after registration. Anything done differently from it must be reported as a departure.

**What was and was not used to set it.** The thresholds come from regulator data to September 2026 only. Data for October to December 2026, if the regulator publishes them before this file is registered, will not change any threshold. They will be reported beside the 2027 months as a check on the trend.

## 1. The rule changes being tested

Announced by the Clean Energy Regulator on 11 December 2026 (manuscript reference CER 2026c). The regulator's page says the changes start on the dates below "subject to regulations being made". They were announced, not yet law, when this was written.

- From 1 March 2027 the rebate rate for the 14-28 kWh part of a battery falls from 60% to 30%. The 28-50 kWh rate of 15% is taken to be unchanged (the page says other aspects of eligibility stay the same).
- From 1 April 2027 only the first 25 kWh of a battery is eligible; the part from 14 to 25 kWh earns 30%.
- The program ends on 31 December 2029.
- The certificate factor, which applies to every band, falls from 6.8 to 5.7 on 1 January 2027 (scheduled before the announcement) and to 5.0 on 1 April 2027, then each quarter.

If the regulations as made differ from this list in a date or a rate, the prediction dates and the schedule in `src/22_predictions_2027.py` will be moved to the regulations before the data for the affected months are read, the move will be committed to the repository with its date, and it will be reported as a departure. The thresholds do not move.

Change in support, from `results/predictions_2027_support.csv` (step 22). Marginal support is the change in certificates for one more kWh at the band; total support is the change for a whole battery of the size shown.

| Event | Band | Marginal support | Total support |
|---|---|---|---|
| 1 May 2026 (already seen) | 14-28 kWh | -51.4% | -29.8% (21 kWh) |
| 1 May 2026 (already seen) | 28-50 kWh | -87.9% | -50.1% (39 kWh) |
| 1 Jan 2027 (factor only) | every band | -16.2% | -16.2% |
| 1 Mar 2027 | 14-28 kWh | -50.0% | -11.5% (21 kWh); -17.5% (39 kWh) |
| 1 Apr 2027 | above 25 kWh | -100% | -23.5% (39 kWh); -12.3% (7 kWh) |

These are a second change in the same national series. Every state is treated at the same time, so as in May 2026 there is no untreated group. The test is a replication of the size response, not a test of cause by comparison. What it adds is a second change with a different shape, and a way to tell two readings apart (S below).

## 2. Hypotheses

H1 (marginal-rate reading). If marginal support drives the size choice, the March and April 2027 changes will lower average battery size and the share of installations above 28 kWh. The fall will begin when the marginal support above 28 kWh goes (1 April), not when the 14-28 kWh rate is cut (1 March), because the rate above 28 kWh is already 15% in March. Installations below 14 kWh will stay where they were.

H1b (total-support reading). If the total support per battery drives the choice, as the order of the May 2026 band responses suggests (section 6), the fall in April will be about a third of the 28-50 kWh band, not four fifths.

The two readings give different April-to-June shares above 28 kWh (section 4, S).

## 3. Predictions and thresholds

Reference values and thresholds are produced by `src/17_prediction_thresholds.py` from the regulator's series to September 2026 (file `results/prediction_thresholds.csv`; manuscript Table 2). They were written on 27 December 2026, before any 2027 data exist. The repository history dates them. P5 and P6 and S are defined from the same data in this draft and use the same thresholds or `src/22_predictions_2027.py`.

| Prediction | Reference (July to September or May to August 2026) | Prediction counts as met if |
|---|---|---|
| P1. Anticipation: ratio of 14-28 kWh to under-14 kWh installations, February 2027 | 3.0 to 4.0 in single months of May to August 2026 (means 16,028 and 4,430 a month, ratio 3.6) | The ratio is above 4.0 |
| P2. Average battery size, April to June 2027 | 24.8-26.0 kWh (July to September 2026); the average rose by 0.95 kWh a month from May to September | Average size is below 24.8 kWh |
| P3. Share of installations above 28 kWh, April to June 2027 | 29.2-32.8% (July to September 2026) | The share is below 29.2% |
| P4. Placebo: installations below 14 kWh a month, March to June 2027 | 4,430 (May to August 2026 mean; single months lay between -15.6% and +6.8% of it) | Installations are within 25% of 4,430 |
| P5. Timing (two conditions). T1: no early break. T2: break on the date | Share above 28 kWh, 29.2-32.8% | T1: the March 2027 share is not below 29.2%. T2: the April 2027 share is below 29.2% |
| P6. Core to 28 kWh: installations of 14-28 kWh a month, March to June 2027 | 16,028 (May to August 2026 mean). In May 2026 this band rose 9.4% while its marginal support fell 51% | Installations are within 25% of 16,028 |

A prediction counts as met only if the observed value lies beyond the whole range of the reference months, not just beyond their mean (P1 to P3, T2), or inside the stated band (P4, P6, T1).

**Operational definitions.** Installations in a month are implied installations: capacity added divided by average size. The April-to-June average size (P2) is total capacity added over the three months divided by total installations. The April-to-June share above 28 kWh (P3) is the installation-weighted mean of the monthly shares of the 28-50 kWh and 50-100 kWh bands. Band installations are the monthly implied installations times the published band share. Each is computed by `src/23_test_2027.py` from `data/raw/cer_monthly_2027.csv`, entered by hand from the regulator's tables as first published (template: `data/raw/cer_monthly_2027_TEMPLATE.csv`).

**Why P5 is not a trivial extension of P3.** The March change touches only the 14-28 kWh band. If H1 is right, the share above 28 kWh should not fall in March, and may rise as larger purchases are brought forward (in April 2026 the share above 28 kWh rose 15.2 points against the mean of February and March). A fall that begins in March, or no fall in April, would not match the rule.

**Why P6 can fail either way.** If the core of demand up to 28 kWh responds to the total price and not the marginal rate, a halving of the 14-28 kWh rate should leave it near where it was, as in May 2026. If it falls by more than a quarter, the May 2026 result for that band was not a feature of the buyers. The factor falls 16% on 1 January and 12% on 1 April for every band, so a fall in P6 can also come from the factor; P6 is reported, not decisive.

## 4. Decision rule

Read in this order.

1. If P4 fails, the market moved for reasons outside the rebate and the test is uninformative.
2. If P2, P3, T1 and T2 hold, the size response is replicated, at the date the rule applies.
3. If P2 and P3 hold and T1 or T2 fails, a size response is seen but its timing does not match the rule.
4. If P2 and P3 both fail, a taper at 14-28 kWh and the removal of support above 25 kWh do not change size choice, and H1 is narrowed to the bands above 28 kWh and the May 2026 break is not repeated.
5. If one of P2 and P3 holds, the result is mixed and is reported as such.
6. S, P1 and P6 are reported and do not enter the decision rule.

**S, which reading.** Only where P2 and P3 hold. The share above 28 kWh predicted by H1 (the 28-50 kWh band falls by the share its marginal support falls, 82%) is 7.6%, with average size 20.6 kWh. The share predicted by H1b (it falls by the share its total support falls, in proportion to May 2026: 34%) is 22.9%, with average size 23.6 kWh. The midpoint is 15.3%. An April-to-June share below 15.3% is read as favouring the marginal-rate reading; above, as favouring the total-support reading. This is a classification of two named predictions, not a test with a significance level.

## 5. Data and how they will be read

- Source: the regulator's Quarterly Carbon Market Report series on consumer energy resources (average system size, size bands, capacity), and its postcode files, as published after each month closes. The first data that can test P1 are for February 2027; P2 to P6 need data to June 2027.
- The regulator revises earlier months for about a year. The first publication that contains each month will be used for the test, and later versions reported beside it, as in manuscript Table 9.
- Sizes by band are derived from capacity, average size and published band shares, as in `src/13_size_bands_and_lifetime_spread.py`. If the regulator changes the band definitions or stops publishing the shares, that will be reported and P3 judged on what is published.
- A second source (industry reports such as SunWiz) will be reported beside the regulator's series as a check on the derivation. Its month basis is not settled (manuscript, Results), so it is not used to decide any prediction.

## 6. What the design can and cannot tell (operating characteristics)

From `src/22_predictions_2027.py` (seed 20261217 + 22, 20,000 simulated six-month series per setting) and `src/23_test_2027.py`. These are checks on the design, not evidence about the rule. They rest on five reference months, so the persistent shift of the level before the rules bite (tau, in points of share) cannot be estimated and is varied from 0 to 5 points; the noise is the spread of the reference months (1.95 points), then doubled.

- If the rule had no effect, P2 and P3 together would be met by chance in 5.0% of series (tau 0), 24.3% (tau 2.5) and 35.5% (tau 5). The timing conditions T1 and T2 bring the chance of a "replicated" verdict to 2.8%, 6.9% and 5.2% (3% to 10% across the noise settings). P2 and P3 on their own are therefore not decisive; P5 is what keeps the false-positive rate low.
- If the rule works as the total-support reading says (share 22.9%), the chance that P2, P3, T1 and T2 all hold is 99.0% (tau 0), 94.1% (tau 2.5) and 77.9% (tau 5); with doubled noise, 90.0%, 83.6% and 70.1%. Under the May 2026 analogue and the marginal-rate reading it is 89% to 99% in every setting.
- P4 (placebo) passes 96.6% of the time if the under-14 level drifts with a standard deviation of 10% and 67.6% of the time if it drifts by 25%. So with no placebo effect the test is declared uninformative in 3% to 32% of series, however the rule works. This cannot be reduced by choosing a different band, and will be reported.
- Given that P2 and P3 hold, S names the right reading in 99.8% of series at tau 2.5 and 93.2% at tau 5.
- In May 2026 the four bands fell in the order of the cut in total support (Spearman 0.8, exact one-sided p 0.167 over the 24 orderings) and not in the order of the cut in marginal support (-0.4, p 0.79). With four bands this cannot decide between the readings; the 2027 sequence can.
- The share above 28 kWh rose through July to September 2026. The thresholds are the lowest reference month, so a continuing rise works against a false positive, not for it.

## 7. Analysis that will be run

- `src/23_test_2027.py` evaluates P1 to P6, T1, T2 and S and the decision rule on `data/raw/cer_monthly_2027.csv`, and writes `results/test_2027_result.csv`. Its demonstration mode (always run) shows that the code returns the intended verdict on series built to meet or fail each prediction (`results/test_2027_demo_verdicts.csv`).
- The size step and the band responses will be re-estimated with the code in `src/03_size_step_its.py` and `src/13_size_bands_and_lifetime_spread.py`, with the break placed at the month the new limit applies, Newey-West errors (2 lags), and the same reporting of ranges.
- The postcode test of `src/16_postcode_test.py` will be repeated on the 2027 windows and reported with the wild cluster bootstrap and the permutation checks of `src/18_cause_tests.py`, whatever the result.
- `src/25_design_frontier.py` also extrapolates the announced March and April 2027 rules with a different response curve (fitted to the four bands of May 2026, under both readings). Its 2027 outputs are not the predictions registered here and do not replace them; they show that the power of the test to separate the two readings depends on how the response curve is drawn (`results/design_vs_step22.csv`).
- The extra-capacity, waste, carbon and cost-per-tonne calculations will not be re-run for the decision. They will be reported afterwards, with the same seed, if the results warrant it.

## 8. What would not count as a test

- A change that happens before 1 March 2027 for reasons other than the announcement (for example a new state scheme starting that month) will be reported as a confound and does not rescue a failed prediction.
- Months after June 2027 are not part of this registration.
- A regulation that changes a date or a rate (section 1) moves the dates, not the thresholds.

## 9. Before registering

1. The authors read this file and agree to it.
2. Add the author names and the date.
3. Upload it to the registry with the repository's commit hash and the files `results/prediction_thresholds.csv`, `results/predictions_2027_scenarios.csv`, `src/17_prediction_thresholds.py`, `src/22_predictions_2027.py` and `src/23_test_2027.py`.
4. Copy the registration address into the manuscript, replacing "[registration address to be added]".
