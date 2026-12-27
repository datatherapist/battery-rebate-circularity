"""Step 11. Battery weight per usable kWh for the leading products, and how much our mass assumption matters.
  Input : data/raw/battery_product_specs.csv (typed from manufacturers' datasheets; see its `source` and `status` columns),
          results/australia_home_batteries_monthly.csv (step 1)
  Output: results/battery_kg_per_kwh_by_brand.csv, results/mass_sensitivity.csv
The manuscript draws battery mass uniformly between 10.9 and 13.9 kg per usable kWh (the Sungrow SBR range).
Here we also draw (a) uniformly across the full range seen in the datasheets read, and (b) from a mixture that
picks one of four brands with equal probability and then draws uniformly inside that brand's range.
Brand shares in Australia are NOT published by the regulator, so equal weights are only a placeholder.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import M_DRAWS, N_DRAWS, RAW, RESULTS, SEED, load_monthly, prof

S = pd.read_csv(RAW / "battery_product_specs.csv")
S["kg_per_usable_kWh"] = S.weight_kg / S.usable_kWh
B = S.groupby("brand").kg_per_usable_kWh.agg(["min", "max"]).round(2)
B["products"] = S.groupby("brand").size()
B["status"] = S.groupby("brand").status.first()
B.to_csv(RESULTS / "battery_kg_per_kwh_by_brand.csv")
print(B.to_string())

d = load_monthly()
pre = d.loc["2025-12":"2026-04"]
w = d.MWh_national.values / 1000
tot = w.sum()
t0 = 2025.5 + np.arange(15) / 12 + 1 / 24

rng = np.random.default_rng(SEED)                       # same draw order as step 4
N, M = N_DRAWS, M_DRAWS
bm_lo, bm_hi = d.avg_size_kWh.loc["2026-05":"2026-09"].agg(["min", "max"])
bm = rng.uniform(bm_lo, bm_hi, N)
cf = np.exp(rng.normal(np.log(62), np.log(69 / 54) / (2 * 1.645), N))
kg_base = rng.uniform(10.9, 13.9, N)
L = rng.uniform(10, 15, N)
k = rng.uniform(3, 6, N)
ex = ((pre.avg_size_kWh.values[None] - bm[:, None]) * pre.n.values[None]).sum(1) / 1e6
pk = np.array([prof(t0, w, L[i], k[i])[1].max() for i in range(M)])

four = ["Sungrow", "Fox ESS", "GoodWe", "Sigenergy"]
lo = B.loc[four, "min"].values; hi = B.loc[four, "max"].values
rng2 = np.random.default_rng(SEED + 1)
pick = rng2.integers(0, 4, N)
scenarios = {
    "manuscript: uniform 10.9-13.9 (Sungrow only)": kg_base,
    f"full range seen in datasheets: uniform {B['min'].min():.1f}-{B['max'].max():.1f}": rng2.uniform(B["min"].min(), B["max"].max(), N),
    "mixture of 4 brands, equal weights (placeholder)": rng2.uniform(lo[pick], hi[pick]),
    "Fox ESS range only (lightest)": rng2.uniform(*B.loc["Fox ESS", ["min", "max"]], N),
    "GoodWe range only (heaviest)": rng2.uniform(*B.loc["GoodWe", ["min", "max"]], N),
}
rows = []
for name, kg in scenarios.items():
    p = np.percentile
    rows.append({"mass_assumption": name, "mean_kg_per_kWh": kg.mean(), "fleet_kt_median": np.median(tot * kg),
                 "fleet_kt_low_2.5": p(tot * kg, 2.5), "fleet_kt_high_97.5": p(tot * kg, 97.5),
                 "extra_kt_median": np.median(ex * kg), "peak_kt_per_year_median": np.median(pk * kg[:M])})
R = pd.DataFrame(rows).round(2)
R.to_csv(RESULTS / "mass_sensitivity.csv", index=False)
print("\n", R.to_string(index=False))
