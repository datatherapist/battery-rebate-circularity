"""Step 22. The March and April 2027 rule changes: support schedule, forecasts, false-positive rate and power.
  Input : results/australia_home_batteries_monthly.csv (step 1), results/size_band_installs_monthly.csv (step 13),
          results/prediction_thresholds.csv (step 17), results/numbers_13.json
  Output: results/predictions_2027_support.csv, predictions_2027_scenarios.csv, predictions_2027_power.csv,
          predictions_2027_band_order.csv, numbers_22.json

Written on 30 December 2026, before any 2027 data exist. Nothing here is fitted to 2027 data; the scenarios are set from
the May 2026 response and the announced schedule, and the noise is taken from the reference months of step 17.

A. Support schedule. The certificates a battery earns, by month, for the factor schedule and tier rules in force or announced:
     factor      9.3 to Dec 2025; 8.4 Jan-Apr 2026; 6.8 May-Dec 2026; 5.7 Jan-Mar 2027 (already scheduled before 11 Dec 2026);
                 5.0 Apr-Jun 2027 (announced 11 Dec 2026, then quarterly)
     tiers       to Apr 2026: all of the first 50 kWh at 100%; May 2026 to Feb 2027: 100% to 14 kWh, 60% to 28, 15% to 50;
                 March 2027: 30% for 14-28 kWh; from 1 April 2027: 100% to 14, 30% from 14 to 25, nothing above 25 kWh.
   The 2027 rules are announced and "subject to regulations being made" (regulator's page, 11 December 2026).
   Four representative sizes, as in step 13. Change in total support and in marginal support at the band, for each event.
B. Scenarios for the mix of installations in April-June 2027, set from the May 2026 response. The 14-28 and under-14 bands are
   left where they were (May 2026: +9.4% and -2.7%); the 28-50 band falls by a fraction f, the 50+ band by 90%.
     total-support rule     f = 72.0% x (total support change at 39 kWh in April 2027) / (the same in May 2026)
     May 2026 analogue      f = 72.0%
     marginal-rate rule     f = 72.0% x (marginal support change in April 2027) / (the same in May 2026)
C. False-positive rate and power of the decision rule of docs/PREREGISTRATION.md, by Monte Carlo (seed SEED + 22).
     share above 28 kWh in month t   = reference mean (Jul-Sep 2026) + persistent level error u + effect + anticipation + noise
     u ~ N(0, tau^2) is how far the level could have moved before the changes bite; tau is not estimable from five months, so it
     is varied (0, 2.5, 5 points). Noise is the standard deviation of the reference months, times 1 or 2.
     anticipation (March only, under an effect): uniform from 0 to the rise seen in April 2026 (shares above 28 kWh, April 2026 minus Feb-Mar 2026)
     average size = reference mean + slope x (share - reference mean) + noise, slope and noise from May-September 2026.
   The under-14 placebo (P4) is simulated apart, with a persistent log-level error of 0.10 or 0.25.
D. The ordering of the May 2026 band responses against the size of the support cut: Spearman correlation and the exact
   permutation p-value over the 4! = 24 ways of assigning the four responses to the four bands.
"""
import sys
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import json

import numpy as np
import pandas as pd

from common import RESULTS, SEED, load_monthly, save_numbers

d = load_monthly()
cnt = pd.read_csv(RESULTS / "size_band_installs_monthly.csv", index_col="month")
n13 = json.loads((RESULTS / "numbers_13.json").read_text())
thr = pd.read_csv(RESULTS / "prediction_thresholds.csv").set_index("prediction")
P2_THR, P3_THR, P4_MEAN = float(thr.loc["P2", "threshold"]), float(thr.loc["P3", "threshold"]), float(thr.loc["P4", "reference_mean"])
REP = {"0-14": 7.0, "14-28": 21.0, "28-50": 39.0, "50+": 60.0}      # representative sizes for support (step 13)
BANDS = list(REP)


# ---- A. support schedule -------------------------------------------------------------------------------------------
def factor(month):
    if month < "2026-01": return 9.3
    if month < "2026-05": return 8.4
    if month < "2027-01": return 6.8
    if month < "2027-04": return 5.7
    return 5.0


def tiers(month):
    if month < "2026-05": return [(50, 1.0)]
    if month < "2027-03": return [(14, 1.0), (28, 0.6), (50, 0.15)]
    if month < "2027-04": return [(14, 1.0), (28, 0.3), (50, 0.15)]
    return [(14, 1.0), (25, 0.3)]


def certs(size, month):
    f, lo, tot = factor(month), 0.0, 0.0
    for hi, rate in tiers(month):
        tot += max(0.0, min(size, hi) - lo) * f * rate
        lo = hi
    return tot


