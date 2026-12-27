"""Step 0 (optional). Compare the files in data/raw with freshly downloaded copies of the regulator's files.
  usage: python src/00_compare_with_download.py <folder holding the downloaded CSV files>
Save each download there as a .csv under the regulator's document name:
  qcmr-q3-2026-figure-3-1.csv, qcmr-q3-2026-figure-3-2.csv, qcmr-q3-2026-figure-3-6.csv,
  sgu-battery-capacity-2011-to-present-and-totals.csv,
  historical-voluntary-state-data-battery-installation-small-scale-systems.csv
The script only reports; it changes nothing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import RAW

TOL = 1e-6


def read(path):
    return pd.read_csv(path, dtype=str)


def num(df):
    return df.apply(lambda s: pd.to_numeric(s.astype(str).str.replace(",", "", regex=False), errors="coerce"))


def report(name, ok, detail=""):
    print(f"[{'MATCH  ' if ok else 'DIFFERS'}] {name} {detail}")


def compare_exact(name, ours, theirs):
    a, b = read(ours), read(theirs)
    if a.shape != b.shape:
        return report(name, False, f"shape {a.shape} against {b.shape}")
    same_head = list(a.columns) == list(b.columns)
    same_months = (a.iloc[:, 0].str.strip().values == b.iloc[:, 0].str.strip().values).all()
    A, B = num(a.iloc[:, 1:]).values, num(b.iloc[:, 1:]).values
    diff = np.abs(A - B)
    bad = int((~(diff <= TOL)).sum())
    report(name, bad == 0 and same_months, f"({A.size} values, {bad} differ; months equal: {bool(same_months)}; headers equal: {same_head})")


def compare_size_bands(name, ours, theirs):
    a, b = num(read(ours).iloc[:, 1:]), num(read(theirs).iloc[:, 1:])
    if len(a) != len(b):
        return report(name, False, f"{len(a)} rows against {len(b)}")
    for c in a.columns:
        hit = [d for d in b.columns if np.allclose(a[c], b[d], atol=TOL, equal_nan=True)]
        report(f"{name}: {c}", bool(hit), f"-> downloaded column {hit[0]!r}" if hit else "no downloaded column has the same values")


def compare_wa(name, ours, theirs):
    a = pd.read_csv(ours, dtype={"postcode": str}).set_index("postcode").usable_kWh
    t = read(theirs)
    b = pd.Series(num(t.iloc[:, [-1]]).iloc[:, 0].values, index=t.iloc[:, 0].str.strip().values)
    b = b[b.index.str.startswith("6") & (b > 0)]
    common = a.index.intersection(b.index)
    rel = ((b[common] - a[common]).abs() / a[common]).fillna(0)
    ok = len(common) == len(a) == len(b) and (rel <= 1e-6).all()
    report(name, ok, f"(ours {len(a)} postcodes, {a.sum()/1000:,.1f} MWh; downloaded {len(b)} postcodes, {b.sum()/1000:,.1f} MWh; "
                     f"{int((rel > .001).sum())} postcodes differ by more than 0.1%, largest {rel.max():.1%})")
    if not ok:
        print("          Differences are expected if the downloaded file is a later update than the one used here "
              "(ours was current to 31 October 2026). Replace data/raw/cer_wa_postcode_battery_capacity_kWh.csv and rerun step 2.")


def compare_hist(name, ours, theirs):
    a = pd.read_csv(ours); t = read(theirs)
    year = num(t.iloc[:, [0]]).iloc[:, 0].astype("Int64")
    wa_col = [c for c in t.columns if c.strip().upper() == "WA"][0]
    tot_col = [c for c in t.columns if "total" in c.lower()][0]
    b = pd.DataFrame({"year": year, "WA": num(t[[wa_col]]).iloc[:, 0], "total": num(t[[tot_col]]).iloc[:, 0]}).set_index("year")
    m = a.set_index("year").join(b, how="left")
    bad = int(((m.WA_voluntary_batteries != m.WA) | (m.national_voluntary_batteries != m.total)).sum())
    report(name, bad == 0, f"({len(m)} years, {bad} differ)")


CHECKS = [
    ("qcmr-q3-2026-figure-3-1.csv", lambda f: compare_exact("Figure 3.1 capacity by state", RAW / "qcmr-q3-2026-figure-3-1.csv", f)),
    ("qcmr-q3-2026-figure-3-2.csv", lambda f: compare_size_bands("Figure 3.2 size bands", RAW / "cer_size_bands_transcribed.csv", f)),
    ("qcmr-q3-2026-figure-3-6.csv", lambda f: compare_exact("Figure 3.6 retrofit shares", RAW / "qcmr-q3-2026-figure-3-6.csv", f)),
    ("sgu-battery-capacity-2011-to-present-and-totals.csv", lambda f: compare_wa("WA postcode capacity", RAW / "cer_wa_postcode_battery_capacity_kWh.csv", f)),
    ("historical-voluntary-state-data-battery-installation-small-scale-systems.csv",
     lambda f: compare_hist("Historical voluntary batteries", RAW / "cer_historical_voluntary_batteries_wa_and_national.csv", f)),
]

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__ if __doc__ else "usage: python src/00_compare_with_download.py <folder with downloaded CSV files>")
    folder = Path(sys.argv[1])
    for fname, fn in CHECKS:
        f = folder / fname
        if not f.exists():
            print(f"[SKIPPED] {fname} not found in {folder}")
            continue
        try:
            fn(f)
        except Exception as e:  # report and carry on with the other files
            print(f"[ERROR  ] {fname}: {type(e).__name__}: {e}")
