"""Step 26. End-of-life roadmap and stewardship levy for the home batteries the program is buying.
  Input : results/australia_home_batteries_monthly.csv (step 1), the step 12 model (draws, extra capacity),
          data/raw/program_volume_scenarios_published.csv, data/raw/end_of_life_costs_and_arisings_published.csv,
          results/numbers_24.json (public cost and support of the extra capacity), data/raw/battery_product_specs.csv (kg per kWh range, via step 4)
  Output: results/eol_roadmap_by_year.csv, eol_roadmap_summary.csv, eol_roadmap_timing_profiles.csv, eol_levy_cases.csv,
          eol_levy_extra_capacity.csv, numbers_26.json, figures/fig_eol_roadmap.png

Question: how much battery will reach the end of its life each year, when, and what would an upstream
stewardship levy have to be to pay for collecting and recycling it?

Steps 4 and 8 projected waste from the capacity installed to September 2026 and from the EXTRA capacity. This step
projects the whole program, because a stewardship scheme has to be sized for all of it:
  cohorts    : the 15 observed monthly cohorts (July 2025 to September 2026, step 1) plus future months, October 2026 to
               December 2030 (the program closes on 31 December 2030), spread evenly over those 51 months
               (ASSUMPTION; two other profiles are run as a timing check)
  scenarios  : installed to September 2026 only (no further installs: the floor, not a forecast);
               the government's 40 GWh by 2030; the Clean Energy Council's 59.2 GWh by 2029-30 "on current trends".
               The 15 GWh tapered scenario of Modo Energy (March 2026) is already below the capacity installed.
               The scenario totals are read as cumulative program capacity at the end of 2030 (their definitions differ a little).
  retirement : Weibull, mean life L ~ U(10,15) years, shape k ~ U(3,6), the same draws as step 4 (first 10,000)
  mass       : U(10.9, 13.9) kg per kWh (step 4); not the QLD pilot's 80 kg per unit, which cannot be tied to a size
  scope      : program batteries only. Batteries installed before July 2025 and the rest of the lithium-ion stream are left out,
               so the tonnages are a lower bound for home storage and a part of the national lithium-ion stream.

Levy (ASSUMPTIONS flagged; every cost is a published price, none is a forecast):
  cost per kg   : three sourced cases, A$4.50 (B-Cycle metro collection 2.50 + sorting 1 + processing 1), A$8.50 (the lower
                  Queensland pilot recycler price; also B-Cycle remote collection 6.50 + 2), A$14.95 (the upper pilot price).
                  The pilot prices are small-volume gate prices for 15 batteries; the B-Cycle rates are for consumer batteries.
                  No scheme rate for stationary lithium-ion storage was found. The levy is therefore shown as a line over
                  A$0 to A$16 per kg, with the three cases marked.
  prepaid levy  : a levy collected at installation has to cover a cost that falls on average a life later, so it is the
                  cost times the expected discount factor over the Weibull life. Real discount rates of 0%, 3% and 7% a
                  year are ASSUMPTIONS (not sourced here).
  The levy is also set against the support per kWh (A$272 on the first tier at factor 6.8, A$200 at factor 5.0) and against the
  GenCost household battery price (A$1,100 per kWh, installed, before subsidy).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.special import gamma

from common import FIGURES, M_DRAWS, RAW, RESULTS, SEED, save_numbers
from style import apply_style, panel_letter

SRC = (Path(__file__).resolve().parent / "12_net_carbon_outcome.py").read_text()
MARK = "rng = np.random.default_rng(SEED)\nP = draws(rng)"
assert MARK in SRC, "step 12 changed: update the marker in step 26"
ns = {"__file__": str(Path(__file__).resolve().parent / "12_net_carbon_outcome.py"), "__name__": "step12_model"}
exec(compile(SRC.split(MARK)[0], "12_net_carbon_outcome.py (model part)", "exec"), ns)
draws, d, n_m, avg, pre_idx = ns["draws"], ns["d"], ns["n_m"], ns["avg"], ns["pre_idx"]
P = draws(np.random.default_rng(SEED))
extra = ((avg[None, pre_idx] - P["bm"][:, None]) * n_m[None, pre_idx]).sum(1) / 1e6
assert abs(np.median(extra) - 2.382) < 5e-3, "extra capacity no longer matches Table 1"

M = M_DRAWS
Lm, km = P["L"][:M], P["k"][:M]
rng = np.random.default_rng(SEED + 26)
KGK = rng.uniform(10.9, 13.9, M)                                 # kg per kWh, as step 4
YEARS = np.arange(2026, 2061)

# ---- sourced inputs --------------------------------------------------------------------------------------------------------------------
VOL = pd.read_csv(RAW / "program_volume_scenarios_published.csv").set_index("series")
EOL = pd.read_csv(RAW / "end_of_life_costs_and_arisings_published.csv").set_index("series")
GC = pd.read_csv(RAW / "gencost_storage_costs_published.csv").set_index("series")
v = lambda tab, s: float(tab.loc[s, "value"])
T_GOV, T_CEC = v(VOL, "program_target_capacity_2030"), v(VOL, "current_trend_capacity_2029_30")
T_TAPER = v(VOL, "program_taper_capacity_2030")
C_LOW = v(EOL, "bcycle_collection_metro") + v(EOL, "bcycle_sorting") + v(EOL, "bcycle_processing")      # 4.50
C_MID = v(EOL, "recycler_price_low")                                                                 # 8.50
C_HIGH = v(EOL, "recycler_price_high")                                                               # 14.95
assert abs(C_MID - (v(EOL, "bcycle_collection_remote") + v(EOL, "bcycle_sorting") + v(EOL, "bcycle_processing"))) < 1e-9
CSIRO_NOW, CSIRO_2036 = v(EOL, "li_ion_waste_per_year_national"), v(EOL, "li_ion_waste_2036_csiro_web")
HOUSEHOLD_PER_KWH = v(GC, "household_battery_cost_per_kwh")
PRICE, F_NOW, F_APR27 = 40.0, 6.8, 5.0
SUP_NOW, SUP_APR27 = F_NOW * PRICE, F_APR27 * PRICE                                                  # A$ per kWh on the first tier
N24 = json.loads((RESULTS / "numbers_24.json").read_text())

# ---- cohorts ---------------------------------------------------------------------------------------------------------------------------
w_obs = d.MWh_national.values / 1000                              # GWh in each of the 15 observed monthly cohorts
t_obs = 2025.5 + np.arange(15) / 12 + 1 / 24                      # cohort mid-month, decimal years (as step 4)
OBS = float(w_obs.sum())
NF = 51                                                           # October 2026 to December 2030
t_fut = 2025.5 + (15 + np.arange(NF)) / 12 + 1 / 24
assert t_fut[-1] < 2031.0 and t_fut[-1] > 2030.9, "future cohorts must end in December 2030"
print(f"installed July 2025 to September 2026 (step 1): {OBS:.2f} GWh; the 15 GWh tapered scenario is {'below' if T_TAPER < OBS else 'above'} that")


def profile(kind):
    x = np.arange(NF)
    r = {"even": np.ones(NF), "declining": (NF - x).astype(float), "rising": (x + 1).astype(float)}[kind]
    return r / r.sum()


def retire(t, w):
    """GWh retiring in each calendar year 2026-2060, for each of the M draws. t: cohort times, w: cohort GWh."""
    lam = (Lm / gamma(1 + 1 / km))[:, None]
    kk = km[:, None]
    F = lambda a: 1 - np.exp(-(np.clip(a, 0, None)[None, :] / lam) ** kk)
    return np.stack([(w[None, :] * (F(Y + 1 - t) - F(Y - t))).sum(1) for Y in YEARS], axis=1)


def scenario(total, kind="even"):
    rem = max(total - OBS, 0.0)
    t = np.concatenate([t_obs, t_fut]) if rem > 0 else t_obs
    w = np.concatenate([w_obs, rem * profile(kind)]) if rem > 0 else w_obs
    return t, w


SCEN = [("inst", "Installed to September 2026 only", OBS), ("gov40", "Government target, 40 GWh by 2030", T_GOV),
        ("cec59", "Clean Energy Council trend, 59.2 GWh", T_CEC)]
qs = lambda x, ax=0: np.percentile(x, [50, 2.5, 97.5], axis=ax)
byyear, summ, store = [], [], {}
for tag, label, total in SCEN:
    t, w = scenario(total)
    G = retire(t, w)                                              # M x 35, GWh
    K = G * KGK[:, None]                                          # kt (GWh x kg per kWh = kt)
    store[tag] = (G, K)
    med_k, lo_k, hi_k = qs(K)
    med_g = np.median(G, axis=0)
    for i, y in enumerate(YEARS):
        byyear.append(dict(scenario=tag, year=int(y), eol_GWh_median=med_g[i], eol_kt_median=med_k[i], eol_kt_low_2_5=lo_k[i], eol_kt_high_97_5=hi_k[i]))
    pk, py = K.max(1), YEARS[K.argmax(1)]
    cum = np.cumsum(K, axis=1)
    tot_cap = float(w.sum())
    row = dict(scenario=tag, label=label, program_capacity_GWh=tot_cap,
               peak_kt_per_year_median=np.median(pk), peak_kt_low=np.percentile(pk, 2.5), peak_kt_high=np.percentile(pk, 97.5),
               peak_year_median=np.median(py), peak_year_low=np.percentile(py, 2.5), peak_year_high=np.percentile(py, 97.5),
               kt_2036_median=med_k[list(YEARS).index(2036)], kt_2036_low=lo_k[list(YEARS).index(2036)], kt_2036_high=hi_k[list(YEARS).index(2036)],
               **{f"cum_kt_to_{Y}_median": np.median(cum[:, list(YEARS).index(Y)]) for Y in (2035, 2040, 2050)},
               **{f"cum_kt_to_{Y}_low": np.percentile(cum[:, list(YEARS).index(Y)], 2.5) for Y in (2040,)},
               **{f"cum_kt_to_{Y}_high": np.percentile(cum[:, list(YEARS).index(Y)], 97.5) for Y in (2040,)},
               total_mass_kt_median=np.median(tot_cap * KGK),
               peak_over_csiro_3300_t=np.median(pk) * 1000 / CSIRO_NOW,
               share_of_csiro_2036_projection_pct=100 * med_k[list(YEARS).index(2036)] / (CSIRO_2036 / 1000))
    summ.append(row)
BY = pd.DataFrame(byyear)
SM = pd.DataFrame(summ)
BY.round(3).to_csv(RESULTS / "eol_roadmap_by_year.csv", index=False)
SM.round(3).to_csv(RESULTS / "eol_roadmap_summary.csv", index=False)
print(SM.set_index("scenario")[["program_capacity_GWh", "peak_kt_per_year_median", "peak_kt_low", "peak_kt_high", "peak_year_median", "peak_year_low", "peak_year_high",
                                "kt_2036_median", "cum_kt_to_2040_median", "cum_kt_to_2050_median", "total_mass_kt_median",
                                "peak_over_csiro_3300_t", "share_of_csiro_2036_projection_pct"]].round(2).T.to_string())

# ---- timing check: three installation profiles for the 40 GWh case --------------------------------------------------------------------
trows = []
for kind in ("even", "declining", "rising"):
    t, w = scenario(T_GOV, kind)
    K = retire(t, w) * KGK[:, None]
    pk, py = K.max(1), YEARS[K.argmax(1)]
    trows.append(dict(profile=kind, peak_kt_median=np.median(pk), peak_year_median=np.median(py), peak_year_low=np.percentile(py, 2.5), peak_year_high=np.percentile(py, 97.5)))
TP = pd.DataFrame(trows)
TP.round(3).to_csv(RESULTS / "eol_roadmap_timing_profiles.csv", index=False)
print(TP.round(2).to_string(index=False))

# ---- levy ------------------------------------------------------------------------------------------------------------------------------
ages = np.arange(0.025, 45, 0.05)                                 # age at retirement, years (mid-points of 0.05-year steps)
lamv = (Lm / gamma(1 + 1 / km))[:, None]
Fa = lambda a: 1 - np.exp(-(np.clip(a, 0, None)[None, :] / lamv) ** km[:, None])
pmass = Fa(ages + 0.025) - Fa(ages - 0.025)                       # probability of retiring in each age step
assert np.allclose(pmass.sum(1), 1, atol=1e-3)
DISC = {0.0: np.ones(M)}
for r_ in (0.03, 0.07):
    DISC[r_] = (pmass * (1 + r_) ** (-ages[None, :])).sum(1)      # expected discount factor from installation to retirement
print("expected discount factor over life: " + ", ".join(f"{int(r_ * 100)}% -> {np.median(f):.3f}" for r_, f in DISC.items()))

CASES = [("low", "B-Cycle metro collection, sorting and processing", C_LOW), ("mid", "Queensland pilot recycler price, lower", C_MID),
         ("high", "Queensland pilot recycler price, upper", C_HIGH)]
lrows = []
for tag, label, c in CASES:
    for r_ in (0.0, 0.03, 0.07):
        per_kwh = c * KGK * DISC[r_]                              # A$ per kWh to hold at installation
        row = dict(case=tag, label=label, cost_A_per_kg=c, discount_rate_pct=r_ * 100, levy_A_per_kWh_median=np.median(per_kwh),
                   levy_A_per_kWh_low=np.percentile(per_kwh, 2.5), levy_A_per_kWh_high=np.percentile(per_kwh, 97.5),
                   pct_of_first_tier_support_now=100 * np.median(per_kwh) / SUP_NOW, pct_of_first_tier_support_apr27=100 * np.median(per_kwh) / SUP_APR27,
                   pct_of_household_battery_price=100 * np.median(per_kwh) / HOUSEHOLD_PER_KWH)
        for tag2, _, total in SCEN[1:]:
            row[f"liability_A_bn_{tag2}_undiscounted"] = np.median(total * KGK * c) / 1000
            row[f"prepaid_A_bn_{tag2}"] = np.median(total * per_kwh) / 1000
        lrows.append(row)
LV = pd.DataFrame(lrows)
LV.round(3).to_csv(RESULTS / "eol_levy_cases.csv", index=False)
print(LV[["case", "cost_A_per_kg", "discount_rate_pct", "levy_A_per_kWh_median", "levy_A_per_kWh_low", "levy_A_per_kWh_high", "pct_of_first_tier_support_now",
          "pct_of_household_battery_price", "liability_A_bn_gov40_undiscounted", "prepaid_A_bn_gov40"]].round(2).to_string(index=False))

# ---- the extra capacity ---------------------------------------------------------------------------------------------------------------
ex = extra[:M]
erows = []
for tag, label, c in CASES:
    liab = ex * KGK * c                                           # A$ million
    erows.append(dict(case=tag, cost_A_per_kg=c, extra_GWh_median=np.median(ex), mass_kt_median=np.median(ex * KGK),
                      liability_A_million_median=np.median(liab), liability_A_million_low=np.percentile(liab, 2.5), liability_A_million_high=np.percentile(liab, 97.5),
                      public_cost_A_million=N24["cost_median_bn"] * 1000, liability_pct_of_public_cost=100 * np.median(liab) / (N24["cost_median_bn"] * 1000),
                      liability_per_extra_kWh_A=np.median(KGK * c), support_per_extra_kWh_A=N24["support_per_extra_kwh_median"],
                      liability_pct_of_support_per_extra_kWh=100 * np.median(KGK * c) / N24["support_per_extra_kwh_median"]))
EX = pd.DataFrame(erows)
EX.round(3).to_csv(RESULTS / "eol_levy_extra_capacity.csv", index=False)
print(EX.round(2).to_string(index=False))

# ---- numbers for the manuscript checks --------------------------------------------------------------------------------------------------
num = {"observed_capacity_GWh": OBS, "taper_scenario_GWh": T_TAPER, "future_months": NF, "cost_low_A_per_kg": C_LOW, "cost_mid_A_per_kg": C_MID, "cost_high_A_per_kg": C_HIGH,
       "support_per_kwh_now": SUP_NOW, "support_per_kwh_apr27": SUP_APR27, "household_price_per_kwh": HOUSEHOLD_PER_KWH, "csiro_now_t": CSIRO_NOW, "csiro_2036_t": CSIRO_2036,
       "mass_kg_per_kwh_median": float(np.median(KGK))}
for _, r in SM.iterrows():
    for c_ in SM.columns[2:]:
        num[f"{r.scenario}_{c_}"] = r[c_]
for _, r in TP.iterrows():
    num[f"timing_{r.profile}_peak_year_median"] = r.peak_year_median
    num[f"timing_{r.profile}_peak_kt_median"] = r.peak_kt_median
for _, r in LV.iterrows():
    key = f"levy_{r.case}_{int(r.discount_rate_pct)}pct"
    for c_ in ("levy_A_per_kWh_median", "levy_A_per_kWh_low", "levy_A_per_kWh_high", "pct_of_first_tier_support_now", "pct_of_first_tier_support_apr27",
               "pct_of_household_battery_price", "liability_A_bn_gov40_undiscounted", "liability_A_bn_cec59_undiscounted", "prepaid_A_bn_gov40", "prepaid_A_bn_cec59"):
        num[f"{key}_{c_}"] = r[c_]
for _, r in EX.iterrows():
    for c_ in EX.columns[1:]:
        num[f"extra_{r.case}_{c_}"] = r[c_]
for r_, f in DISC.items():
    num[f"discount_factor_{int(r_ * 100)}pct_median"] = float(np.median(f))
save_numbers("26", num)

# ---- figure ----------------------------------------------------------------------------------------------------------------------------
apply_style()
O, B, GY = "#B5470B", "#12436D", "#5A5A5A"
fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw=dict(wspace=.38))
a = ax[0]
LAB = {"inst": (GY, f"{OBS:.1f} GWh installed to September 2026"), "gov40": (B, "40 GWh by 2030 (government target)"), "cec59": (O, "59.2 GWh by 2030 (Clean Energy Council trend)")}
for tag in ("inst", "gov40", "cec59"):
    col = LAB[tag][0]
    s_ = BY[(BY.scenario == tag) & (BY.year.between(2030, 2055))]
    a.plot(s_.year, s_.eol_kt_median, color=col, lw=1.5)
    if tag == "gov40":
        a.fill_between(s_.year, s_.eol_kt_low_2_5, s_.eol_kt_high_97_5, color=col, alpha=.15, lw=0)
for j, tag in enumerate(("cec59", "gov40", "inst")):
    a.text(2030.3, 124 - 7.5 * j, LAB[tag][1], color=LAB[tag][0], fontsize=7, va="center")
a.text(2030.3, 124 - 7.5 * 3, "shaded band: 95% range, 40 GWh case", color=GY, fontsize=7, va="center")
a.text(2030.3, 124 - 7.5 * 4, f"dotted line: {CSIRO_NOW / 1000:.1f} kt, all lithium-ion waste in a year (2016)", color=GY, fontsize=7, va="center")
a.axhline(CSIRO_NOW / 1000, color=GY, lw=0.8, ls=":")
a.set_xlim(2030, 2055); a.set_ylim(0, 130)
a.set_xlabel("Year"); a.set_ylabel("End-of-life batteries (kt a year)")
a.set_title("When the program's batteries retire"); panel_letter(a, "a", dx=-0.22)
a.set_xticks([2030, 2035, 2040, 2045, 2050, 2055])
a = ax[1]
cc = np.linspace(0, 16, 81)
for r_, ls in ((0.0, "-"), (0.03, "--")):
    f = DISC[r_]
    med = np.array([np.median(c * KGK * f) for c in cc]); lo = np.array([np.percentile(c * KGK * f, 2.5) for c in cc]); hi = np.array([np.percentile(c * KGK * f, 97.5) for c in cc])
    a.plot(cc, med, color=B, lw=1.4, ls=ls)
    if r_ == 0.0:
        a.fill_between(cc, lo, hi, color=B, alpha=.15, lw=0)
a.axhline(SUP_NOW, color=O, lw=1.0)
a.text(0.2, SUP_NOW + 7, "support per kWh, first tier, factor 6.8", color=O, fontsize=7)
a.axhline(SUP_APR27, color=O, lw=1.0, ls="--")
a.text(0.2, SUP_APR27 + 7, "factor 5.0 (from April 2027)", color=O, fontsize=7)
WB = dict(fc="white", ec="none", alpha=.85, pad=0.8)
LP = {"low": (4.2, 72, "right"), "mid": (8.2, 126, "right"), "high": (14.7, 219, "right")}
for tag, lab, c in CASES:
    y_ = float(np.median(c * KGK))
    a.plot([c], [y_], "o", color=B, ms=4, zorder=3)
    x_, yy_, ha_ = LP[tag]
    a.text(x_, yy_, {"low": "B-Cycle rates", "mid": "pilot, lower", "high": "pilot, upper"}[tag], fontsize=6.5, color=GY, ha=ha_, va="center", bbox=WB)
a.text(5.0, 162, "paid at retirement", color=B, fontsize=7, bbox=WB)
a.text(9.0, 42, "prepaid at installation,\n3% a year real", color=B, fontsize=7, bbox=WB)
a.text(5.2, 10, "band: battery mass 10.9 to 13.9 kg per kWh", fontsize=6.5, color=GY)
a.set_xlim(0, 16); a.set_ylim(0, 300)
a.set_xlabel("Collection and recycling cost (A$ per kg)"); a.set_ylabel("Levy per kWh installed (A$)")
a.set_title("What a levy would have to be"); panel_letter(a, "b", dx=-0.2)
fig.savefig(FIGURES / "fig_eol_roadmap.png"); plt.close(fig)
print("figure saved")