def marginal(size, month):
    return certs(size + 0.5, month) - certs(size - 0.5, month)


EVENTS = [("May 2026", "2026-04", "2026-05"), ("1 Jan 2027 (factor only)", "2026-12", "2027-01"),
          ("1 Mar 2027", "2027-02", "2027-03"), ("1 Apr 2027", "2027-03", "2027-04")]
rows = []
for ev, a, b in EVENTS:
    for band, S in REP.items():
        ta, tb, ma, mb = certs(S, a), certs(S, b), marginal(S, a), marginal(S, b)
        rows.append(dict(event=ev, band=band, representative_kWh=S, certificates_before=ta, certificates_after=tb,
                         total_support_change_pct=(tb / ta - 1) * 100, marginal_certs_per_kWh_before=ma,
                         marginal_certs_per_kWh_after=mb, marginal_support_change_pct=(mb / ma - 1) * 100 if ma > 0 else 0.0))
SUP = pd.DataFrame(rows)
SUP.round(2).to_csv(RESULTS / "predictions_2027_support.csv", index=False)
print(SUP.round(1).to_string(index=False))

may = SUP[SUP.event == "May 2026"].set_index("band")
for band, key in zip(BANDS, ["7", "21", "39", "60"]):                # must reproduce step 13's May 2026 support changes
    assert abs(may.loc[band, "total_support_change_pct"] - n13[f"total_support_change_{key}kWh_pct"]) < 0.05, band
assert abs(may.loc["14-28", "marginal_support_change_pct"] + 51.43) < 0.05 and abs(may.loc["28-50", "marginal_support_change_pct"] + 87.86) < 0.05

mar = SUP[SUP.event == "1 Mar 2027"].set_index("band")
apr = SUP[SUP.event == "1 Apr 2027"].set_index("band")
jan = SUP[SUP.event == "1 Jan 2027 (factor only)"].set_index("band")

# ---- B. scenarios for April-June 2027 --------------------------------------------------------------------------------
js = d.loc["2026-07":"2026-09"]
cols = ["pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh"]
shares = js[cols].div(100)
shares = shares.div(shares.sum(axis=1), axis=0).values                                # 3 x 4, as in step 12
REPSZ = np.array([9.0, 21.0, 38.0, 62.0])
size_b = (REPSZ[None, :] * (js.avg_size_kWh.values / (shares * REPSZ).sum(1))[:, None]).mean(0)   # mean size of each band, as step 12
p_ref = shares.mean(0)
ref_avg = float(js.avg_size_kWh.mean())
f_may = -n13["band_28_50_change_pct"] / 100                                      # 0.720
f_total = f_may * apr.loc["28-50", "total_support_change_pct"] / may.loc["28-50", "total_support_change_pct"]
f_marg = f_may * apr.loc["28-50", "marginal_support_change_pct"] / may.loc["28-50", "marginal_support_change_pct"]
f50 = -n13["band_50plus_change_pct"] / 100                                       # 0.904


def mix(f28):
    c = p_ref.copy()
    c[2] *= 1 - f28
    c[3] *= 1 - f50
    p = c / c.sum()
    return p, float((p * size_b).sum()), float((p[2] + p[3]) * 100)


SCEN = [("no rule effect (reference mix)", 0.0), ("total-support rule", f_total),
        ("May 2026 analogue", f_may), ("marginal-rate rule", f_marg)]
srows = []
for name, f in SCEN:
    p, sz, ov = mix(f)
    srows.append(dict(scenario=name, fall_28_50_pct=f * 100, fall_50plus_pct=0.0 if f == 0 else f50 * 100,
                      share_0_14_pct=p[0] * 100, share_14_28_pct=p[1] * 100, share_28_50_pct=p[2] * 100, share_50plus_pct=p[3] * 100,
                      share_above_28_pct=ov, average_size_kWh=sz,
                      meets_P3=ov < P3_THR, meets_P2=sz < P2_THR))
SC = pd.DataFrame(srows)
SC.round(2).to_csv(RESULTS / "predictions_2027_scenarios.csv", index=False)
print(SC.round(2).to_string(index=False))
share_tot, share_marg = SC.loc[1, "share_above_28_pct"], SC.loc[3, "share_above_28_pct"]
mid_share = (share_tot + share_marg) / 2

# ---- C. false positives and power ------------------------------------------------------------------------------------
mu = float(js.over28.mean())
sig = float(js.over28.std(ddof=1))
x, y = d.over28.loc["2026-05":"2026-09"].values, d.avg_size_kWh.loc["2026-05":"2026-09"].values
slope, icpt = np.polyfit(x, y, 1)
res_sd = float(np.std(y - (icpt + slope * x), ddof=2))
anticip = float(d.over28.loc["2026-04"] - d.over28.loc["2026-02":"2026-03"].mean())
log_sd = float(np.log(cnt["0-14"].loc["2026-05":"2026-08"]).std(ddof=1))
rng = np.random.default_rng(SEED + 22)
NSIM = 20000


