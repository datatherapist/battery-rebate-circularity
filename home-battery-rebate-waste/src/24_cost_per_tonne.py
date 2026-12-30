"""Step 24. What the public paid for the extra capacity, per tonne of net CO2e, and where in the size range the money buys carbon.
  Input : the model of step 12 (same draws, same seed, loaded from that script's own code), results/predictions_2027_support.csv (step 22,
          for a check of the schedule), results/net_carbon_headline.csv, data/raw/carbon_price_reference.csv,
          data/raw/field_throughput_published.csv
  Output: results/public_cost_extra_capacity.csv, results/public_cost_whole_program.csv, results/public_cost_marginal_by_size.csv,
          results/throughput_anchor_sensitivity.csv, numbers_24.json

Question: the extra capacity of Table 1 is the capacity bought above the new benchmark size in December 2025 to April 2026. Its carbon
result is the net of step 12. What did the public purse pay for it, and what does that come to per net tonne?

A. Cost of the extra capacity. In each month from December 2025 to April 2026 the model's size mix (four bands, step 12) is scaled so that
   the month's average falls to the benchmark size (the same counterfactual that step 12 uses for the extra discharge). The cost is the
   difference in certificates between the actual and the scaled mix, times the number of installations, times A$40 (the price at which the
   government buys each certificate, excluding GST). The 50 kWh limit means that part of a very large battery earns nothing, so the cost of
   the extra capacity is below capacity x rate. Schedule: factor 9.3 (December 2025) and 8.4 (January to April 2026), all of the first 50 kWh at 100%.
   Cost per net tonne = cost / (net Mt). The ratio is unstable where the net is near zero, so the table gives the share of draws with a
   positive net, the ratio of the medians, and the median ratio among draws with a positive net. It also gives cost per gross avoided tonne
   (household view) and the carbon price that the cost would match.
B. Marginal cost by battery size. For one extra kWh at size s: support = marginal certificates x A$40 under the schedule in force (to April 2026;
   May 2026 to February 2027; from April 2027); avoided carbon = discharge per kWh x years x mean grid factor (state-weighted by December 2025 to
   April 2026 capacity), with discharge per kWh full below the cycling limit S* and phi times that above it (step 12's own form);
   net = avoided (x (1 - r/eta) in the system view) - manufacturing (cf kg per kWh). This part has no data behind it that is not already
   in step 12: S* and phi are assumed (uniform), and the curve is set by them. It shows what has to be true, and which measurement
   (metered cycling by battery size) would settle it.
C. The same cost for all installations from July 2025 to September 2026, per net tonne (modelled support under the schedule; state top-ups
   and any limit on certificates not in the schedule are not counted).
D. Observed throughput. German households cycled about 200 to 250 equivalent full cycles a year (Fett et al. 2023, as quoted in the manuscript's
   methods; not opened here), which is 0.55 to 0.68 cycles a day. Step 12 draws the cycling rate c from 0.4 to 0.8; this section re-runs step 12 with c drawn from the observed
   range, everything else unchanged. It anchors c for small systems only: it says nothing about S* or phi (how the cycling falls with size).
   Beside it, a plausibility check against the evening-peak import reduction that AEMO measured on household samples (0.7 kW over 5 hours
   is 3.5 kWh a day in the window): the model's average discharge per installation must not fall below that.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import RAW as RAW_DIR, RESULTS, SEED, save_numbers

SRC = (Path(__file__).resolve().parent / "12_net_carbon_outcome.py").read_text()
MARK = "rng = np.random.default_rng(SEED)\nP = draws(rng)"
assert MARK in SRC, "step 12 changed: update the marker in step 24"
ns = {"__file__": str(Path(__file__).resolve().parent / "12_net_carbon_outcome.py"), "__name__": "step12_model"}
exec(compile(SRC.split(MARK)[0], "12_net_carbon_outcome.py (model part)", "exec"), ns)
draws, run, N, mean_factor = ns["draws"], ns["run"], ns["N"], ns["mean_factor"]
d, n_m, avg, shares, size_b, pre_idx = ns["d"], ns["n_m"], ns["avg"], ns["shares"], ns["size_b"], ns["pre_idx"]
EF26, MWh_s = ns["EF26"], ns["MWh_s"]
P = draws(np.random.default_rng(SEED))
R = run(P)
PRICE = 40.0                      # A$ per certificate, excluding GST (clearing-house price)
carbon = pd.read_csv(RAW_DIR / "carbon_price_reference.csv").set_index("series").value
thr_ = pd.read_csv(RAW_DIR / "field_throughput_published.csv").set_index("series").value

head = pd.read_csv(RESULTS / "net_carbon_headline.csv").set_index("quantity")["median"]
assert abs(np.median(R["extra_gwh"]) - 2.382) < 5e-3, "extra capacity no longer matches Table 1"


# ---- the schedule (as in step 22) ----------------------------------------------------------------------------------------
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
    size = np.asarray(size, dtype=float)
    f, lo, tot = factor(month), 0.0, np.zeros_like(size)
    for hi, rate in tiers(month):
        tot = tot + np.clip(np.minimum(size, hi) - lo, 0, None) * f * rate
        lo = hi
    return tot


sup = pd.read_csv(RESULTS / "predictions_2027_support.csv")                       # the schedule must agree with step 22
for _, r in sup[sup.event == "May 2026"].iterrows():
    assert abs(float(certs(r.representative_kWh, "2026-05")) - r.certificates_after) < 0.01
    assert abs(float(certs(r.representative_kWh, "2026-04")) - r.certificates_before) < 0.01

months = [str(m) for m in d.index[pre_idx]]
print("pre-period months:", months, "average size:", np.round(avg[pre_idx], 1), "installations:", n_m[pre_idx].round(0))

# ---- A. cost of the extra capacity ---------------------------------------------------------------------------------------
cost = np.zeros(N)
cost_by_month = {}
for i, m in zip(pre_idx, months):
    scale = P["bm"] / avg[i]                                                        # N
    c_act = certs(size_b[i], m)                                                     # 4
    c_cf = certs(size_b[i][None, :] * scale[:, None], m)                            # N x 4
    cm = n_m[i] * (shares[i][None, :] * (c_act[None, :] - c_cf)).sum(1) * PRICE     # A$
    cost += cm
    cost_by_month[m] = float(np.median(cm) / 1e6)
cost_bn = cost / 1e9
ex_gwh = R["extra_gwh"]
net_hh = R["extra_hh"] - R["emb_extra"]                                              # Mt
net_sys = R["extra_sys"] - R["emb_extra"]
gross_hh = R["extra_hh"]
rate_per_kwh = cost / (ex_gwh * 1e6)                                                 # A$ of support per extra kWh


def q(x, lo=5, hi=95):
    return float(np.median(x)), float(np.percentile(x, lo)), float(np.percentile(x, hi))


rows = []
def add(name, x, unit):
    m, lo, hi = q(x)
    rows.append(dict(quantity=name, unit=unit, median=m, p05=lo, p95=hi))


add("Public cost of the extra capacity", cost_bn, "A$ billion")
add("Support per extra kWh", rate_per_kwh, "A$ per kWh")
add("Extra capacity", ex_gwh, "GWh")
add("Net carbon, household view", net_hh, "MtCO2e")
add("Net carbon, system view", net_sys, "MtCO2e")
add("Avoided carbon, household view (gross)", gross_hh, "MtCO2e")
out = {}
for tag, net in (("hh", net_hh), ("sys", net_sys)):
    pos = net > 0
    ratio = cost / (net * 1e6)
    out[f"share_positive_{tag}"] = float(pos.mean())
    out[f"cost_per_t_ratio_of_medians_{tag}"] = float(np.median(cost) / (np.median(net) * 1e6)) if np.median(net) > 0 else np.nan
    out[f"cost_per_t_median_among_positive_{tag}"] = float(np.median(ratio[pos])) if pos.any() else np.nan
    out[f"cost_per_t_p25_among_positive_{tag}"] = float(np.percentile(ratio[pos], 25)) if pos.any() else np.nan
    out[f"cost_per_t_p75_among_positive_{tag}"] = float(np.percentile(ratio[pos], 75)) if pos.any() else np.nan
out["accu_spot_A_per_t"] = float(carbon["accu_generic_spot_price"])
out["cost_containment_A_per_t"] = float(carbon["safeguard_cost_containment_price"])
out["times_accu_hh"] = out["cost_per_t_median_among_positive_hh"] / out["accu_spot_A_per_t"]
out["times_accu_sys"] = out["cost_per_t_median_among_positive_sys"] / out["accu_spot_A_per_t"]
out["cost_per_gross_avoided_t_hh"] = float(np.median(cost / (gross_hh * 1e6)))
out["cost_per_gross_avoided_t_hh_p05"] = float(np.percentile(cost / (gross_hh * 1e6), 5))
out["cost_per_gross_avoided_t_hh_p95"] = float(np.percentile(cost / (gross_hh * 1e6), 95))
out["cost_median_bn"], out["cost_p05_bn"], out["cost_p95_bn"] = q(cost_bn)
out["support_per_extra_kwh_median"] = float(np.median(rate_per_kwh))
out["extra_gwh_median"] = float(np.median(ex_gwh))
out["net_hh_median_Mt"], out["net_sys_median_Mt"] = float(np.median(net_hh)), float(np.median(net_sys))
for k, v in cost_by_month.items():
    out[f"cost_median_{k}_Am"] = v
pd.DataFrame(rows).round(4).to_csv(RESULTS / "public_cost_extra_capacity.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
print({k: round(v, 3) for k, v in out.items()})

# ---- B. marginal cost by size ------------------------------------------------------------------------------------------
w_pre = MWh_s[pre_idx].sum(0) / MWh_s[pre_idx].sum()
Fs = mean_factor(EF26, P["dec"], P["L"])                                              # N x 8
Fbar = Fs @ w_pre                                                                      # kg per kWh, mean over life, state-weighted
sys_mult = 1 - P["r"] / P["eta"]
SIZES = [5, 10, 14, 20, 28, 40, 50]
RULES = [("to April 2026", "2026-04"), ("May 2026 to February 2027", "2026-06"), ("from April 2027", "2027-05")]
mrows = []
for rule, mm in RULES:
    for s in SIZES:
        sup_kwh = float(certs(s + 0.5, mm) - certs(s - 0.5, mm)) * PRICE                # A$ per extra kWh
        mult = np.where(P["S"] > s, 1.0, P["phi"])                                       # marginal discharge multiplier, step 12's own form
        avoided = mult * P["c"] * 365 * P["L"] * Fbar                                    # kg CO2e per extra kWh over its life, household view
        net_h = avoided - P["cf"] * P["uplift"]
        net_s = avoided * sys_mult - P["cf"] * P["uplift"]
        row = dict(rule=rule, size_kWh=s, support_A_per_kWh=sup_kwh)
        for tag, net in (("hh", net_h), ("sys", net_s)):
            pos = net > 0
            row[f"share_net_positive_{tag}"] = float(pos.mean())
            row[f"median_net_kg_per_kWh_{tag}"] = float(np.median(net))
            row[f"median_A_per_net_t_{tag}"] = float(np.median(sup_kwh / (net[pos] / 1000))) if (sup_kwh > 0 and pos.sum() > 50) else np.nan
        mrows.append(row)
M = pd.DataFrame(mrows)
M.round(3).to_csv(RESULTS / "public_cost_marginal_by_size.csv", index=False)
print(M.round(1).to_string(index=False))


def mv(rule, s, col):
    return float(M[(M.rule == rule) & (M.size_kWh == s)][col].iloc[0])


out.update({
    "marg_support_to_apr26_A_per_kWh": mv("to April 2026", 20, "support_A_per_kWh"),
    "marg_share_pos_hh_20kWh": mv("to April 2026", 20, "share_net_positive_hh"),
    "marg_share_pos_sys_20kWh": mv("to April 2026", 20, "share_net_positive_sys"),
    "marg_share_pos_hh_40kWh": mv("to April 2026", 40, "share_net_positive_hh"),
    "marg_share_pos_sys_40kWh": mv("to April 2026", 40, "share_net_positive_sys"),
    "marg_share_pos_hh_10kWh": mv("to April 2026", 10, "share_net_positive_hh"),
    "marg_share_pos_sys_10kWh": mv("to April 2026", 10, "share_net_positive_sys"),
    "marg_A_per_t_hh_10kWh": mv("to April 2026", 10, "median_A_per_net_t_hh"),
    "marg_A_per_t_hh_20kWh": mv("to April 2026", 20, "median_A_per_net_t_hh"),
    "marg_A_per_t_hh_40kWh": mv("to April 2026", 40, "median_A_per_net_t_hh"),
    "marg_A_per_t_sys_10kWh": mv("to April 2026", 10, "median_A_per_net_t_sys"),
    "marg_A_per_t_hh_10kWh_may26": mv("May 2026 to February 2027", 10, "median_A_per_net_t_hh"),
    "marg_support_28_may26_A_per_kWh": mv("May 2026 to February 2027", 40, "support_A_per_kWh"),
})

# ---- C. the whole program --------------------------------------------------------------------------------------------------
all_months = [str(m) for m in d.index]
fleet_cost = sum(n_m[i] * (shares[i] * certs(size_b[i], m)).sum() * PRICE for i, m in enumerate(all_months))   # A$
fl_hh, fl_sys = R["fleet_hh"] - R["emb_fleet"], R["fleet_sys"] - R["emb_fleet"]
fl_rows = []
for tag, net in (("household view", fl_hh), ("system view", fl_sys)):
    pos = net > 0
    fl_rows.append(dict(view=tag, cost_bn=fleet_cost / 1e9, net_Mt_median=float(np.median(net)), share_positive=float(pos.mean()),
                        A_per_t_ratio_of_medians=float(fleet_cost / (np.median(net) * 1e6)) if np.median(net) > 0 else np.nan,
                        A_per_t_median_among_positive=float(np.median(fleet_cost / (net[pos] * 1e6)))))
pd.DataFrame(fl_rows).round(3).to_csv(RESULTS / "public_cost_whole_program.csv", index=False)
print(pd.DataFrame(fl_rows).round(3).to_string(index=False))
out["fleet_cost_bn"] = fleet_cost / 1e9
out["fleet_net_hh_Mt"], out["fleet_net_sys_Mt"] = float(np.median(fl_hh)), float(np.median(fl_sys))
out["fleet_A_per_t_hh"] = fl_rows[0]["A_per_t_ratio_of_medians"]
out["fleet_A_per_t_sys"] = fl_rows[1]["A_per_t_ratio_of_medians"]
out["fleet_share_positive_sys"] = fl_rows[1]["share_positive"]

# ---- D. observed throughput ------------------------------------------------------------------------------------------------
c_lo = float(thr_["german_home_storage_equivalent_full_cycles_per_year_low"]) / 365
c_hi = float(thr_["german_home_storage_equivalent_full_cycles_per_year_high"]) / 365
Q = {k: v.copy() for k, v in P.items()}
Q["c"] = np.random.default_rng(SEED + 24).uniform(c_lo, c_hi, N)
R2 = run(Q)
srows = []
for tag, RR in (("main (c 0.4 to 0.8)", R), (f"observed cycling (c {c_lo:.2f} to {c_hi:.2f})", R2)):
    for view, key in (("household view", "extra_hh"), ("system view", "extra_sys")):
        net = RR[key] - RR["emb_extra"]
        pos = net > 0
        srows.append(dict(run=tag, view=view, net_Mt_median=float(np.median(net)), net_Mt_p05=float(np.percentile(net, 5)),
                          net_Mt_p95=float(np.percentile(net, 95)), share_positive=float(pos.mean()),
                          return_median=float(np.median(RR[key] / RR["emb_extra"])),
                          A_per_t_median_among_positive=float(np.median(cost[pos] / (net[pos] * 1e6))) if pos.any() else np.nan))
SA = pd.DataFrame(srows)
SA.round(3).to_csv(RESULTS / "throughput_anchor_sensitivity.csv", index=False)
print(SA.round(3).to_string(index=False))
out["c_obs_lo"], out["c_obs_hi"] = c_lo, c_hi
for i, key in enumerate(["main_hh", "main_sys", "obs_hh", "obs_sys"]):
    out[f"{key}_net_Mt"], out[f"{key}_share_pos"] = float(SA.net_Mt_median[i]), float(SA.share_positive[i])
    out[f"{key}_net_p05"], out[f"{key}_net_p95"] = float(SA.net_Mt_p05[i]), float(SA.net_Mt_p95[i])
    out[f"{key}_A_per_t"] = float(SA.A_per_t_median_among_positive[i])

# plausibility against AEMO: window energy per day against the model's average discharge per installation per day
window_kwh = float(thr_["aemo_evening_peak_import_reduction_kW_Q2_2026"]) * float(thr_["aemo_evening_peak_window_hours"])
Dm = ns["discharge"](P)                                                               # N x 15, GWh a year per monthly cohort
per_day = Dm.sum(1) * 1e6 / n_m.sum() / 365                                           # kWh per installation per day, whole fleet
out["aemo_window_kWh_per_day"] = window_kwh
out["model_discharge_kWh_per_day_median"], out["model_discharge_kWh_per_day_p05"], out["model_discharge_kWh_per_day_p95"] = (
    float(np.median(per_day)), float(np.percentile(per_day, 5)), float(np.percentile(per_day, 95)))
out["share_draws_below_aemo_window"] = float((per_day < window_kwh).mean())
print("AEMO window kWh/day", window_kwh, "model discharge kWh/day median", np.median(per_day), "share of draws below window", (per_day < window_kwh).mean())
save_numbers("24", out)
