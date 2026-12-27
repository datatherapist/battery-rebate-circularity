# Step 1. Build the monthly national dataset from the regulator's files.
#   Input : data/raw/qcmr-q3-2026-figure-3-1.csv  (cumulative capacity by state, MWh)
#           data/raw/cer_size_bands_transcribed.csv (size bands and average size)
#   Output: results/australia_home_batteries_monthly.csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import pandas as pd

from common import RAW, RESULTS, month_label, save_numbers

PUBLISHED_TOTAL_GWH = 15.3        # program total quoted in the regulator's report text
PUBLISHED_INSTALLS_JAN_SEP_2026 = 340_000   # approximate count quoted in the same report

cum = pd.read_csv(RAW / "qcmr-q3-2026-figure-3-1.csv")
cum.index = month_label(cum.pop("Year - Month"))
cum.index.name = "month"

sz = pd.read_csv(RAW / "cer_size_bands_transcribed.csv").drop(columns="Year - Month")
sz.index = cum.index
sz.columns = ["s0_14", "s14_28", "s28_50", "s50_100", "avg"]

m = cum.diff().fillna(cum.iloc[0])               # monthly additions by state (MWh)
d = sz.copy()
d["MWh"] = m.sum(axis=1)                          # national monthly additions (MWh)
d["installs_implied"] = d.MWh * 1000 / d.avg      # capacity / average size

out = m.add_prefix("MWh_").join(
    d[["avg", "s0_14", "s14_28", "s28_50", "s50_100", "MWh", "installs_implied"]].rename(columns={
        "avg": "avg_size_kWh", "s0_14": "pct_0_14kWh", "s14_28": "pct_14_28kWh",
        "s28_50": "pct_28_50kWh", "s50_100": "pct_50_100kWh", "MWh": "MWh_national"}))
out.round(1).to_csv(RESULTS / "australia_home_batteries_monthly.csv")   # rounded to 0.1, as in the paper's analysis

total_mwh = d.MWh.sum()
installs_2026 = d.installs_implied.loc["2026-01":"2026-09"].sum()
print(f"state totals sum to {total_mwh:,.0f} MWh (published {PUBLISHED_TOTAL_GWH} GWh)")
print(f"implied installations Jan-Sep 2026: {installs_2026:,.0f} (published about {PUBLISHED_INSTALLS_JAN_SEP_2026:,})")
print(out.round(1).to_string())
save_numbers("01", {"total_MWh": total_mwh, "installs_implied_jan_sep_2026": installs_2026})
