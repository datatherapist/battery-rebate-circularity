# Step 2. How concentrated are Western Australian home batteries across postcodes?
#   Input : data/raw/cer_wa_postcode_battery_capacity_kWh.csv (usable kWh by postcode)
#           data/raw/qcmr-q3-2026-figure-3-1.csv              (WA state series, MWh)
#   Output: results/wa_postcode_summary.csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import pandas as pd

from common import RAW, RESULTS, save_numbers

wa = pd.read_csv(RAW / "cer_wa_postcode_battery_capacity_kWh.csv", dtype={"postcode": str})
state = pd.read_csv(RAW / "qcmr-q3-2026-figure-3-1.csv")
wa_state_sep_mwh = state["WA"].iloc[-1]           # cumulative WA capacity at end of September 2026

tot = wa.usable_kWh.sum()
s = wa.sort_values("usable_kWh", ascending=False)
pc = wa.postcode.astype(int)
metro = pc.between(6000, 6199)
res = {
    "n_postcodes": len(wa),
    "duplicate_postcodes": int(wa.postcode.duplicated().sum()),
    "postcode_total_MWh": tot / 1000,
    "state_series_sep_2026_MWh": wa_state_sep_mwh,
    "top10_share_pct": s.usable_kWh.head(10).sum() / tot * 100,
    "top20_share_pct": s.usable_kWh.head(20).sum() / tot * 100,
    "share_6000_6199_pct": wa.usable_kWh[metro].sum() / tot * 100,
    "share_outside_6000_6199_pct": wa.usable_kWh[~metro].sum() / tot * 100,
    "n_postcodes_outside_6000_6199": int((~metro).sum()),
}
pd.Series(res, name="value").to_csv(RESULTS / "wa_postcode_summary.csv", header=True)
for k, v in res.items():
    print(f"{k:34s} {v:,.2f}")
print(s.head(5).to_string(index=False))
save_numbers("02", res)
