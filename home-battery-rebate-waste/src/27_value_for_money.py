"""Step 27. Value for money: public cost per kWh and per kW of evening capacity against utility-scale storage.
  Input : results/australia_home_batteries_monthly.csv (step 1), the step 12 model (draws, discharge and carbon return),
          data/raw/gencost_storage_costs_published.csv (CSIRO GenCost 2025-26, total cost of utility-scale batteries),
          data/raw/field_throughput_published.csv (AEMO evening-peak import reduction of battery households)
  Output: results/value_for_money_by_size.csv, value_for_money_by_rule.csv, value_for_money_cycling_check.csv,
          numbers_27.json, figures/fig_value_for_money.png

Question: is the public money buying evening capacity at a price that compares with what a utility-scale battery costs?

The comparison is deliberately one-sided in the home battery's favour on cost and fair on energy:
  * The public pays only the rebate. A utility-scale kWh in GenCost is the WHOLE cost (battery plus balance of plant, before any
    subsidy, real 2025 dollars). So the rebate is set against the whole utility cost, not against a subsidy-equivalent.
  * A home battery also gives backup, bill and network value that a utility battery does not; none of that is counted here.
Four measures of what a household battery delivers, from the loosest to the most observed:
  1. nameplate kWh (what the rebate is paid on);
  2. modelled cycled kWh: min(size, S*) + phi x (size - S*), the step 12 draws (S* ~ U(8,16), phi ~ U(0,0.3));
  3. the kWh a battery household moves into the evening each day, observed: AEMO's 0.7 kW fall in average import over the 5-hour
     evening peak (16:00 to 21:00) = 3.5 kWh a day. This is a LOWER bound on daily discharge, because batteries keep
     discharging after 21:00, and it is the national average for all battery households, not only the program's;
  4. kW of average evening reduction (0.7 kW). A utility battery is rated in peak kW, a household figure here is an average over a
     window, so this measure is not like for like and is shown as a secondary result.
A utility battery is assumed to deliver one full cycle a day when its A$ per kWh of capacity is turned into A$ per daily kWh
(ASSUMPTION; GenCost does not give a duty). Break-evens are given so that the assumption can be replaced.

The same observation is also used once as a check on the weakest input of the carbon result (cycling): the model's daily discharge
per installed battery is compared with the 3.5 kWh a day, and the carbon returns of step 12 are scaled down to that figure as a
bound (it counts only the evening window, so it understates what batteries discharge).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from common import FIGURES, RAW, RESULTS, SEED, save_numbers
from style import apply_style, panel_letter

SRC = (Path(__file__).resolve().parent / "12_net_carbon_outcome.py").read_text()
MARK = "rng = np.random.default_rng(SEED)\nP = draws(rng)"
assert MARK in SRC, "step 12 changed: update the marker in step 27"
ns = {"__file__": str(Path(__file__).resolve().parent / "12_net_carbon_outcome.py"), "__name__": "step12_model"}
exec(compile(SRC.split(MARK)[0], "12_net_carbon_outcome.py (model part)", "exec"), ns)
d, n_m, avg, tot = ns["d"], ns["n_m"], ns["avg"], ns["tot"]
P = ns["draws"](np.random.default_rng(SEED))
R = ns["run"](P)
N = ns["N"]
assert abs(np.median(R["extra_gwh"]) - 2.382) < 5e-3, "extra capacity no longer matches Table 1"

# ---- sourced inputs --------------------------------------------------------------------------------------------------------------------
GC = pd.read_csv(RAW / "gencost_storage_costs_published.csv").set_index("series")
FT = pd.read_csv(RAW / "field_throughput_published.csv").set_index("series")
g = lambda s: float(GC.loc[s, "value"])
UTIL_KWH = {h: g(f"utility_storage_{h}h_total_cost") for h in (1, 2, 4, 8)}
UTIL_KW = {h: g(f"utility_storage_{h}h_total_cost_per_kw") for h in (1, 2, 4, 8)}
for h in UTIL_KWH:                                                     # A$/kW = A$/kWh x hours (GenCost's own note)
    assert abs(UTIL_KWH[h] * h - UTIL_KW[h]) <= 1.0, f"GenCost per-kW does not match per-kWh x duration at {h} h"
HOME_PER_KWH = g("household_battery_cost_per_kwh")
EVE_KW = float(FT.loc["aemo_evening_peak_import_reduction_kW_Q2_2026", "value"])           # 0.7
EVE_H = float(FT.loc["aemo_evening_peak_window_hours", "value"])                           # 5
EVE_KWH = EVE_KW * EVE_H                                                                   # 3.5 kWh a day

PRICE = 40.0
RULES = {"old rule (Feb-Mar 2026 mix, factor 8.4)": dict(tiers=[(50, 1.0)], F=8.4, window=("2026-02", "2026-03")),
         "May 2026 rule (Jul-Sep 2026 mix, factor 6.8)": dict(tiers=[(14, 1.0), (28, 0.6), (50, 0.15)], F=6.8, window=("2026-07", "2026-09")),
         "April 2027 rule (Jul-Sep 2026 mix, factor 5.0)": dict(tiers=[(14, 1.0), (25, 0.3)], F=5.0, window=("2026-07", "2026-09"))}


def support(size, tiers, F):
    """A$ of public support for a battery of the given size (usable kWh): certificates x A$40."""
    size = np.atleast_1d(np.asarray(size, float))
    out = np.zeros_like(size)
    lo = 0.0
    for hi, rate in tiers:
        out += np.clip(np.minimum(size, hi) - lo, 0, None) * F * rate
        lo = hi
    return out * PRICE


S_, PHI_ = P["S"][:, None], P["phi"][:, None]
cycled = lambda size: np.minimum(size[None, :], S_) + PHI_ * np.clip(size[None, :] - S_, 0, None)        # N x G
GRID = np.arange(5, 61, 1.0)
CY = cycled(GRID)
q3 = lambda x, ax=0: np.percentile(x, [50, 5, 95], axis=ax)

# ---- by size ---------------------------------------------------------------------------------------------------------------------------
srows = []
for name, r in RULES.items():
    sp = support(GRID, r["tiers"], r["F"])
    per_cy = sp[None, :] / CY
    m, lo, hi = q3(per_cy)
    cyc_m = np.median(CY, axis=0)
    for i, s in enumerate(GRID):
        srows.append(dict(rule=name, size_kWh=s, support_A=sp[i], support_per_nameplate_kWh_A=sp[i] / s, cycled_kWh_median=cyc_m[i],
                          support_per_cycled_kWh_A_median=m[i], support_per_cycled_kWh_A_p5=lo[i], support_per_cycled_kWh_A_p95=hi[i]))
BS = pd.DataFrame(srows)
BS.round(2).to_csv(RESULTS / "value_for_money_by_size.csv", index=False)


def crossing(rule, level):
    t = BS[BS.rule == rule].set_index("size_kWh").support_per_cycled_kWh_A_median
    above = t[t > level]
    return float(above.index.min()) if len(above) else np.nan


# ---- by rule, on the observed size mix ------------------------------------------------------------------------------------------------
REP = np.array([9.0, 21.0, 38.0, 62.0])                                 # band sizes, rescaled by month as in step 12


def mix(window):
    w = d.loc[window[0]:window[1]]
    sh = w[["pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh"]].values / 100
    sh = sh / sh.sum(1, keepdims=True)
    sz = REP[None, :] * (w.avg_size_kWh.values / (sh * REP).sum(1))[:, None]
    return sh.mean(0), sz.mean(0), float(w.avg_size_kWh.mean())


rrows = []
for name, r in RULES.items():
    sh, sz, avg_sz = mix(r["window"])
    sup_i = float((sh * support(sz, r["tiers"], r["F"])).sum())                # A$ per install
    cyc_i = (sh[None, :] * np.minimum(sz[None, :], S_) + sh[None, :] * PHI_ * np.clip(sz[None, :] - S_, 0, None)).sum(1)   # kWh per install, N draws
    per_cy = sup_i / cyc_i
    daily_model = cyc_i * P["c"]
    row = dict(rule=name, average_size_kWh=float((sh * sz).sum()), support_per_install_A=sup_i, support_per_nameplate_kWh_A=sup_i / float((sh * sz).sum()),
               cycled_kWh_per_install_median=np.median(cyc_i), support_per_cycled_kWh_A_median=np.median(per_cy),
               support_per_cycled_kWh_A_p5=np.percentile(per_cy, 5), support_per_cycled_kWh_A_p95=np.percentile(per_cy, 95),
               modelled_daily_discharge_kWh_median=np.median(daily_model),
               support_per_observed_daily_evening_kWh_A=sup_i / EVE_KWH, support_per_kW_average_evening_A=sup_i / EVE_KW,
               support_share_of_household_price_pct=100 * sup_i / (HOME_PER_KWH * float((sh * sz).sum())))
    for h in (2, 4, 8):
        row[f"ratio_per_cycled_kWh_to_utility_{h}h"] = np.median(per_cy) / UTIL_KWH[h]
        row[f"ratio_per_observed_daily_kWh_to_utility_{h}h"] = row["support_per_observed_daily_evening_kWh_A"] / UTIL_KWH[h]
        row[f"ratio_per_kW_to_utility_{h}h"] = row["support_per_kW_average_evening_A"] / UTIL_KW[h]
        row[f"breakeven_evening_reduction_kW_{h}h"] = sup_i / UTIL_KW[h]
        row[f"breakeven_daily_evening_kWh_{h}h"] = sup_i / UTIL_KWH[h]
    row["first_size_above_utility_4h_per_cycled_kWh"] = crossing(name, UTIL_KWH[4])
    row["first_size_above_utility_2h_per_cycled_kWh"] = crossing(name, UTIL_KWH[2])
    rrows.append(row)
BR = pd.DataFrame(rrows)
BR.round(3).to_csv(RESULTS / "value_for_money_by_rule.csv", index=False)
pd.set_option("display.width", 250)
print(BR.set_index("rule").T.round(2).to_string())

# ---- the cycling check -------------------------------------------------------------------------------------------------------------------
D_fleet = ns["discharge"](P).sum(1) * 1e6 / 365 / n_m.sum()               # kWh per installed battery per day, fleet to September 2026, N draws
s_obs = EVE_KWH / D_fleet                                                  # observed evening kWh over modelled daily discharge
emb_f, emb_x = R["emb_fleet"], R["emb_extra"]
ret = {"fleet household": R["fleet_hh"] / emb_f, "fleet system": R["fleet_sys"] / emb_f,
       "extra capacity household": R["extra_hh"] / emb_x, "extra capacity system": R["extra_sys"] / emb_x}
crows = []
for k, v in ret.items():
    v1 = v * s_obs
    crows.append(dict(quantity=k, return_model_median=np.median(v), share_above_1_model_pct=100 * np.mean(v > 1),
                      return_scaled_to_observed_median=np.median(v1), return_scaled_p5=np.percentile(v1, 5), return_scaled_p95=np.percentile(v1, 95),
                      share_above_1_scaled_pct=100 * np.mean(v1 > 1)))
CK = pd.DataFrame(crows)
CK["model_daily_discharge_per_battery_kWh_median"] = np.median(D_fleet)
CK["observed_evening_kWh"] = EVE_KWH
CK["scale_observed_over_model_median"] = np.median(s_obs)
CK["scale_observed_over_model_p5"] = np.percentile(s_obs, 5)
CK["scale_observed_over_model_p95"] = np.percentile(s_obs, 95)
CK.round(3).to_csv(RESULTS / "value_for_money_cycling_check.csv", index=False)
print(CK.round(2).to_string(index=False))
assert abs(CK.set_index("quantity").loc["extra capacity household", "return_model_median"] - 3.06) < 0.05, "extra capacity return no longer matches step 12"

# ---- numbers for the manuscript checks ----------------------------------------------------------------------------------------------------
num = {"evening_kw": EVE_KW, "evening_window_h": EVE_H, "evening_kwh_per_day": EVE_KWH, "home_price_per_kwh": HOME_PER_KWH, "support_price_per_certificate": PRICE}
for h in (1, 2, 4, 8):
    num[f"utility_{h}h_per_kwh"] = UTIL_KWH[h]
    num[f"utility_{h}h_per_kw"] = UTIL_KW[h]
for i, (name, r) in zip(("old", "may26", "apr27"), RULES.items()):
    row = BR[BR.rule == name].iloc[0]
    for c_ in BR.columns[1:]:
        num[f"{i}_{c_}"] = row[c_]
for _, r in CK.iterrows():
    key = r.quantity.replace(" ", "_")
    for c_ in ("return_model_median", "return_scaled_to_observed_median", "return_scaled_p5", "return_scaled_p95", "share_above_1_scaled_pct", "share_above_1_model_pct"):
        num[f"cycling_{key}_{c_}"] = r[c_]
num["cycling_model_daily_discharge_median"] = float(np.median(D_fleet))
num["cycling_scale_median"] = float(np.median(s_obs))
num["cycling_scale_p5"] = float(np.percentile(s_obs, 5))
num["cycling_scale_p95"] = float(np.percentile(s_obs, 95))
save_numbers("27", num)

# ---- figure ----------------------------------------------------------------------------------------------------------------------------
apply_style()
O, B, GY, GR = "#B5470B", "#12436D", "#5A5A5A", "#2E7D32"
fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw=dict(wspace=.78, width_ratios=[1.1, 1]))
a = ax[0]
for (name, r), col, ls in zip(RULES.items(), (GY, O, B), ("-", "-", "--")):
    t = BS[BS.rule == name]
    a.plot(t.size_kWh, t.support_per_cycled_kWh_A_median, color=col, lw=1.4, ls=ls)
    if "May" in name:
        a.fill_between(t.size_kWh, t.support_per_cycled_kWh_A_p5, t.support_per_cycled_kWh_A_p95, color=col, alpha=.15, lw=0)
for h, y in ((2, UTIL_KWH[2]), (4, UTIL_KWH[4]), (8, UTIL_KWH[8])):
    a.axhline(y, color=GR, lw=0.8, ls=":")
    a.text(60.8, y, f"utility {h} h", color=GR, fontsize=6.5, va="center")
a.set_xlim(5, 60); a.set_ylim(0, 1100)
a.text(6, 1020, "old rule", color=GY, fontsize=7)
a.text(6, 940, "May 2026 rule", color=O, fontsize=7)
a.text(6, 860, "April 2027 rule (dashed)", color=B, fontsize=7)
a.set_xlabel("Battery size (usable kWh)"); a.set_ylabel("Public support per cycled kWh (A$)")
a.set_title("Support per kWh actually cycled"); panel_letter(a, "a", dx=-0.3)
a = ax[1]
labs, vals, cols = [], [], []
for (name, r), col in zip(RULES.items(), (GY, O, B)):
    row = BR[BR.rule == name].iloc[0]
    labs.append({"old": "Old rule", "May": "May 2026 rule", "Apri": "April 2027 rule"}[name.split(" ")[0] if name.startswith(("old", "May")) else "Apri"])
    vals.append(row.support_per_observed_daily_evening_kWh_A); cols.append(col)
for h in (2, 4, 8):
    labs.append(f"Utility {h} h battery"); vals.append(UTIL_KWH[h]); cols.append(GR)
y = np.arange(len(vals))[::-1]
a.barh(y, vals, color=cols, height=0.62)
a.set_yticks(y); a.set_yticklabels(labs)
for yy, v in zip(y, vals):
    a.text(v + 50, yy, f"{v:,.0f}", va="center", fontsize=7)
a.set_xlim(0, 3500)
a.set_xlabel("A$ per kWh moved into the evening each day")
a.set_title("Rebate against whole utility cost"); panel_letter(a, "b", dx=-0.62)
fig.savefig(FIGURES / "fig_value_for_money.png"); plt.close(fig)
print("figure saved")
