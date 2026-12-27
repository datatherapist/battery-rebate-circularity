"""Step 16. The postcode test specified in the manuscript (Data and methods, "Postcode test").
  usage: python src/16_postcode_test.py [<folder holding the downloaded postcode CSV files>]
  Input : data/raw/cer_postcode_windows.csv (built from the regulator's two postcode files, current to 31 October 2026,
          when a folder is given; committed so that the test runs without the large downloads)
  Output: results/postcode_test.csv (every specification), results/numbers_16.json

Specification, as written in the manuscript before the test was run:
  For each postcode, the change in log average size between February-March 2026 and May-August 2026 is regressed on the
  postcode's average size in July to November 2025, with state fixed effects and standard errors clustered by state.
  Prediction: the slope is negative. A negative slope also arises from regression to the mean, so the same regression is
  run for a period with no rule change (July-September against October-December 2025), and the policy slope must be more
  negative than the placebo slope, with a 95% interval that excludes it.
Choices that the specification left open, made before looking at any slope, and shown as sensitivities:
  - a postcode enters only if it has at least 20 installations in every window used (10 and 40 are shown);
  - average size is capacity divided by installations in the window, and the regressor is in units of 10 kWh;
  - the difference between the policy and placebo slopes comes from one stacked regression with state-by-period fixed
    effects, clustered by state.
One rule was added after the first run, for a reason that does not depend on the result: a state with fewer than five
qualifying postcodes (the Northern Territory has one) is dropped, because a cluster with a single observation and its
own fixed effect carries no information. That leaves seven states.
Two features to read with care. (1) With seven states, cluster-robust standard errors are unreliable. The t distribution
has 6 degrees of freedom and a wild cluster bootstrap (Webb weights, restricted null, 9,999 draws) is shown beside it;
the bootstrap is the safer guide. (2) The placebo outcome windows overlap the baseline window (July-November 2025),
because the files start in July 2025 and nothing earlier exists. The sign of the bias that this causes is not known in
advance (the regressor shares months with both outcome windows). Two exploratory variants, added after the main result,
address it: a placebo that does not overlap (regressor from July-August 2025, outcome September-October against
November-December 2025), and a variant that takes the regressor from the first window of each pair.
The 30 November 2026 workbook holds capacity only, so installations, and therefore average size by postcode, are taken
from the 31 October files for both series.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd
from scipy import stats

from common import RAW, RESULTS, SEED, save_numbers

WINDOWS = {                                                  # name: (first month, last month)
    "pre": ("2025-07", "2025-11"),                           # baseline average size, before the announcement
    "A": ("2026-02", "2026-03"),                             # before the tiers, after the announcement
    "B": ("2026-05", "2026-08"),                             # after the tiers; September is left out as incomplete
    "p1": ("2025-07", "2025-09"),                            # placebo, first window
    "p2": ("2025-10", "2025-12"),                            # placebo, second window
    "q0": ("2025-07", "2025-08"),                            # exploratory non-overlapping placebo: regressor window
    "q1": ("2025-09", "2025-10"),                            #   outcome, first window
    "q2": ("2025-11", "2025-12"),                            #   outcome, second window
}
MIN_INSTALLS = 20
MIN_POSTCODES_PER_STATE = 5
BOOT_DRAWS = 9999


def state_of(code):
    # State from the four-digit postcode (Australia Post ranges; PO-box ranges included)
    n = int(code)
    if 200 <= n <= 299 or 2600 <= n <= 2618 or 2900 <= n <= 2920: return "ACT"
    if 800 <= n <= 999: return "NT"
    if 1000 <= n <= 2599 or 2619 <= n <= 2899 or 2921 <= n <= 2999: return "NSW"
    if 3000 <= n <= 3999 or 8000 <= n <= 8999: return "VIC"
    if 4000 <= n <= 4999 or 9000 <= n <= 9999: return "QLD"
    if 5000 <= n <= 5999: return "SA"
    if 6000 <= n <= 6999: return "WA"
    if 7000 <= n <= 7999: return "TAS"
    return None


def postcode_table(path, key):
    t = pd.read_csv(path, dtype=str)
    t = t[t.iloc[:, 0].str.strip().str.fullmatch(r"\d{4}")].copy()
    t.index = t.iloc[:, 0].str.strip()
    X = t.iloc[:, 1:].apply(lambda s: pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce"))
    X = X[[c for c in X.columns if key in c and not c.startswith("Total")]]
    X.columns = pd.to_datetime([c[:8] for c in X.columns], format="%b %Y").strftime("%Y-%m")
    return X


def build_windows(folder):
    cap = postcode_table(Path(folder) / "sgu-battery-capacity-2011-to-present-and-totals.csv", "Usable capacity")
    ins = postcode_table(Path(folder) / "sgu-battery-installations-2011-to-present-and-totals.csv", "Installation Quantity")
    out = pd.DataFrame(index=cap.index.intersection(ins.index))
    out.index.name = "postcode"
    out["state"] = [state_of(c) for c in out.index]
    for name, (a, b) in WINDOWS.items():
        cols = [c for c in cap.columns if a <= c <= b]
        out[f"cap_{name}"] = cap.loc[out.index, cols].sum(axis=1).round(3)
        out[f"ins_{name}"] = ins.loc[out.index, cols].sum(axis=1)
    out.to_csv(RAW / "cer_postcode_windows.csv")
    print(f"wrote {RAW / 'cer_postcode_windows.csv'}: {len(out)} postcodes, "
          f"{out.state.isna().sum()} without a state")
    return out


# ---- regression with clustered standard errors ------------------------------------------------------
def design(x, fe_groups, extra=None):
    cols = [x] + ([] if extra is None else extra)
    D = pd.get_dummies(pd.Series(fe_groups), dtype=float)
    return np.column_stack(cols + [D.values]), D.shape[1]


def ols_cluster(y, X, cl, w=None, j=0):
    # Coefficient j, CR1 cluster-robust standard error and p value (t, G-1 df). w: observation weights.
    sw = np.ones(len(y)) if w is None else np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    A = np.linalg.pinv(Xw.T @ Xw)
    b = A @ Xw.T @ yw
    u = yw - Xw @ b
    G = len(np.unique(cl))
    N, K = Xw.shape
    meat = np.zeros((K, K))
    for g in np.unique(cl):
        s = Xw[cl == g].T @ u[cl == g]
        meat += np.outer(s, s)
    V = A @ meat @ A * (G / (G - 1)) * ((N - 1) / (N - K))
    se = float(np.sqrt(V[j, j]))
    t = b[j] / se
    return float(b[j]), se, float(2 * stats.t.sf(abs(t), G - 1)), G, N


def wild_p(y, X, cl, j=0, w=None, draws=BOOT_DRAWS, seed=SEED + 16):
    # Wild cluster bootstrap-t, restricted null (coefficient j = 0), Webb six-point weights. Returns the p value.
    sw = np.ones(len(y)) if w is None else np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    keep = [k for k in range(X.shape[1]) if k != j]
    Xr = Xw[:, keep]
    br = np.linalg.pinv(Xr.T @ Xr) @ Xr.T @ yw
    fit_r, u_r = Xr @ br, yw - Xr @ br
    A = np.linalg.pinv(Xw.T @ Xw)
    P = A @ Xw.T
    G_ids = np.unique(cl)
    G, N, K = len(G_ids), Xw.shape[0], Xw.shape[1]
    adj = (G / (G - 1)) * ((N - 1) / (N - K))
    idx = [np.where(cl == g)[0] for g in G_ids]
    webb = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])
    rng = np.random.default_rng(seed)

    def t_stat(Y):                                                         # Y: N x B (already weighted)
        B = P @ Y
        U = Y - Xw @ B
        c = np.zeros(Y.shape[1])
        for ii in idx:
            s = A[j] @ (Xw[ii].T @ U[ii])                                  # B values, row j of A times the score
            c += s ** 2
        return B[j] / np.sqrt(adj * c)

    t_obs = t_stat(yw[:, None])[0]
    tb = []
    for start in range(0, draws, 1000):
        m = min(1000, draws - start)
        W = webb[rng.integers(0, 6, size=(G, m))]
        Wn = np.empty((N, m))
        for gi, ii in enumerate(idx):
            Wn[ii] = W[gi]
        tb.append(t_stat(fit_r[:, None] + Wn * u_r[:, None]))
    tb = np.concatenate(tb)
    return float((np.abs(tb) >= abs(t_obs) - 1e-12).mean())


def run_spec(df, label, min_installs=MIN_INSTALLS, weighted=False, log_x=False, fixed_effects=True,
             policy=("pre", "A", "B"), placebo=("pre", "p1", "p2")):
    # policy / placebo: (window of the regressor, first window of the outcome, second window of the outcome)
    used = sorted(set(policy) | set(placebo))
    keep = (df[[f"ins_{k}" for k in used]] >= min_installs).all(axis=1) & df.state.notna()
    keep &= df.state.map(df[keep].state.value_counts()).fillna(0) >= MIN_POSTCODES_PER_STATE
    d = df[keep].copy()
    size = {k: d[f"cap_{k}"] / d[f"ins_{k}"] for k in used}
    y_pol = np.log(size[policy[2]]) - np.log(size[policy[1]])
    y_pla = np.log(size[placebo[2]]) - np.log(size[placebo[1]])
    tf = (lambda s: np.log(s)) if log_x else (lambda s: s / 10.0)
    x_pol, x_pla = tf(size[policy[0]]).values, tf(size[placebo[0]]).values
    st = d.state.values
    w_pol = (d[f"ins_{policy[1]}"] + d[f"ins_{policy[2]}"]).values if weighted else None
    w_pla = (d[f"ins_{placebo[1]}"] + d[f"ins_{placebo[2]}"]).values if weighted else None
    out = []
    fe = st if fixed_effects else np.zeros(len(d), dtype=int)

    def one(y, x, w):
        X, _ = design(x, fe)
        b, se, p, G, N = ols_cluster(y.values, X, st, w)
        pw = wild_p(y.values, X, st, 0, w)
        ci = (b - stats.t.ppf(.975, G - 1) * se, b + stats.t.ppf(.975, G - 1) * se)
        return b, se, ci, p, pw, N

    for name, y, x, w in (("policy", y_pol, x_pol, w_pol), ("placebo", y_pla, x_pla, w_pla)):
        b, se, ci, p, pw, N = one(y, x, w)
        out.append(dict(specification=label, estimate=name, slope=b, se=se, ci_low=ci[0], ci_high=ci[1],
                        p_cluster_t=p, p_wild_bootstrap=pw, postcodes=N))
    # stacked regression: slope_policy - slope_placebo, state-by-period fixed effects
    y = np.concatenate([y_pol.values, y_pla.values])
    x = np.concatenate([x_pol, x_pla])
    per = np.concatenate([np.ones(len(d)), np.zeros(len(d))])
    grp = np.concatenate([st, st])
    w = None if not weighted else np.concatenate([w_pol, w_pla])
    fe2 = np.array([f"{s}|{p:.0f}" for s, p in zip(grp, per)]) if fixed_effects else per.astype(int)
    X, _ = design(x * per, fe2, extra=[x])                                  # column 0: policy minus placebo slope
    b, se, p, G, N = ols_cluster(y, X, grp, w, 0)
    pw = wild_p(y, X, grp, 0, w)
    t = stats.t.ppf(.975, G - 1)
    out.append(dict(specification=label, estimate="policy minus placebo", slope=b, se=se, ci_low=b - t * se,
                    ci_high=b + t * se, p_cluster_t=p, p_wild_bootstrap=pw, postcodes=len(d)))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    df = build_windows(sys.argv[1]) if len(sys.argv) == 2 else pd.read_csv(RAW / "cer_postcode_windows.csv", dtype={"postcode": str}, index_col="postcode")
    rows = []
    rows += run_spec(df, "main: at least 20 installations in each window")
    rows += run_spec(df, "at least 10 installations", min_installs=10)
    rows += run_spec(df, "at least 40 installations", min_installs=40)
    rows += run_spec(df, "weighted by installations", weighted=True)
    rows += run_spec(df, "regressor in logs", log_x=True)
    rows += run_spec(df, "no state fixed effects", fixed_effects=False)
    rows += run_spec(df, "exploratory: regressor from the first window of each pair",
                     policy=("A", "A", "B"), placebo=("p1", "p1", "p2"))
    rows += run_spec(df, "exploratory: placebo that does not overlap the regressor window",
                     policy=("pre", "A", "B"), placebo=("q0", "q1", "q2"))
    R = pd.DataFrame(rows)
    R.round(6).to_csv(RESULTS / "postcode_test.csv", index=False)
    print(R.round(4).to_string(index=False))
    keep = (df[[f"ins_{k}" for k in ("pre", "A", "B", "p1", "p2")]] >= MIN_INSTALLS).all(axis=1) & df.state.notna()
    keep &= df.state.map(df[keep].state.value_counts()).fillna(0) >= MIN_POSTCODES_PER_STATE
    print("\nStates in the main sample:", df[keep].state.value_counts().to_dict())
    m = R[R.specification.str.startswith("main")].set_index("estimate")
    num = {"n_postcodes_total": len(df), "n_postcodes_main": int(keep.sum()), "n_states": int(df[keep].state.nunique())}
    for est, tag in (("policy", "pol"), ("placebo", "pla"), ("policy minus placebo", "diff")):
        for col, nm in (("slope", "slope"), ("ci_low", "lo"), ("ci_high", "hi"), ("p_cluster_t", "p_t"), ("p_wild_bootstrap", "p_wild")):
            num[f"postcode_{tag}_{nm}"] = float(m.loc[est, col])
    save_numbers("16", num)
