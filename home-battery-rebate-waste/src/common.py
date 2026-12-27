# Shared helpers for the analysis scripts.
import json
from math import gamma
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
RESULTS.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

SEED = 20261217      # fixed random seed for every Monte Carlo draw
N_DRAWS = 50000      # draws for extra capacity, carbon and weight
M_DRAWS = 10000      # draws for the retirement model


def month_label(s):
    # Regulator format "2025 - Jul" -> "2025-07"
    return pd.to_datetime(s, format="%Y - %b").dt.strftime("%Y-%m")


def ols(X, y, L=2):
    # Ordinary least squares with Newey-West (HAC) standard errors, L lags,
    # and the small-sample factor n/(n-k). Returns coefficients, standard
    # errors, residuals and residual degrees of freedom.
    b = np.linalg.solve(X.T @ X, X.T @ y)
    e = y - X @ b
    Xi = np.linalg.inv(X.T @ X)
    n, k = X.shape
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S += w * (G + G.T)
    V = Xi @ S @ Xi * n / (n - k)
    return b, np.sqrt(np.diag(V)), e, n - k


def prof(t, w, L, k):
    # Weibull retirement profile. t: install time of each monthly cohort
    # (decimal years), w: capacity of each cohort (GWh), L: mean life (years),
    # k: Weibull shape. Returns calendar years 2026..2060 and the capacity
    # (GWh) retiring in each.
    lam = L / gamma(1 + 1 / k)
    F = lambda a: 1 - np.exp(-(np.clip(a, 0, None) / lam) ** k)
    y = np.arange(2026, 2061)
    return y, np.array([(w * (F(Y + 1 - t) - F(Y - t))).sum() for Y in y])


def s3(x):
    # median, 2.5th and 97.5th percentile
    return [round(float(v), 3) for v in np.percentile(x, [50, 2.5, 97.5])]


def load_monthly():
    d = pd.read_csv(RESULTS / "australia_home_batteries_monthly.csv", index_col=0)
    d["n"] = d.MWh_national * 1000 / d.avg_size_kWh          # implied installations
    d["over28"] = d.pct_28_50kWh + d.pct_50_100kWh             # share above 28 kWh (%)
    return d


def save_numbers(tag, numbers):
    # Key numbers of a script, read later by 06_check_paper_numbers.py
    clean = {k: (None if v is None else float(v)) for k, v in numbers.items()}
    (RESULTS / f"numbers_{tag}.json").write_text(json.dumps(clean, indent=1))
