"""Step 8. Cross-check the regulator's September-quarter report against its later postcode files,
and test how much the manuscript's results move if the later numbers are used.
  Input : results/australia_home_batteries_monthly.csv (step 1)
          data/raw/cer_national_monthly_from_postcode_files.csv (step 7, current to 31 October 2026)
  Output: results/cross_check_postcode_vs_report.csv, results/sensitivity_postcode_snapshot.csv
Nothing in the manuscript is changed by this step; it only reports how large the differences are.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import M_DRAWS, N_DRAWS, RAW, RESULTS, SEED, load_monthly, prof

d = load_monthly()
P = pd.read_csv(RAW / "cer_national_monthly_from_postcode_files.csv", index_col="month")

# ---- 1. Month-by-month comparison (the 15 months in the report) -----------------------------------
X = pd.DataFrame({
    "report_MWh": d.MWh_national,
    "postcode_files_MWh": P.national_usable_MWh.loc[d.index],
    "installs_implied_by_report": d.n,
    "installs_in_postcode_files": P.national_installations.loc[d.index],
    "avg_size_report_kWh": d.avg_size_kWh,
})
X["avg_size_postcode_files_kWh"] = X.postcode_files_MWh * 1000 / X.installs_in_postcode_files
X["capacity_revision_pct"] = (X.postcode_files_MWh / X.report_MWh - 1) * 100
X["installs_error_pct"] = (X.installs_implied_by_report / X.installs_in_postcode_files - 1) * 100
X["avg_size_difference_kWh"] = X.avg_size_report_kWh - X.avg_size_postcode_files_kWh
X.round(2).to_csv(RESULTS / "cross_check_postcode_vs_report.csv")
print(X.round(1).to_string())

# ---- 2. Sensitivity: same Monte Carlo as step 4, with the later numbers ---------------------------
pre = d.loc["2025-12":"2026-04"]
n_true = P.national_installations.loc[pre.index].values
months_all = P.index                                              # July 2025 to October 2026 (16 months)
w_base = d.MWh_national.values / 1000
t_base = 2025.5 + np.arange(15) / 12 + 1 / 24
w_new = P.national_usable_MWh.values / 1000
t_new = 2025.5 + np.arange(len(P)) / 12 + 1 / 24

rng = np.random.default_rng(SEED)                                 # same draw order as step 4
N, M = N_DRAWS, M_DRAWS
bm_lo, bm_hi = d.avg_size_kWh.loc["2026-05":"2026-09"].agg(["min", "max"])
sg = np.log(69 / 54) / (2 * 1.645)
bm = rng.uniform(bm_lo, bm_hi, N)
cf = np.exp(rng.normal(np.log(62), sg, N))
kg = rng.uniform(10.9, 13.9, N)
L = rng.uniform(10, 15, N)
k = rng.uniform(3, 6, N)


def extra(n):
    return ((pre.avg_size_kWh.values[None] - bm[:, None]) * n[None]).sum(1) / 1e6


def retirement(w, t):
    pk = np.empty(M); py = np.empty(M)
    for i in range(M):
        y, A = prof(t, w, L[i], k[i]); pk[i] = A.max(); py[i] = y[A.argmax()]
    return pk, py


def med(x):
    return float(np.median(x))


rows = []
for label, w, t, n in (("report as used in the manuscript (15 months to Sept 2026)", w_base, t_base, pre.n.values),
                       ("postcode files, same 15 months", w_new[:15], t_new[:15], n_true),
                       ("postcode files, 16 months to Oct 2026 (Oct incomplete)", w_new, t_new, n_true)):
    ex = extra(n); tot = w.sum(); pk, py = retirement(w, t)
    rows.append({"version": label, "total_GWh": tot, "extra_capacity_GWh": med(ex),
                 "extra_MtCO2e": med(ex * cf / 1e3), "extra_kt": med(ex * kg),
                 "fleet_MtCO2e": med(tot * cf / 1e3), "fleet_kt": med(tot * kg),
                 "peak_kt_per_year": med(pk * kg[:M]), "peak_year": med(py)})
S = pd.DataFrame(rows)
S.round(3).to_csv(RESULTS / "sensitivity_postcode_snapshot.csv", index=False)
print("\n", S.round(2).to_string(index=False))
