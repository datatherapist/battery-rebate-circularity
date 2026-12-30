# Pre-registration draft: predictions for the March and April 2027 rule changes

**Status.** Draft prepared on 30 December 2026. It is not yet registered. It only counts as pre-registration once it is uploaded, with a time stamp, to a registry (for example the Open Science Framework) before the regulator publishes any data for February 2027 or later, and once the registration address is added to the manuscript (the line "Pre-specified predictions"). Uploading needs the authors' own accounts and cannot be done from this repository.

**What is fixed here.** The rule changes, the outcomes, the thresholds, the data and the decision rule below. Nothing in this file may be changed after registration. Anything done differently from it must be reported as a departure.

## 1. The rule changes being tested

Announced by the Clean Energy Regulator on 11 December 2026 (manuscript reference CER 2026c):

- From 1 March 2027 the rebate rate for the 14-28 kWh part of a battery falls from 60% to 30%.
- From 1 April 2027 only the first 25 kWh of a battery is eligible.
- The program ends on 1 January 2030.

These are a second change in the same national series. Every state is treated at the same time, so as in May 2026 there is no untreated group. The test is a replication of the size response, not a test of cause by comparison.

## 2. Hypothesis

If marginal support is what drives the size choice (H1 of the manuscript), then the March and April 2027 changes will lower average battery size and the share of installations above 28 kWh, will bring purchases forward in the band whose rate falls, and will leave the band that the changes do not touch (under 14 kWh) where it was.

## 3. Predictions and thresholds

Reference values and thresholds are produced by `src/17_prediction_thresholds.py` from the regulator's series to September 2026 (file `results/prediction_thresholds.csv`; manuscript Table 2). They were written on 27 December 2026, before any 2027 data exist. The repository history dates them.

| Prediction | Reference (July to September or May to August 2026) | Prediction counts as met if |
|---|---|---|
| P1. Anticipation: ratio of 14-28 kWh to under-14 kWh installations, February 2027 | 3.0 to 4.0 in single months of May to August 2026 (means 16,028 and 4,430 a month, ratio 3.6) | The ratio is above 4.0 |
| P2. Average battery size, April to June 2027 | 24.8-26.0 kWh (July to September 2026); the average rose by 0.95 kWh a month from May to September | Average size is below 24.8 kWh |
| P3. Share of installations above 28 kWh, April to June 2027 | 29.2-32.8% (July to September 2026) | The share is below 29.2% |
| P4. Placebo: installations below 14 kWh a month, March to June 2027 | 4,430 (May to August 2026 mean; single months lay between -15.6% and +6.8% of it) | Installations are within 25% of 4,430 |

A prediction counts as met only if the observed value lies beyond the whole range of the reference months, not just beyond their mean.

## 4. Decision rule

- If P2, P3 and P4 hold, the size response is replicated and tied to the rule.
- If P2 and P3 fail while P4 holds, a taper at 14-28 kWh does not change size choice there, and H1 is narrowed to the bands above 28 kWh.
- If P4 fails, the market moved for reasons outside the rebate and the test is uninformative.
- P1 is reported but does not enter the decision rule, because anticipation can fail for reasons unrelated to size choice.

## 5. Data and how they will be read

- Source: the regulator's Quarterly Carbon Market Report series on consumer energy resources (average system size, size bands, capacity), and its postcode files, as published after each month closes. The first data that can test P1 are for February 2027; P2 to P4 need data to June 2027.
- The regulator revises earlier months for about a year. The first publication that contains each month will be used for the test, and later versions reported beside it, as in manuscript Table 9.
- Sizes by band are derived from capacity, average size and published band shares, as in `src/13_size_bands_and_lifetime_spread.py`. If the regulator changes the band definitions or stops publishing the shares, that will be reported and P3 judged on what is published.
- A second source (industry reports such as SunWiz) will be reported beside the regulator's series as a check on the derivation. Its month basis is not settled (manuscript, Results), so it is not used to decide any prediction.

## 6. Analysis that will be run

- The size step and the band responses will be re-estimated with the code in `src/03_size_step_its.py` and `src/13_size_bands_and_lifetime_spread.py`, with the break placed at the month the new limit applies, Newey-West errors (2 lags), and the same reporting of ranges.
- The postcode test of `src/16_postcode_test.py` will be repeated on the 2027 windows and reported with the wild cluster bootstrap and the permutation checks of `src/18_cause_tests.py`, whatever the result.
- The extra-capacity, waste and carbon calculations will not be re-run for the decision. They will be reported afterwards, with the same seed, if the results warrant it.

## 7. What would not count as a test

- A change that happens before 1 March 2027 for reasons other than the announcement (for example a new state scheme starting that month) will be reported as a confound and does not rescue a failed prediction.
- Months after June 2027 are not part of this registration.

## 8. Before registering

1. The authors read this file and agree to it.
2. Add the author names and the date.
3. Upload it to the registry with the repository's commit hash and the files `results/prediction_thresholds.csv` and `src/17_prediction_thresholds.py`.
4. Copy the registration address into the manuscript, replacing "[registration address to be added]".
