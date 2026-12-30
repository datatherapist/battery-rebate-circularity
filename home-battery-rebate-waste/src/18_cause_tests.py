"""Step 18. Further checks on cause, added after the first postcode test (steps 3 and 16).
  Input : results/australia_home_batteries_monthly.csv (step 1), data/raw/cer_postcode_windows.csv (step 16)
  Output: results/placebo_break_dates.csv, postcode_permutation.csv, postcode_by_state.csv, numbers_18.json

Every state changed its rules on the same day, so no untreated group exists and cause cannot be proved. These checks
ask whether the pattern could be produced by something other than the rule change, using only data already in the
repository. All three were added after the main results were seen and are exploratory.

A. Placebo break dates (national series). The segmented regression of step 3 is refitted with the break moved to every
   month that leaves at least three months on each side (step only, same trend before and after, Newey-West errors with
   two lags). If the May 2026 break is the one the rule change caused, it should give the largest step. A second check
   uses only the ten months before May 2026, where no rule changed except the January flat cut, and shows how large a
   step appears at other dates. With ten candidate dates the smallest p value that ranking can give is 0.1, so this is a
   description, not a test at the 5% level.

B. Permutation test of the postcode slope. The difference between the policy and placebo slopes of step 16 equals the
   slope of d = (policy change) - (placebo change) on the baseline size x within state, when x is the same in both
   periods. Under the null that d is unrelated to x within a state, x can be shuffled among the postcodes of its own
   state. The p value is the share of 19,999 shuffles whose slope is at least as large in absolute value. It does not
   rely on the number of states, but it treats postcodes in a state as exchangeable and so ignores spatial
   correlation; a second version shuffles within the first two digits of the postcode inside each state, which holds
   local installer and market effects fixed. Three designs: (1) the specification of step 16; (2) a design added here
   in which the baseline size comes from July-August 2025 and the placebo outcome windows (September-October against
   November-December 2025) do not overlap it; (3) the same for postcodes with at least 10 and 40 installations.

C. Consistency across states. The slope of d on x is estimated inside each state, and the number of states with a
   negative slope is counted (exact sign test). Leave-one-state-out slopes show whether one state drives the result.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd
from scipy import stats

from common import RAW, RESULTS, SEED, load_monthly, ols, save_numbers

num = {}

# ---- A. Placebo break dates --------------------------------------------------------------------------------
d = load_monthly()
T = np.arange(15.)
MONTHS = list(d.index)


def step_fit(y, T_, k, slope_change=False):
    post = (T_ >= k).astype(float)
    cols = [np.ones(len(T_)), T_, post] + ([(T_ - k) * post] if slope_change else [])
    X = np.column_stack(cols)
    b, se, e, df = ols(X, y)
    return b[2], se[2], b[2] / se[2], df


rows = []
for outcome, col in (("average size (kWh)", "avg_size_kWh"), ("share above 28 kWh (pp)", "over28")):
    y = d[col].values
    for k in range(3, 13):
        s, se, t, df = step_fit(y, T, k)
        s2 = se2 = t2 = np.nan
        if 15 - k >= 4 and k >= 4:
            s2, se2, t2, _ = step_fit(y, T, k, True)
        rows.append(dict(outcome=outcome, sample="all 15 months", break_month=MONTHS[k], step=s, se=se, t=t,
                         step_with_slope_change=s2, t_with_slope_change=t2))
    for k in range(3, 8):                                    # ten months before May 2026 only (July 2025 - April 2026)
        s, se, t, df = step_fit(y[:10], T[:10], k)
        rows.append(dict(outcome=outcome, sample="before May 2026 only", break_month=MONTHS[k], step=s, se=se, t=t,
                         step_with_slope_change=np.nan, t_with_slope_change=np.nan))
PB = pd.DataFrame(rows)
PB.round(3).to_csv(RESULTS / "placebo_break_dates.csv", index=False)
print(PB.round(2).to_string(index=False))
a = PB[(PB.outcome == "average size (kWh)") & (PB["sample"] == "all 15 months")].reset_index(drop=True)
best = a.loc[a.t.abs().idxmax()]
pre = PB[(PB.outcome == "average size (kWh)") & (PB["sample"] == "before May 2026 only")]
may = a[a.break_month == "2026-05"].iloc[0]
num.update(placebo_best_break_is_may=float(best.break_month == "2026-05"), placebo_may_step=may.step, placebo_may_t=may.t,
           placebo_rank_of_may_by_abs_t=float((a.t.abs() > abs(may.t)).sum() + 1), placebo_n_candidates=float(len(a)),
           placebo_pre_max_abs_step=pre.step.abs().max(), placebo_pre_max_abs_t=pre.t.abs().max(),
           placebo_pre_most_negative_step=pre.step.min())
print("\nBest break month (size):", best.break_month, "| May rank:", num["placebo_rank_of_may_by_abs_t"], "of", len(a))

# ---- B and C. Postcode permutation test ------------------------------------------------------------------
df = pd.read_csv(RAW / "cer_postcode_windows.csv", dtype={"postcode": str}, index_col="postcode")
MIN_PC_STATE = 5
B = 19999
rng = np.random.default_rng(SEED + 18)


def sample(df, need, min_installs):
    keep = (df[[f"ins_{k}" for k in need]] >= min_installs).all(axis=1) & df.state.notna()
    keep &= df.state.map(df[keep].state.value_counts()).fillna(0) >= MIN_PC_STATE
    return df[keep].copy()


def within(v, g):
    # subtract the group mean
    s = pd.Series(v).groupby(g).transform("mean").values
    return v - s


def slope_fe(x, y, g):
    xt, yt = within(x, g), within(y, g)
    return float((xt * yt).sum() / (xt ** 2).sum())


def perm_slopes(x, y, g, n, rng):
    # Shuffle x inside each group n times; slope of y on x with group fixed effects for each shuffle.
    codes, _ = pd.factorize(g)
    cnt = np.bincount(codes).astype(float)
    yt = y - (np.bincount(codes, weights=y) / cnt)[codes]
    members = [np.where(codes == c)[0] for c in range(codes.max() + 1)]
    out = np.empty(n)
    for i in range(n):
        xs = x.copy()
        for idx in members:
            xs[idx] = x[rng.permutation(idx)]
        xt = xs - (np.bincount(codes, weights=xs) / cnt)[codes]
        out[i] = (xt * yt).sum() / (xt ** 2).sum()
    return out


def design(df, label, need_reg, pol, pla, min_installs=20, block=None):
    """pol = (first window, second window) of the policy outcome, pla = same for the placebo; need_reg = window of x."""
    s = sample(df, [need_reg, pol[0], pol[1], pla[0], pla[1]], min_installs)
    size = lambda w: s[f"cap_{w}"] / s[f"ins_{w}"]
    x = (size(need_reg) / 10.0).values
    y_pol = (np.log(size(pol[1])) - np.log(size(pol[0]))).values
    y_pla = (np.log(size(pla[1])) - np.log(size(pla[0]))).values
    dd = y_pol - y_pla
    g = s.state.values if block is None else (s.state + "|" + s.index.str[:2]).values
    if block is not None:                                    # keep blocks with at least five postcodes
        cnt = pd.Series(g).map(pd.Series(g).value_counts()).values
        m = cnt >= 5
        x, dd, g, y_pol, y_pla, s = x[m], dd[m], g[m], y_pol[m], y_pla[m], s[m]
    b = slope_fe(x, dd, g)
    bp = slope_fe(x, y_pol, g)
    bq = slope_fe(x, y_pla, g)
    null = perm_slopes(x, dd, g, B, rng)
    p = (1 + (np.abs(null) >= abs(b) - 1e-12).sum()) / (1 + B)
    return dict(design=label, postcodes=len(x), groups=int(pd.Series(g).nunique()), policy_slope=bp, placebo_slope=bq,
                difference=b, permutation_p=p, null_sd=float(null.std()), perm_2_5=float(np.percentile(null, 2.5)),
                perm_97_5=float(np.percentile(null, 97.5))), s, x, dd, g


results = []
r1, s1, x1, d1, g1 = design(df, "step 16 design: baseline Jul-Nov 2025; placebo Jul-Sep vs Oct-Dec 2025; shuffled within state",
                            "pre", ("A", "B"), ("p1", "p2"))
results.append(r1)
r1b, *_ = design(df, "step 16 design, shuffled within state and two-digit postcode block", "pre", ("A", "B"), ("p1", "p2"),
                 block=True)
results.append(r1b)
# check that the slope of d on x equals the stacked estimate of step 16
chk = pd.read_csv(RESULTS / "postcode_test.csv")
ref = float(chk[(chk.specification.str.startswith("main")) & (chk.estimate == "policy minus placebo")].slope.iloc[0])
assert abs(r1["difference"] - ref) < 1e-6, (r1["difference"], ref)
assert r1["postcodes"] == 990

# non-overlapping design: baseline Jul-Aug 2025, placebo outcome Sep-Oct vs Nov-Dec 2025
r2, s2, x2, d2, g2 = design(df, "non-overlapping placebo: baseline Jul-Aug 2025; placebo Sep-Oct vs Nov-Dec 2025; shuffled within state",
                            "q0", ("A", "B"), ("q1", "q2"))
results.append(r2)
r2b, *_ = design(df, "non-overlapping placebo, shuffled within state and two-digit postcode block", "q0", ("A", "B"),
                 ("q1", "q2"), block=True)
results.append(r2b)
for mi in (10, 40):
    r, *_ = design(df, f"non-overlapping placebo, at least {mi} installations in each window, shuffled within state",
                   "q0", ("A", "B"), ("q1", "q2"), min_installs=mi)
    results.append(r)
PM = pd.DataFrame(results)
PM.round(5).to_csv(RESULTS / "postcode_permutation.csv", index=False)
print(PM.round(4).to_string(index=False))

# ---- C. each state alone, and leave one state out --------------------------------------------------------
rowsC = []
for (lab, s_, x_, d_, g_) in (("step 16 design", s1, x1, d1, g1), ("non-overlapping placebo", s2, x2, d2, g2)):
    for st in sorted(np.unique(g_)):
        m = g_ == st
        xs, ds = x_[m], d_[m]
        b = np.polyfit(xs, ds, 1)[0]
        res = ds - np.polyval(np.polyfit(xs, ds, 1), xs)
        se = np.sqrt((res ** 2).sum() / (m.sum() - 2) / ((xs - xs.mean()) ** 2).sum())
        lo = slope_fe(x_[~m], d_[~m], g_[~m])
        rowsC.append(dict(design=lab, state=st, postcodes=int(m.sum()), slope_within_state=b, se=se,
                          t=b / se, slope_leaving_this_state_out=lo))
PS = pd.DataFrame(rowsC)
PS.round(4).to_csv(RESULTS / "postcode_by_state.csv", index=False)
print(PS.round(3).to_string(index=False))
for lab, key in (("step 16 design", "s16"), ("non-overlapping placebo", "np")):
    q = PS[PS.design == lab]
    neg = int((q.slope_within_state < 0).sum())
    num[f"state_neg_{key}"] = float(neg)
    num[f"state_n_{key}"] = float(len(q))
    num[f"state_sign_p_{key}"] = float(stats.binomtest(neg, len(q), .5).pvalue)
    num[f"loo_min_{key}"] = float(q.slope_leaving_this_state_out.min())
    num[f"loo_max_{key}"] = float(q.slope_leaving_this_state_out.max())
for key, r in (("s16", r1), ("s16_block", r1b), ("np", r2), ("np_block", r2b)):
    num[f"perm_diff_{key}"] = r["difference"]
    num[f"perm_p_{key}"] = r["permutation_p"]
    num[f"perm_n_{key}"] = float(r["postcodes"])
    num[f"perm_policy_{key}"] = r["policy_slope"]
    num[f"perm_placebo_{key}"] = r["placebo_slope"]
num["perm_shuffles"] = float(B)
save_numbers("18", num)
print({k: round(v, 4) for k, v in num.items()})
