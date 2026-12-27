"""Step 17. Reference values and thresholds for the predictions in Table 2 (the changes of 1 March and 1 April 2027).
  Input : results/australia_home_batteries_monthly.csv (step 1), results/size_band_installs_monthly.csv (step 13)
  Output: results/prediction_thresholds.csv, results/numbers_17.json

Rule used for every prediction: it counts as met only if the observed value lies beyond the whole range of the reference
months, not only beyond their mean, so that an existing drift or ordinary month-to-month variation cannot satisfy it.
  P1  February 2027 ratio of 14-28 kWh to under-14 kWh installations, against the monthly ratios of May to August 2026
  P2  average size, April to June 2027, against the monthly averages of July to September 2026
  P3  share of installations above 28 kWh, April to June 2027, against July to September 2026
  P4  mean monthly installations below 14 kWh, March to June 2027: a placebo, so the test is that it stays inside a band
      that is wider than the variation seen in May to August 2026
Average size and shares are ratios and are used for September 2026 although its capacity and counts look incomplete
(the average size was 26.0 kWh in the report and 26.2 kWh in the 31 October postcode files, step 8).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import RESULTS, load_monthly, save_numbers

d = load_monthly()
m = pd.read_csv(RESULTS / "size_band_installs_monthly.csv", index_col="month")

ma = m.loc["2026-05":"2026-08"]
ratio_month = ma["14-28"] / ma["0-14"]                                   # monthly ratio, May to August 2026
ratio_means = ma["14-28"].mean() / ma["0-14"].mean()                     # ratio of the four-month means (16,028 / 4,430)
size_js = d.avg_size_kWh.loc["2026-07":"2026-09"]
over_js = d.over28.loc["2026-07":"2026-09"]
x = np.arange(5)
slope = np.polyfit(x, d.avg_size_kWh.loc["2026-05":"2026-09"].values, 1)[0]      # kWh a month, May to September
low = ma["0-14"]
mean_low = low.mean()
dev = (low / mean_low - 1) * 100
BAND = 25

rows = [
    dict(prediction="P1", reference="monthly ratios of 14-28 kWh to under-14 kWh installations, May-Aug 2026",
         reference_low=ratio_month.min(), reference_high=ratio_month.max(), reference_mean=ratio_means, threshold=ratio_month.max(), direction="above"),
    dict(prediction="P2", reference="monthly average size, Jul-Sep 2026 (kWh)", reference_low=size_js.min(), reference_high=size_js.max(),
         reference_mean=size_js.mean(), threshold=size_js.min(), direction="below"),
    dict(prediction="P3", reference="share of installations above 28 kWh, Jul-Sep 2026 (%)", reference_low=over_js.min(), reference_high=over_js.max(),
         reference_mean=over_js.mean(), threshold=over_js.min(), direction="below"),
    dict(prediction="P4", reference="monthly installations below 14 kWh, May-Aug 2026", reference_low=low.min(), reference_high=low.max(),
         reference_mean=mean_low, threshold=BAND, direction="within +/- %"),
]
T = pd.DataFrame(rows)
T.round(3).to_csv(RESULTS / "prediction_thresholds.csv", index=False)
print(T.round(3).to_string(index=False))
print(f"\nratio of the May-Aug means {ratio_means:.3f}; size slope May-Sep {slope:.3f} kWh a month; "
      f"under-14 monthly deviation from the mean {dev.min():.1f}% to {dev.max():+.1f}%")

save_numbers("17", {
    "p1_ratio_of_means": ratio_means, "p1_ratio_monthly_min": ratio_month.min(), "p1_ratio_monthly_max": ratio_month.max(),
    "p2_size_min": size_js.min(), "p2_size_max": size_js.max(), "p2_size_slope_may_sep": slope,
    "p3_share_min": over_js.min(), "p3_share_max": over_js.max(),
    "p4_mean_under14": mean_low, "p4_dev_min_pct": dev.min(), "p4_dev_max_pct": dev.max(), "p4_band_pct": BAND,
})
