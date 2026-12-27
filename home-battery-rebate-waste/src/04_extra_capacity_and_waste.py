# Step 4. Extra capacity, carbon, weight and the timing of retirements (Monte Carlo).
#   Input : results/australia_home_batteries_monthly.csv (step 1)
#   Output: results/paper_monte_carlo_results.csv (Table 1 and the timing results),
#           retirement_scenarios_fixed.csv, retirement_curves_12y.csv,
#           waste_kt_by_year.csv, numbers_04.json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import re

import numpy as np
import pandas as pd

from common import M_DRAWS, N_DRAWS, RESULTS, SEED, load_monthly, prof, s3, save_numbers

d = load_monthly()
pre = d.loc["2025-12":"2026-04"]                    # the five months before the change
w = d.MWh_national.values / 1000                    # GWh in each of the 15 monthly cohorts
tot = w.sum()
t0 = 2025.5 + np.arange(15) / 12 + 1 / 24           # cohort mid-month, decimal years
tl = 2025.5 + np.arange(54) / 12 + 1 / 24           # 54 even cohorts, July 2025 to December 2029

# ---- Fixed-parameter retirement scenarios (sensitivity table) -------------------
rows = []
for L in (10, 12, 15):
    for k in (4, 8):
        y, A = prof(t0, w, L, k)
        _, U = prof(t0, np.full(15, tot / 15), L, k)
        _, S = prof(tl, np.full(54, tot / 54), L, k)
        rows.append(dict(mean_life_years=L, weibull_shape=k, peak_actual_GWh=A.max(), peak_year_actual=y[A.argmax()],
                         peak_even_15_months_GWh=U.max(), peak_year_even_15=y[U.argmax()],
                         peak_even_to_2029_GWh=S.max(), peak_year_even_2029=y[S.argmax()]))
pd.DataFrame(rows).round(3).to_csv(RESULTS / "retirement_scenarios_fixed.csv", index=False)
print(pd.DataFrame(rows).round(2).to_string(index=False))

# ---- Monte Carlo -----------------------------------------------------------------
# Benchmark size without the earlier rules: uniform between the lowest and highest monthly
# average size from May to September 2026. Cell carbon footprint: lognormal, median 62 kg CO2e/kWh,
# 90% interval 54-69 (Peiseler et al. 2024). Battery weight: uniform 10.9-13.9 kg/kWh (datasheet range).
# Mean life: uniform 10-15 years. Weibull shape: uniform 3-6.
rng = np.random.default_rng(SEED)
N, M = N_DRAWS, M_DRAWS
bm_lo, bm_hi = d.avg_size_kWh.loc["2026-05":"2026-09"].agg(["min", "max"])
sg = np.log(69 / 54) / (2 * 1.645)
bm = rng.uniform(bm_lo, bm_hi, N)
ex = ((pre.avg_size_kWh.values[None] - bm[:, None]) * pre.n.values[None]).sum(1) / 1e6   # extra GWh
cf = np.exp(rng.normal(np.log(62), sg, N))
kg = rng.uniform(10.9, 13.9, N)
L = rng.uniform(10, 15, N)
k = rng.uniform(3, 6, N)
pk = np.empty(M); py = np.empty(M); pu = np.empty(M); ps = np.empty(M); ys = np.empty(M)
dens = np.empty((M, 35))
for i in range(M):
    y, A = prof(t0, w, L[i], k[i]); dens[i] = A; pk[i] = A.max(); py[i] = y[A.argmax()]
    _, U = prof(t0, np.full(15, tot / 15), L[i], k[i]); pu[i] = U.max()
    _, S = prof(tl, np.full(54, tot / 54), L[i], k[i]); ps[i] = S.max(); ys[i] = y[S.argmax()]

table = [
    ("Extra capacity GWh", s3(ex)),
    ("Extra share of Dec-Apr %", s3(ex * 1e3 / pre.MWh_national.sum() * 100)),
    ("Extra share of total %", s3(ex / tot * 100)),
    ("Extra MtCO2e", s3(ex * cf / 1e3)),
    ("Extra kt", s3(ex * kg)),
    ("Fleet MtCO2e", s3(tot * cf / 1e3)),
    ("Fleet kt", s3(tot * kg)),
    ("Peak GWh/yr", s3(pk)),
    ("Peak kt/yr", s3(pk * kg[:M])),
    ("Peak year", s3(py)),
    ("Pre-deadline purchasing vs even 15mo peak %", s3((pk / pu - 1) * 100)),
    ("Spread to 2029 peak change %", s3((ps / pk - 1) * 100)),
    ("Spread peak delay yr", s3(ys - py)),
    ("Peak kt if extra removed", s3(pk * kg[:M] * (1 - ex[:M] / tot))),
]
pd.DataFrame([(n, *v) for n, v in table], columns=["quantity", "median", "low_2.5", "high_97.5"]).to_csv(
    RESULTS / "paper_monte_carlo_results.csv", index=False)
for n, v in table:
    print(f"{n:32s} {v[0]:9.3f}  ({v[1]:.3f} to {v[2]:.3f})")
print(f"benchmark size range {bm_lo}-{bm_hi} kWh; total {tot:.3f} GWh; "
      f"5/50/95th percentile of carbon footprint {np.percentile(cf, [5, 50, 95]).round(1)}")

# ---- Series behind Figure 2 -------------------------------------------------------
y, A = prof(t0, w, 12, 4)
_, U = prof(t0, np.full(15, tot / 15), 12, 4)
_, S = prof(tl, np.full(54, tot / 54), 12, 4)
pd.DataFrame({"year": y, "as_installed_GWh": A, "even_15_months_GWh": U, "even_to_2029_GWh": S}).round(5).to_csv(
    RESULTS / "retirement_curves_12y.csv", index=False)
lo, md, hi = np.percentile(dens * kg[:M, None], [2.5, 50, 97.5], axis=0)
pd.DataFrame({"year": y, "waste_kt_low_2.5": lo, "waste_kt_median": md, "waste_kt_high_97.5": hi}).round(4).to_csv(
    RESULTS / "waste_kt_by_year.csv", index=False)

num = {}
for n, v in table:
    key = re.sub(r"\W+", "_", n.lower()).strip("_")
    num[key + "_med"], num[key + "_lo"], num[key + "_hi"] = v
save_numbers("04", num)
