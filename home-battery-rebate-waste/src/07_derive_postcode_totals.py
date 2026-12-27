"""Step 7 (optional). Build national monthly totals from the regulator's two postcode files.
  usage: python src/07_derive_postcode_totals.py <folder holding the downloaded CSV files>
  Input : sgu-battery-capacity-2011-to-present-and-totals.csv      (usable kWh by postcode and month)
          sgu-battery-installations-2011-to-present-and-totals.csv (installation counts by postcode and month)
          data/raw/cer_wa_postcode_battery_capacity_kWh.csv        (list of the 310 WA postcodes)
  Output: data/raw/cer_national_monthly_from_postcode_files.csv    (16 rows, July 2025 to October 2026)
The output is a small table of totals, committed to the repository so that step 8 runs without the large downloads.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import pandas as pd

from common import RAW


def postcode_table(path, key):
    t = pd.read_csv(path, dtype=str)
    t = t[t.iloc[:, 0].str.strip().str.fullmatch(r"\d{4}")].copy()          # keep postcode rows only (no total rows exist)
    t.index = t.iloc[:, 0].str.strip()
    X = t.iloc[:, 1:].apply(lambda s: pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce"))
    X = X[[c for c in X.columns if key in c and not c.startswith("Total")]]
    X.columns = pd.to_datetime([c[:8] for c in X.columns], format="%b %Y").strftime("%Y-%m")
    return X


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    cap = postcode_table(folder / "sgu-battery-capacity-2011-to-present-and-totals.csv", "Usable capacity")
    ins = postcode_table(folder / "sgu-battery-installations-2011-to-present-and-totals.csv", "Installation Quantity")
    wa = pd.read_csv(RAW / "cer_wa_postcode_battery_capacity_kWh.csv", dtype={"postcode": str}).postcode
    out = pd.DataFrame({
        "national_usable_MWh": cap.sum() / 1000,
        "national_installations": ins.sum(),
        "WA_usable_MWh": cap.loc[cap.index.isin(wa)].sum() / 1000,
        "WA_installations": ins.loc[ins.index.isin(wa)].sum(),
    })
    out.index.name = "month"
    out.round(3).to_csv(RAW / "cer_national_monthly_from_postcode_files.csv")
    print(f"{len(cap)} postcodes; {int(out.WA_installations.sum()):,} WA installations; wrote "
          f"{RAW / 'cer_national_monthly_from_postcode_files.csv'}")
    print(out.round(1).to_string())
