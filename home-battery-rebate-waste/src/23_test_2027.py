"""Step 23. The test of the predictions for the March and April 2027 rule changes, ready to run when the data appear.
  Input : results/prediction_thresholds.csv (step 17), results/numbers_22.json (step 22), results/numbers_17.json,
          data/raw/cer_monthly_2027.csv (the regulator's published months, entered by hand; see the template beside it)
  Output: results/test_2027_demo.csv, results/test_2027_demo_verdicts.csv, numbers_23.json; and, once the real file exists,
          results/test_2027_result.csv

Usage:
  python src/23_test_2027.py            # runs the demonstration on simulated series, and the real test if the data file exists
The demonstration shows that the code gives the intended verdict on series built to meet or fail the predictions, and how often it
gives each verdict on simulated series with no rule effect (the false-positive rate of the rule as coded). It is a check of the
code, not evidence about the rule changes.

What is tested (docs/PREREGISTRATION.md; thresholds from results/prediction_thresholds.csv, written on 27 December 2026):
  P1  anticipation   February 2027: installations in the 14-28 kWh band over installations under 14 kWh, above the highest ratio of May-Aug 2026
  P2  size           April-June 2027: installation-weighted average size below the lowest monthly average of July-September 2026
  P3  mix            April-June 2027: installation-weighted share above 28 kWh below the lowest monthly share of July-September 2026
  P4  placebo        March-June 2027: mean monthly installations under 14 kWh within 25% of the May-Aug 2026 mean
  T1  no early break March 2027 share above 28 kWh not below the P3 threshold (the tier above 28 kWh is unchanged until 1 April)
  T2  break on date  April 2027 share above 28 kWh below the P3 threshold
  P6  core to 28 kWh March-June 2027: mean monthly installations of 14-28 kWh within 25% of the May-Aug 2026 mean (16,028). The marginal
      rate on 14-28 kWh falls by half on 1 March, as the 28-50 kWh rate did in May 2026, when that band's installations rose 9.4%.
      Reported, not part of the decision: the factor falls on 1 January and 1 April for every band, so a fall here can come from the factor.
  S   which signal   April-June share above 28 kWh below or above the midpoint of the shares predicted by a response to the marginal
                     rate (a fall of the 28-50 kWh band by 82%) and by a response to the total support (a fall by 34%), from step 22.
                     Reported, not part of the decision.
Decision (as in the pre-registration, with the timing conditions added):
  P4 fails                           -> uninformative (the market moved for other reasons)
  P2, P3 hold, T1 and T2 hold        -> size response replicated, at the date the rule applies
  P2, P3 hold, T1 or T2 fails        -> size response seen, but its timing does not match the rule
  P2 and P3 both fail                -> size response not replicated; H1 narrowed to the bands above 28 kWh
  P2 or P3 fails (not both)          -> mixed
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import RAW, RESULTS, SEED, load_monthly, save_numbers

thr = pd.read_csv(RESULTS / "prediction_thresholds.csv").set_index("prediction")
n22 = json.loads((RESULTS / "numbers_22.json").read_text())
P1_THR, P2_THR, P3_THR = float(thr.loc["P1", "threshold"]), float(thr.loc["P2", "threshold"]), float(thr.loc["P3", "threshold"])
P4_MEAN, P4_BAND = float(thr.loc["P4", "reference_mean"]), float(thr.loc["P4", "threshold"]) / 100
MID = n22["share_midpoint_pct"]
_cnt = pd.read_csv(RESULTS / "size_band_installs_monthly.csv", index_col="month")
P6_REF = float(_cnt["14-28"].loc["2026-05":"2026-08"].mean())          # mean monthly installations of 14-28 kWh, May-Aug 2026 (16,028)
assert abs(P4_MEAN - float(_cnt["0-14"].loc["2026-05":"2026-08"].mean())) < 1.0
COLS = ["month", "avg_size_kWh", "pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh", "MWh_national"]


def evaluate(df):
    """df: one row per month with the columns COLS (percentages of installations; monthly additions in MWh). Returns a dict."""
    df = df.copy().set_index("month")
    n = df.MWh_national * 1000 / df.avg_size_kWh                      # implied installations
    s28 = df.pct_28_50kWh + df.pct_50_100kWh
    low, mid = n * df.pct_0_14kWh / 100, n * df.pct_14_28kWh / 100

    def ok(months):
        return [m for m in months if m in df.index and not df.loc[m, COLS[1:]].isna().any()]

    out = {}
    m = ok(["2027-02"])
    out["P1_value"] = float(mid[m[0]] / low[m[0]]) if m else np.nan
    out["P1"] = bool(out["P1_value"] > P1_THR) if m else None
    aj = ok(["2027-04", "2027-05", "2027-06"])
    out["AJ_months"] = len(aj)
    if aj:
        out["P2_value"] = float(df.loc[aj, "MWh_national"].sum() * 1000 / n[aj].sum())            # installation-weighted average size
        out["P3_value"] = float((n[aj] * s28[aj]).sum() / n[aj].sum())                              # installation-weighted share above 28 kWh
    else:
        out["P2_value"] = out["P3_value"] = np.nan
    full = len(aj) == 3
    out["P2"] = bool(out["P2_value"] < P2_THR) if full else None
    out["P3"] = bool(out["P3_value"] < P3_THR) if full else None
    mj = ok(["2027-03", "2027-04", "2027-05", "2027-06"])
    out["MJ_months"] = len(mj)
    out["P4_value"] = float(low[mj].mean()) if mj else np.nan
    out["P4"] = bool(abs(out["P4_value"] / P4_MEAN - 1) <= P4_BAND) if len(mj) == 4 else None
    out["P6_value"] = float(mid[mj].mean()) if mj else np.nan
    out["P6"] = bool(abs(out["P6_value"] / P6_REF - 1) <= P4_BAND) if len(mj) == 4 else None
    out["T1_value"] = float(s28["2027-03"]) if "2027-03" in ok(["2027-03"]) else np.nan
    out["T1"] = bool(out["T1_value"] >= P3_THR) if not np.isnan(out["T1_value"]) else None
    out["T2_value"] = float(s28["2027-04"]) if "2027-04" in ok(["2027-04"]) else np.nan
    out["T2"] = bool(out["T2_value"] < P3_THR) if not np.isnan(out["T2_value"]) else None
    # read only where P2 and P3 hold: with no fall in size there is no signal to classify
    out["S_called"] = ("marginal rate" if out["P3_value"] < MID else "total support") if (full and out["P2"] and out["P3"]) else None
    if None in (out["P2"], out["P3"], out["P4"]):
        out["verdict"] = "not yet testable (needs April-June and March-June 2027)"
    elif not out["P4"]:
        out["verdict"] = "uninformative: the placebo moved"
    elif out["P2"] and out["P3"]:
        out["verdict"] = ("replicated at the date the rule applies" if (out["T1"] and out["T2"])
                          else "size response seen, timing does not match the rule")
    elif not out["P2"] and not out["P3"]:
        out["verdict"] = "not replicated: H1 narrowed to the bands above 28 kWh"
    else:
        out["verdict"] = "mixed: one of P2 and P3 holds"
    return out


# ---- simulated series, built as in step 22 -------------------------------------------------------------------------------
d = load_monthly()
js = d.loc["2026-07":"2026-09"]
MU, SIG = float(js.over28.mean()), float(js.over28.std(ddof=1))
REF_AVG = float(js.avg_size_kWh.mean())
SLOPE, RES = n22["size_share_slope_kWh_per_pt"], 0.15           # kWh per point of share; residual spread of average size (about 0.15 kWh in May-Sep 2026)
LOW_FRAC = float(js.pct_0_14kWh.mean() / (js.pct_0_14kWh.mean() + js.pct_14_28kWh.mean()))   # under-14 share of installations below 28 kWh
LOG_SD = 0.10
N_BELOW = P4_MEAN / LOW_FRAC                                      # installations below 28 kWh in a reference month (under-14 count / its share of them)
MONTHS = [f"2027-{i:02d}" for i in range(1, 7)]


def synth(delta, rng, anticipate=False, tau=0.0):
    """Six months, January-June 2027. delta: change in the share above 28 kWh from April (points)."""
    u = rng.normal(0, tau)
    rows = []
    for i, mth in enumerate(MONTHS):
        share = MU + u + (delta if i >= 3 else 0.0) + rng.normal(0, SIG)
        if anticipate and i == 2:
            share += rng.uniform(0, n22["anticipation_max_pts"])            # purchases brought forward into March
        share = float(np.clip(share, 1, 90))
        size = REF_AVG + SLOPE * (share - MU) + rng.normal(0, RES)
        # buyers of large batteries leave rather than downsize (May 2026: under-14 installations -2.7% while the 28-50 band fell 72%),
        # so the installations below 28 kWh are held at the reference level and the total moves with the share above 28 kWh
        n_below = N_BELOW * np.exp(rng.normal(0, 0.15))
        n = n_below / (1 - share / 100)
        low_frac = LOW_FRAC * (0.75 if (anticipate and i == 1) else 1.0)    # February: 14-28 kWh purchases brought forward
        p0 = 100 * n_below * low_frac * np.exp(rng.normal(0, LOG_SD)) / n
        p50 = 0.8
        rows.append(dict(month=mth, avg_size_kWh=size, pct_0_14kWh=p0, pct_14_28kWh=100 - share - p0, pct_28_50kWh=share - p50,
                         pct_50_100kWh=p50, MWh_national=n * size / 1000))
    return pd.DataFrame(rows)


SCEN = {"no rule effect": (0.0, False), "total-support rule": (n22["share_total_rule_pct"] - MU, True),
        "marginal-rate rule": (n22["share_marginal_rule_pct"] - MU, True)}
rng = np.random.default_rng(SEED + 23)
NS = 2000
vrows = []
for name, (delta, ant) in SCEN.items():
    verdicts, calls = [], []
    for k in range(NS):
        e = evaluate(synth(delta, rng, anticipate=ant, tau=0.0))
        verdicts.append(e["verdict"])
        calls.append(e["S_called"])
    v = pd.Series(verdicts).value_counts(normalize=True) * 100
    # shares of all simulated series; S is only read where P2 and P3 hold, so the rest are "not read"
    c = pd.Series(calls, dtype=object).fillna("not read").value_counts(normalize=True) * 100
    for verdict, share in v.items():
        print(f"{name:20s} {verdict:60s} {share:5.1f}%")
    vrows.append(dict(scenario=name, share_replicated_pct=v.get("replicated at the date the rule applies", 0.0),
                      share_timing_mismatch_pct=v.get("size response seen, timing does not match the rule", 0.0),
                      share_uninformative_pct=v.get("uninformative: the placebo moved", 0.0),
                      share_not_replicated_pct=v.get("not replicated: H1 narrowed to the bands above 28 kWh", 0.0),
                      share_mixed_pct=v.get("mixed: one of P2 and P3 holds", 0.0),
                      share_called_marginal_pct=c.get("marginal rate", 0.0), share_called_total_pct=c.get("total support", 0.0),
                      share_S_not_read_pct=c.get("not read", 0.0)))
V = pd.DataFrame(vrows)
V.round(2).to_csv(RESULTS / "test_2027_demo.csv", index=False)


def hand(share_aj, share_mar, size_aj, low=4430.0, ratio_feb=4.5):
    """A series built by hand: shares above 28 kWh, February ratio, under-14 installations and April-June size as given."""
    out = []
    for mth in MONTHS:
        sh = share_aj if mth >= "2027-04" else (share_mar if mth == "2027-03" else 31.4)
        ratio = ratio_feb if mth == "2027-02" else 3.6
        n0 = low if mth >= "2027-03" else 4000.0
        p0 = (100 - sh) / (1 + ratio)
        n = n0 / (p0 / 100)
        size = size_aj if mth >= "2027-04" else REF_AVG
        out.append(dict(month=mth, avg_size_kWh=size, pct_0_14kWh=p0, pct_14_28kWh=ratio * p0, pct_28_50kWh=sh - 0.8,
                        pct_50_100kWh=0.8, MWh_national=n * size / 1000))
    return pd.DataFrame(out)


H = {
    "replicated at the date the rule applies": hand(22.0, 36.0, 23.6),
    "size response seen, timing does not match the rule": hand(22.0, 22.0, 23.6),
    "not replicated: H1 narrowed to the bands above 28 kWh": hand(32.0, 35.0, 25.5),
    "uninformative: the placebo moved": hand(22.0, 36.0, 23.6, low=2500.0),
}
hr = []
for want, frame in H.items():
    e = evaluate(frame)
    assert e["verdict"] == want, (want, e)
    hr.append(dict(intended=want, verdict=e["verdict"], P1=e["P1"], P2=e["P2"], P3=e["P3"], P4=e["P4"], T1=e["T1"], T2=e["T2"],
                   share_aj=round(e["P3_value"], 2), size_aj=round(e["P2_value"], 2)))
pd.DataFrame(hr).to_csv(RESULTS / "test_2027_demo_verdicts.csv", index=False)
print(pd.DataFrame(hr).to_string(index=False))

# ---- the real data, once entered -------------------------------------------------------------------------------------------
real = RAW / "cer_monthly_2027.csv"
if real.exists():
    r = evaluate(pd.read_csv(real, dtype={"month": str}))
    pd.DataFrame([r]).to_csv(RESULTS / "test_2027_result.csv", index=False)
    print("\nREAL DATA", json.dumps({k: (None if v is None else (round(v, 3) if isinstance(v, float) else v)) for k, v in r.items()}, indent=1))
else:
    print("\nNo data/raw/cer_monthly_2027.csv yet: the real test cannot run. Fill in data/raw/cer_monthly_2027_TEMPLATE.csv and save it under that name.")

num = {}
for name in SCEN:
    row = V[V.scenario == name].iloc[0]
    k = name.split()[0]
    num[f"demo_{k}_replicated_pct"] = row.share_replicated_pct
    num[f"demo_{k}_timing_mismatch_pct"] = row.share_timing_mismatch_pct
    num[f"demo_{k}_uninformative_pct"] = row.share_uninformative_pct
    num[f"demo_{k}_not_replicated_pct"] = row.share_not_replicated_pct
    num[f"demo_{k}_called_marginal_pct"] = row.share_called_marginal_pct
    num[f"demo_{k}_called_total_pct"] = row.share_called_total_pct
save_numbers("23", num)