def simulate(delta, tau, ksig, with_anticipation):
    u = rng.normal(0, tau, (NSIM, 1))
    share = mu + u + np.array([0, 1, 1, 1]) * delta + rng.normal(0, ksig * sig, (NSIM, 4))      # March, April, May, June
    if with_anticipation:
        share[:, 0] += rng.uniform(0, anticip, NSIM)
    size = ref_avg + slope * (share - mu) + rng.normal(0, ksig * res_sd, (NSIM, 4))
    p3 = share[:, 1:].mean(1) < P3_THR
    p2 = size[:, 1:].mean(1) < P2_THR
    t1, t2 = share[:, 0] >= P3_THR, share[:, 1] < P3_THR
    return share, p2, p3, t1, t2


prow = []
for name, f in SCEN:
    delta = mix(f)[2] - mu
    for tau in (0.0, 2.5, 5.0):
        for ksig in (1.0, 2.0):
            share, p2, p3, t1, t2 = simulate(delta, tau, ksig, with_anticipation=f > 0)
            a = p2 & p3
            prow.append(dict(scenario=name, tau_points=tau, noise_multiplier=ksig, p_P3=p3.mean(), p_P2=p2.mean(),
                             p_P2_and_P3=a.mean(), p_T1=t1.mean(), p_T2=t2.mean(), p_T1_and_T2=(t1 & t2).mean(),
                             p_P2_P3_and_timing=(a & t1 & t2).mean()))
PW = pd.DataFrame(prow)

# the under-14 placebo
p4 = {}
for tc in (0.10, 0.25):
    lvl = rng.normal(0, tc, (NSIM, 1))
    ratio = np.exp(lvl + rng.normal(0, log_sd, (NSIM, 4))).mean(1)                # mean of March-June counts relative to the reference mean
    p4[tc] = float((np.abs(ratio - 1) < 0.25).mean())
PW["p_P4_tau_log_0.10"], PW["p_P4_tau_log_0.25"] = p4[0.10], p4[0.25]
PW["p_decision_replicated_tau_log_0.10"] = PW.p_P2_and_P3 * p4[0.10]              # P2 and P3 and P4, independent
PW["p_decision_replicated_tau_log_0.25"] = PW.p_P2_and_P3 * p4[0.25]

# which price signal households follow: classify by the April-June share against the midpoint of the two predicted shares
crow = []
for tau in (0.0, 2.5, 5.0):
    for ksig in (1.0, 2.0):
        s_t = simulate(share_tot - mu, tau, ksig, False)[0][:, 1:].mean(1)
        s_m = simulate(share_marg - mu, tau, ksig, False)[0][:, 1:].mean(1)
        crow.append(dict(tau_points=tau, noise_multiplier=ksig, midpoint_share_pct=mid_share,
                         p_total_rule_called_total=(s_t > mid_share).mean(), p_marginal_rule_called_marginal=(s_m < mid_share).mean()))
CL = pd.DataFrame(crow)
PW.round(4).to_csv(RESULTS / "predictions_2027_power.csv", index=False)
CL.round(4).to_csv(RESULTS / "predictions_2027_signal_classification.csv", index=False)
print(PW.round(3).to_string(index=False))
print(CL.round(3).to_string(index=False))

# ---- D. ordering of the May 2026 band responses --------------------------------------------------------------------------
resp = np.array([n13["band_0_14_change_pct"], n13["band_14_28_change_pct"], n13["band_28_50_change_pct"], n13["band_50plus_change_pct"]])
tot_cut = may.total_support_change_pct.values          # 0-14, 14-28, 28-50, 50+
mar_cut = may.marginal_support_change_pct.values


def rank(v):
    return np.argsort(np.argsort(v)).astype(float)


def spearman(a, b):
    return float(np.corrcoef(rank(a), rank(b))[0, 1])


def exact_p(cut):
    obs = spearman(cut, resp)
    n_ge = sum(spearman(cut, resp[list(pm)]) >= obs - 1e-12 for pm in permutations(range(4)))
    return obs, n_ge / 24.0


# a cut and a fall are both negative numbers, so a positive correlation of the two series means that bigger cuts went with bigger falls
rho_tot, p_tot = exact_p(tot_cut)
rho_mar, p_mar = exact_p(mar_cut)
BO = pd.DataFrame([dict(measure="total support change", spearman=rho_tot, exact_one_sided_p=p_tot),
                   dict(measure="marginal support change", spearman=rho_mar, exact_one_sided_p=p_mar)])
