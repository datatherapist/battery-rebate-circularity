"""Step 15 (optional). Build national monthly capacity from the regulator's LATER postcode workbook.
  usage: python src/15_derive_later_postcode_capacity.py <path to sres-postcode-data-capacity-2011-to-present-and-totals.xlsx>
  Input : the regulator's workbook, sheet "SGU-Battery" (usable kWh by postcode and month). The regulator listed this
          version as current to 30 November 2026; the CSV used by step 7 is current to 31 October 2026.
          data/raw/cer_wa_postcode_battery_capacity_kWh.csv (the list of the 310 Western Australian postcodes in the
          31 October file; the later workbook holds 314 Western Australian postcodes)
  Output: data/raw/cer_national_monthly_capacity_later_version.csv  (17 rows, July 2025 to November 2026)
The output is a small table of totals, committed to the repository so that step 8 runs without the large download.
The workbook itself is kept beside the other original files (../official_downloads/) with its checksum in
data/regulator_files_manifest.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import pandas as pd

from common import RAW

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    raw = pd.read_excel(sys.argv[1], sheet_name="SGU-Battery", header=None, dtype=str)
    hdr = raw.index[raw.iloc[:, 0].astype(str).str.contains("postcode", case=False, na=False)][0]
    t = raw.iloc[hdr + 1:].copy()
    t.columns = raw.iloc[hdr].tolist()
    code = t.iloc[:, 0].astype(str).str.strip()
    t = t[code.str.fullmatch(r"\d{3,4}")].copy()                                      # postcode rows only
    t.index = code[code.str.fullmatch(r"\d{3,4}")].str.zfill(4)                       # Excel drops the leading zero of 0800 to 0899
    X = t.iloc[:, 1:].apply(lambda s: pd.to_numeric(s.astype(str).str.replace(",", "", regex=False), errors="coerce"))
    X = X[[c for c in X.columns if "Usable capacity" in c and not c.startswith("Total")]]
    X.columns = pd.to_datetime([c[:8] for c in X.columns], format="%b %Y").strftime("%Y-%m")
    wa_old = pd.read_csv(RAW / "cer_wa_postcode_battery_capacity_kWh.csv", dtype={"postcode": str}).postcode
    wa_all = X.index[(X.index >= "6000") & (X.index <= "6999")]                           # Western Australian postcodes
    out = pd.DataFrame({
        "national_usable_MWh": X.sum() / 1000,
        "WA_usable_MWh": X.loc[X.index.isin(wa_all)].sum() / 1000,
        "WA_usable_MWh_postcodes_in_31_Oct_file": X.loc[X.index.isin(wa_old)].sum() / 1000,
    })
    out.index.name = "month"
    out.round(3).to_csv(RAW / "cer_national_monthly_capacity_later_version.csv")
    print(f"{len(X)} postcodes in the workbook; wrote {RAW / 'cer_national_monthly_capacity_later_version.csv'}")
    print(out.round(1).to_string())
