"""Step 10. Compare our numbers with figures stated in official sources (read on 20 December 2026).
  Input : results/australia_home_batteries_monthly.csv (step 1), data/raw/cer_national_monthly_from_postcode_files.csv (step 7)
  Output: results/official_benchmarks.csv
Each row: what the source says, where, what we compute, and whether they agree. The published values are typed in
here from the pages named in the `source` column; if a page changes, update the row and its date.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import pandas as pd

from common import RAW, RESULTS, load_monthly, month_label

d = load_monthly()
P = pd.read_csv(RAW / "cer_national_monthly_from_postcode_files.csv", index_col="month")
may_sep = d.loc["2026-05":"2026-09"]
over28_may_sep = (may_sep.over28 * may_sep.n).sum() / may_sep.n.sum()

rt = pd.read_csv(RAW / "qcmr-q3-2026-figure-3-6.csv")
rt.index = month_label(rt.pop("Year - Month"))
concurrent = 100 - rt["Retrofit installations"]                       # installed with new or upgraded solar PV
conc_may_sep = (concurrent.loc["2026-05":"2026-09"] * d.n.loc["2026-05":"2026-09"]).sum() / d.n.loc["2026-05":"2026-09"].sum()

QCMR = "CER Quarterly Carbon Market Report, Sept quarter 2026, consumer energy resources"
PC = "CER small-scale installation postcode data page (current to 31 Oct 2026)"
DEPT = "DCCEEW news 'Six months of the Cheaper Home Batteries Program', 15 Dec 2025"
rows = [
    # statement, source, published value, our value, tolerance, how we computed it
    ("Total capacity since program start (GWh)", QCMR, 15.3, d.MWh_national.sum() / 1000, 0.05, "sum of Figure 3.1 monthly additions"),
    ("Capacity installed in 2026, approved to end Q3 (GWh)", QCMR, 10.3, d.MWh_national.loc["2026-01":"2026-09"].sum() / 1000, 0.05, "Figure 3.1, January to September 2026"),
    ("Installations in 2026, approved to end Q3", QCMR, 340000, d.n.loc["2026-01":"2026-09"].sum(), 2000, "capacity / average size (our estimate)"),
    ("Share of installations above 28 kWh, April 2026 (%)", QCMR, 75, d.over28["2026-04"], 0.5, "Figure 3.2, 28-50 plus 50-100 bands"),
    ("Share above 28 kWh, May to September 2026 (%)", QCMR, 28, over28_may_sep, 0.5, "Figure 3.2 weighted by implied installations"),
    ("Average usable capacity, April 2026 (kWh)", QCMR, 36, d.avg_size_kWh["2026-04"], 1.0, "Figure 3.2 (report text gives 36; file gives 36.8)"),
    ("Average usable capacity, May 2026 (kWh)", QCMR, 22, d.avg_size_kWh["2026-05"], 0.5, "Figure 3.2"),
    ("Batteries installed with new or upgraded solar, April 2026 (%, 'around 45%')", QCMR, 45, concurrent["2026-04"], 1.0, "100 minus the retrofit share in Figure 3.6"),
    ("Batteries installed with new or upgraded solar, May to Sept 2026 (%, 'around 59%')", QCMR, 59, conc_may_sep, 1.0, "Figure 3.6 weighted by implied installations"),
    ("Solar battery systems installed, total to Oct 2026", PC, 582649, P.national_installations.sum(), 0, "sum of the installations file"),
    ("Solar battery systems installed in 2025", PC, 207606, P.national_installations.loc["2025-07":"2025-12"].sum(), 0, "installations file, July to December 2025"),
    ("Solar battery systems installed in 2026", PC, 375043, P.national_installations.loc["2026-01":"2026-10"].sum(), 0, "installations file, January to October 2026"),
    ("Installations since launch, as of mid-December 2025 ('over 160,000')", DEPT, 160000, d.n.loc["2025-07":"2025-11"].sum(), None, "our July to November 2025 total; must be at least the published floor"),
    ("Capacity since launch, as of mid-December 2025 ('over 3.6 GWh')", DEPT, 3.6, d.MWh_national.loc["2025-07":"2025-11"].sum() / 1000, None, "our July to November 2025 total; must be at least the published floor"),
]
out = []
for what, src, pub, ours, tol, how in rows:
    ok = (ours >= pub) if tol is None else abs(ours - pub) <= tol
    out.append(dict(statement=what, source=src, published=pub, ours=round(float(ours), 2), agrees="yes" if ok else "NO", how_we_computed=how))
R = pd.DataFrame(out)
R.to_csv(RESULTS / "official_benchmarks.csv", index=False)
print(R.drop(columns=["source", "how_we_computed"]).to_string(index=False))

# Sungrow SBR datasheet (Version 4, 2024): weight and usable energy of the seven stacks, read on 20 December 2026
usable = [6.4, 9.6, 12.8, 16.0, 19.2, 22.4, 25.6]
weight = [89, 114, 147, 180, 213, 246, 279]
kg_per_kwh = [w / u for w, u in zip(weight, usable)]
print("\nSungrow SBR kg per usable kWh:", [round(x, 2) for x in kg_per_kwh], "min", round(min(kg_per_kwh), 2), "max", round(max(kg_per_kwh), 2))