BO.round(4).to_csv(RESULTS / "predictions_2027_band_order.csv", index=False)
print(BO.round(3).to_string(index=False))


# ---- numbers for the paper ---------------------------------------------------------------------------------------------
def pw(scen, tau, ksig, col):
    return float(PW[(PW.scenario == scen) & (PW.tau_points == tau) & (PW.noise_multiplier == ksig)][col].iloc[0])


num = {
    "factor_dec_2026": factor("2026-12"), "factor_jan_2027": factor("2027-01"), "factor_apr_2027": factor("2027-04"),
    "jan27_total_change_pct": jan.loc["0-14", "total_support_change_pct"],
    "mar27_marginal_change_14_28_pct": mar.loc["14-28", "marginal_support_change_pct"],
    "mar27_total_change_21kWh_pct": mar.loc["14-28", "total_support_change_pct"],
    "mar27_total_change_39kWh_pct": mar.loc["28-50", "total_support_change_pct"],
    "apr27_total_change_7kWh_pct": apr.loc["0-14", "total_support_change_pct"],
    "apr27_total_change_39kWh_pct": apr.loc["28-50", "total_support_change_pct"],
    "apr27_marginal_change_28_50_pct": apr.loc["28-50", "marginal_support_change_pct"],
    "may26_total_change_39kWh_pct": may.loc["28-50", "total_support_change_pct"],
    "may26_marginal_change_28_50_pct": may.loc["28-50", "marginal_support_change_pct"],
    "fall_total_rule_pct": f_total * 100, "fall_marginal_rule_pct": f_marg * 100,
    "share_total_rule_pct": share_tot, "share_marginal_rule_pct": share_marg, "share_midpoint_pct": mid_share,
    "size_total_rule_kWh": float(SC.loc[1, "average_size_kWh"]), "size_marginal_rule_kWh": float(SC.loc[3, "average_size_kWh"]),
    "size_may_analogue_kWh": float(SC.loc[2, "average_size_kWh"]), "share_may_analogue_pct": float(SC.loc[2, "share_above_28_pct"]),
    "ref_share_mean_pct": mu, "ref_share_sd_pts": sig, "size_share_slope_kWh_per_pt": float(slope), "anticipation_max_pts": anticip,
    "p4_pass_log_tau_0_10": p4[0.10], "p4_pass_log_tau_0_25": p4[0.25],
    "fp_P2P3_tau0": pw("no rule effect (reference mix)", 0.0, 1.0, "p_P2_and_P3"),
    "fp_P2P3_tau2_5": pw("no rule effect (reference mix)", 2.5, 1.0, "p_P2_and_P3"),
    "fp_P2P3_tau5": pw("no rule effect (reference mix)", 5.0, 1.0, "p_P2_and_P3"),
    "fp_timing_tau5": pw("no rule effect (reference mix)", 5.0, 1.0, "p_P2_P3_and_timing"),
    "fp_timing_tau2_5": pw("no rule effect (reference mix)", 2.5, 1.0, "p_P2_P3_and_timing"),
    "power_total_P2P3_tau5": pw("total-support rule", 5.0, 1.0, "p_P2_and_P3"),
    "power_total_timing_tau5": pw("total-support rule", 5.0, 1.0, "p_P2_P3_and_timing"),
    "power_total_P2P3_tau2_5": pw("total-support rule", 2.5, 1.0, "p_P2_and_P3"),
    "power_total_timing_tau2_5": pw("total-support rule", 2.5, 1.0, "p_P2_P3_and_timing"),
    "power_marginal_timing_tau5": pw("marginal-rate rule", 5.0, 1.0, "p_P2_P3_and_timing"),
    "signal_correct_total_tau2_5": float(CL[(CL.tau_points == 2.5) & (CL.noise_multiplier == 1.0)].p_total_rule_called_total.iloc[0]),
    "signal_correct_marginal_tau2_5": float(CL[(CL.tau_points == 2.5) & (CL.noise_multiplier == 1.0)].p_marginal_rule_called_marginal.iloc[0]),
    "signal_correct_total_tau5": float(CL[(CL.tau_points == 5.0) & (CL.noise_multiplier == 1.0)].p_total_rule_called_total.iloc[0]),
    "signal_correct_marginal_tau5": float(CL[(CL.tau_points == 5.0) & (CL.noise_multiplier == 1.0)].p_marginal_rule_called_marginal.iloc[0]),
    "band_order_rho_total": rho_tot, "band_order_p_total": p_tot, "band_order_rho_marginal": rho_mar, "band_order_p_marginal": p_mar,
}
save_numbers("22", num)
print(json.dumps({k: round(v, 3) for k, v in num.items()}, indent=1))
