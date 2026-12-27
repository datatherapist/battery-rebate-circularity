"""Step 12. Environmental outcome: net greenhouse-gas result and carbon payback of the program, and of the extra capacity.
  Input : results/australia_home_batteries_monthly.csv (step 1), data/raw/grid_emission_factors_nga.csv,
          results/paper_monte_carlo_results.csv (to check consistency with Table 1)
  Output: results/net_carbon_headline.csv, net_carbon_by_state.csv, net_carbon_by_size.csv,
          net_carbon_breakeven_cycles.csv, net_carbon_sensitivity.csv, net_carbon_system_footprint.csv, numbers_12.json

Question: does the capacity the rebate bought repay its manufacturing carbon, and does the EXTRA capacity
bought under the old tiers (the paper's 2.4 GWh) repay it?

Embodied side: the same cell-level footprint as Table 1 (lognormal, median 62 kg CO2e per kWh), nothing added.
Operational side (every item below is an ASSUMPTION unless marked; step 12 tests each one):
  c    full-equivalent cycles per day for capacity a household can actually use   U(0.4, 0.8)
       (centre 0.6 is consistent with the Victorian smart-meter study of 4,400 homes, C4NET, in which
       self-consumption rose from about 29% to about 57% with a battery: roughly 6 kWh a day for a typical
       10 kWh battery if a home generates about 8,000 kWh a year, an illustrative figure we did not source.
       The AEMC models 1.0 per day, shown as a sensitivity. No measured throughput by size was found.)
  S*   size above which extra capacity stops being cycled fully                   U(8, 16) kWh
       (a home can only shift so much; replace with smart-meter data by size)
  phi  share of normal cycling that capacity above S* still gets                  U(0, 0.3)
  eta  round-trip efficiency of the whole system                                  U(0.88, 0.95)
  r    midday/evening grid-intensity ratio (system view only)                     U(0.3, 1.0)
  d    yearly fall of the grid factor                                              U(2%, 8%)
       (observed national fall in NGA Factors 2025 to 2026: 0.62 to 0.59, about 5%)
  L    mean life, years                                                            U(10, 15)  (as step 4)
Two ways to count the operational benefit:
  household view: each kWh the battery discharges avoids a kWh imported at the state's Scope 2 factor
                  (how an inventory counts it; ignores that the stored solar would have been exported)
  system view   : as above, minus the grid emissions the exported solar would have displaced, charged at
                  r times the factor and divided by efficiency. Net per kWh = factor x (1 - r/eta).
The grid factors are annual-average, location-based, not marginal. That is a limit of using official data.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from common import FIGURES, M_DRAWS, N_DRAWS, RAW, RESULTS, SEED, load_monthly, prof, s3, save_numbers
from style import apply_style, panel_letter

d = load_monthly()
STATES = ["NSW", "ACT", "VIC", "QLD", "SA", "WA", "TAS", "NT"]
ef = pd.read_csv(RAW / "grid_emission_factors_nga.csv").set_index("state")
EF26 = ef.loc[STATES, "scope2_2026_kgCO2e_per_kWh"].values
EF25 = ef.loc[STATES, "scope2_2025_kgCO2e_per_kWh"].values
EF_NAT = float(ef.loc["National", "scope2_2026_kgCO2e_per_kWh"])

MWh_s = d[[f"MWh_{s}" for s in STATES]].values                 # 15 x 8 monthly capacity by state
w_sm = MWh_s / MWh_s.sum(1, keepdims=True)                     # share of each month's capacity by state
n_m = d.n.values                                               # implied installations per month
avg = d.avg_size_kWh.values
shares = d[["pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh"]].values / 100
shares = shares / shares.sum(1, keepdims=True)
REP = np.array([9.0, 21.0, 38.0, 62.0])                        # representative size of each band, rescaled monthly
size_b = REP[None, :] * (avg / (shares * REP).sum(1))[:, None]  # 15 x 4, so the month's mean size equals avg_size
pre_idx = np.arange(5, 10)                                     # Dec 2025 to Apr 2026 (same window as step 4)
tot = d.MWh_national.sum() / 1000                              # fleet, GWh

N = N_DRAWS


def draws(rng):
    # first draws replicate step 4 exactly (benchmark, carbon, weight, life) so extra capacity matches Table 1
    bm_lo, bm_hi = d.avg_size_kWh.loc["2026-05":"2026-09"].agg(["min", "max"])
    P = {}
    P["bm"] = rng.uniform(bm_lo, bm_hi, N)
    P["cf"] = np.exp(rng.normal(np.log(62), np.log(69 / 54) / (2 * 1.645), N))
    rng.uniform(10.9, 13.9, N)                                 # weight draw, unused here but keeps the stream aligned
    P["L"] = rng.uniform(10, 15, N)
    P["k"] = rng.uniform(3, 6, N)                                # Weibull shape, as step 4
    rng2 = np.random.default_rng(SEED + 12)
    P["c"] = rng2.uniform(0.4, 0.8, N)
    P["S"] = rng2.uniform(8, 16, N)
    P["phi"] = rng2.uniform(0.0, 0.3, N)
    P["eta"] = rng2.uniform(0.88, 0.95, N)
    P["r"] = rng2.uniform(0.3, 1.0, N)
    P["dec"] = rng2.uniform(0.02, 0.08, N)
    P["uplift"] = np.ones(N)
    return P


def discharge(P, scale=None):
    # Discharged energy per year (GWh) of each monthly cohort, N x 15. scale: N x 15 factor on every size.
    sz = size_b[None, :, :] * (1 if scale is None else scale[:, :, None])          # N x 15 x 4
    S, phi = P["S"][:, None, None], P["phi"][:, None, None]
    g = np.minimum(sz, S) + phi * np.clip(sz - S, 0, None)                           # usable kWh actually cycled
    q = (shares[None] * g).sum(2) * 365 * P["c"][:, None]                            # kWh per install per year
    return n_m[None] * q / 1e6


def mean_factor(EF0, dec, L):
    # average over the life of EF0 x (1-dec)^t
    k = -np.log(1 - dec)
    return EF0[None, :] * ((1 - np.exp(-k * L)) / (k * L))[:, None]


def run(P, EF=EF26, decline=True):
    Dm = discharge(P)                                                                # N x 15
    scale = np.ones((N, 15)); scale[:, pre_idx] = (P["bm"][:, None] / avg[None, pre_idx])
    Dx = Dm - discharge(P, scale)                                                    # discharge owed to the extra capacity
    dec = P["dec"] if decline else np.full(N, 1e-9)
    Fs = mean_factor(EF, dec, P["L"])                                                # N x 8 mean grid factor over life
    sysnet = (1 - P["r"] / P["eta"])[:, None]
    out = {}
    for tag, D in (("fleet", Dm), ("extra", Dx)):
        Ds = np.einsum("nm,ms->ns", D, w_sm)                                         # GWh/yr by state
        hh = Ds * Fs * P["L"][:, None]                                               # kt over life, household view
        out[f"{tag}_hh_state"], out[f"{tag}_sys_state"] = hh, hh * sysnet
    ex = ((avg[None, pre_idx] - P["bm"][:, None]) * n_m[None, pre_idx]).sum(1) / 1e6   # extra GWh (Table 1)
    out["extra_gwh"] = ex
    out["emb_fleet"] = tot * P["cf"] * P["uplift"] / 1e3                              # MtCO2e
    out["emb_extra"] = ex * P["cf"] * P["uplift"] / 1e3
    for tag in ("fleet", "extra"):
        for v in ("hh", "sys"):
            out[f"{tag}_{v}"] = out[f"{tag}_{v}_state"].sum(1) / 1e3                 # MtCO2e
    return out


rng = np.random.default_rng(SEED)
P = draws(rng)
R = run(P)

# consistency with Table 1 (same seed and draw order)
t1 = pd.read_csv(RESULTS / "paper_monte_carlo_results.csv").set_index("quantity")["median"]
assert abs(np.median(R["extra_gwh"]) - t1["Extra capacity GWh"]) < 1e-3, "extra capacity no longer matches Table 1"
assert abs(np.median(R["emb_extra"]) - t1["Extra MtCO2e"]) < 1e-3, "extra carbon no longer matches Table 1"
assert abs(np.median(R["emb_fleet"]) - t1["Fleet MtCO2e"]) < 1e-3, "fleet carbon no longer matches Table 1"

rows = []
def add(name, x, unit="Mt CO2e"):
    rows.append((name, unit, *s3(x)))

for tag, lab in (("fleet", "Fleet (all batteries installed July 2025 to September 2026)"), ("extra", "Extra capacity (bought above the new benchmark size)")):
    emb = R[f"emb_{tag}"]
    add(f"{lab}: manufacturing carbon (cells)", emb)
    add(f"{lab}: avoided, household view", R[f"{tag}_hh"])
    add(f"{lab}: avoided, system view", R[f"{tag}_sys"])
    add(f"{lab}: NET, household view", R[f"{tag}_hh"] - emb)
    add(f"{lab}: NET, system view", R[f"{tag}_sys"] - emb)
    add(f"{lab}: carbon return, household view", R[f"{tag}_hh"] / emb, "ratio (avoided / manufacturing)")
    add(f"{lab}: carbon return, system view", R[f"{tag}_sys"] / emb, "ratio (avoided / manufacturing)")
    add(f"{lab}: payback time, household view", P["L"] * emb / np.maximum(R[f"{tag}_hh"], 1e-9), "years")
    sy = np.where(R[f"{tag}_sys"] > 1e-9, P["L"] * emb / np.maximum(R[f"{tag}_sys"], 1e-9), np.nan)
    rows.append((f"{lab}: payback time, system view", "years (never repaid in " + f"{np.isnan(sy).mean() * 100:.0f}% of draws)",
                 *[round(float(v), 3) for v in np.nanpercentile(sy, [50, 2.5, 97.5])]))
    add(f"{lab}: share of draws with net benefit, household view", np.full(3, (R[f"{tag}_hh"] > emb).mean() * 100), "% of draws")
    add(f"{lab}: share of draws with net benefit, system view", np.full(3, (R[f"{tag}_sys"] > emb).mean() * 100), "% of draws")
head = pd.DataFrame(rows, columns=["quantity", "unit", "median", "low_2.5", "high_97.5"])
head.to_csv(RESULTS / "net_carbon_headline.csv", index=False)
print(head.to_string(index=False))

# ---- by state: median over draws -------------------------------------------------
st = []
emb_state = np.array([(MWh_s[:, i].sum() / 1e3) for i in range(len(STATES))])          # GWh by state
for i, s in enumerate(STATES):
    emb = emb_state[i] * P["cf"] / 1e3
    hh, sy = R["fleet_hh_state"][:, i] / 1e3, R["fleet_sys_state"][:, i] / 1e3
    st.append(dict(state=s, capacity_GWh=emb_state[i], grid_factor_2026=EF26[i], manufacturing_MtCO2e=np.median(emb),
                   avoided_household_MtCO2e=np.median(hh), avoided_system_MtCO2e=np.median(sy),
                   return_household=np.median(hh / emb), return_system=np.median(sy / emb),
                   payback_years_household=np.median(P["L"] * emb / np.maximum(hh, 1e-9))))
S_ = pd.DataFrame(st).round(4)
S_.to_csv(RESULTS / "net_carbon_by_state.csv", index=False)
print(S_.to_string(index=False))

# ---- carbon return by battery size (national average factor) ----------------------
sizes = np.arange(5, 51, 1.0)
rngz = np.random.default_rng(SEED + 120)
c, S, phi = P["c"], P["S"], P["phi"]
Fn = EF_NAT * ((1 - np.exp(-(-np.log(1 - P["dec"])) * P["L"])) / ((-np.log(1 - P["dec"])) * P["L"]))
sz_rows = []
for b in sizes:
    g = np.minimum(b, S) + phi * np.clip(b - S, 0, None)
    hh = g * 365 * c * P["L"] * Fn                                                   # kg over life, per battery
    emb = b * P["cf"] * P["uplift"]
    sy = hh * (1 - P["r"] / P["eta"])
    sz_rows.append(dict(size_kWh=b, return_household_median=np.median(hh / emb), return_household_lo=np.percentile(hh / emb, 2.5),
                        return_household_hi=np.percentile(hh / emb, 97.5), return_system_median=np.median(sy / emb),
                        return_system_lo=np.percentile(sy / emb, 2.5), return_system_hi=np.percentile(sy / emb, 97.5)))
SZ = pd.DataFrame(sz_rows).round(4)
SZ.to_csv(RESULTS / "net_carbon_by_size.csv", index=False)

# ---- break-even cycles per year (no random draws: transparent grid) ----------------
be = []
for cf0, lab in ((62, "cells only (62)"), (62 * 1.3, "with 30% added for pack and enclosure (assumed)")):
    for L0 in (10, 12.5, 15):
        for dec0 in (0.0, 0.05):
            for i, s in enumerate(STATES):
                k = max(-np.log(1 - dec0), 1e-9)
                A = EF26[i] * (1 - np.exp(-k * L0)) / (k * L0)                          # mean factor over life
                for view, net in (("household", 1.0), ("system, r=0.6, eta=0.92", 1 - 0.6 / 0.92)):
                    be.append(dict(state=s, embodied_kg_per_kWh=lab, life_years=L0, grid_fall_per_year=dec0, view=view,
                                   cycles_per_year_needed=cf0 / (A * net * L0), cycles_per_day_needed=cf0 / (A * net * L0) / 365))
BE = pd.DataFrame(be).round(2)
BE.to_csv(RESULTS / "net_carbon_breakeven_cycles.csv", index=False)

# ---- one-at-a-time sensitivity ----------------------------------------------------
def variant(**kw):
    Q = {k: v.copy() for k, v in P.items()}
    ef_, decl = EF26, True
    for k, v in kw.items():
        if k == "EF": ef_ = v
        elif k == "decline": decl = v
        else: Q[k] = np.full(N, v) if np.isscalar(v) else v
    o = run(Q, ef_, decl)
    return dict(fleet_return_household=np.median(o["fleet_hh"] / o["emb_fleet"]), fleet_return_system=np.median(o["fleet_sys"] / o["emb_fleet"]),
                extra_return_household=np.median(o["extra_hh"] / o["emb_extra"]), extra_return_system=np.median(o["extra_sys"] / o["emb_extra"]),
                fleet_net_household_Mt=np.median(o["fleet_hh"] - o["emb_fleet"]), extra_net_household_Mt=np.median(o["extra_hh"] - o["emb_extra"]),
                extra_net_system_Mt=np.median(o["extra_sys"] - o["emb_extra"]))
sens = {"base case": variant(),
        "no saturation: all capacity cycled fully (S* = 1000 kWh)": variant(S=1000.0),
        "strong saturation: S* = 8 kWh, phi = 0": variant(S=8.0, phi=0.0),
        "cycling 1.0 per day (AEMC modelling value)": variant(c=1.0),
        "cycling 0.4 per day": variant(c=0.4),
        "grid factor does not fall": variant(decline=False),
        "grid factor falls 8% per year": variant(dec=0.08),
        "2025 edition grid factors": variant(EF=EF25),
        "pack and enclosure add 30% to manufacturing carbon": variant(uplift=1.3),
        "pack and enclosure add 60% to manufacturing carbon": variant(uplift=1.6),
        "mean life 10 years": variant(L=10.0),
        "mean life 15 years": variant(L=15.0)}
SE = pd.DataFrame(sens).T.round(3)
SE.index.name = "scenario"
SE.to_csv(RESULTS / "net_carbon_sensitivity.csv")
print(SE.to_string())

# ---- full-system footprint -------------------------------------------------------------------------
# Fett et al. (2023) give 210 +- 31 kg CO2e per kWh at system level for lithium iron phosphate batteries, with cells about
# half of that. The main analysis uses the cell footprint of Peiseler et al. (2024), median 62. Each row multiplies the
# same cell-footprint draws by footprint / 62, so the draws, the cycling and the grid factors stay as in the main analysis.
FOOT = [("cells only, main analysis (62 kg per kWh)", 62.0),
        ("cells at half of Fett's system figure (105 kg per kWh)", 105.0),
        ("system level, low end of Fett's range (179 kg per kWh)", 179.0),
        ("system level (210 kg per kWh)", 210.0),
        ("system level, high end of Fett's range (241 kg per kWh)", 241.0)]
fr = []
for lab, kgk in FOOT:
    Q = {k: v.copy() for k, v in P.items()}
    Q["uplift"] = np.full(N, kgk / 62.0)
    o = run(Q)
    for tag, glab in (("fleet", "all batteries"), ("extra", "extra capacity")):
        emb = o[f"emb_{tag}"]
        for v, vlab in (("hh", "household view"), ("sys", "system view")):
            ratio = o[f"{tag}_{v}"] / emb
            fr.append(dict(footprint=lab, kg_per_kWh=kgk, group=glab, view=vlab,
                           manufacturing_Mt_median=np.median(emb), avoided_Mt_median=np.median(o[f"{tag}_{v}"]),
                           return_median=np.median(ratio), return_lo_2_5=np.percentile(ratio, 2.5),
                           return_hi_97_5=np.percentile(ratio, 97.5), share_of_draws_net_benefit_pct=(ratio > 1).mean() * 100))
FR = pd.DataFrame(fr).round(3)
FR.to_csv(RESULTS / "net_carbon_system_footprint.csv", index=False)
print(FR.to_string(index=False))

# ---- carbon locked in the batteries that retire at the peak (circularity link) -----
M = M_DRAWS
t0 = 2025.5 + np.arange(15) / 12 + 1 / 24
wg = d.MWh_national.values / 1000
pk = np.array([prof(t0, wg, P["L"][i], P["k"][i])[1].max() for i in range(M)])
locked = pk * P["cf"][:M] / 1e3                                                      # MtCO2e of manufacturing carbon retiring in the peak year
add("Manufacturing carbon retiring in the peak year (circularity link)", locked)
head = pd.DataFrame(rows, columns=["quantity", "unit", "median", "low_2.5", "high_97.5"])
head.to_csv(RESULTS / "net_carbon_headline.csv", index=False)

# ---- Figure 3 ---------------------------------------------------------------------
apply_style()
O, B, GY = "#B5470B", "#12436D", "#6B6B6B"
fig, ax = plt.subplots(1, 3, figsize=(7.6, 3.1), gridspec_kw=dict(wspace=.5, width_ratios=[1, 1, .9]))
a = ax[0]
a.axhline(1, color=GY, lw=.8, ls=":")
a.fill_between(SZ.size_kWh, SZ.return_household_lo, SZ.return_household_hi, color=O, alpha=.18, lw=0)
a.plot(SZ.size_kWh, SZ.return_household_median, color=O, lw=1.6, label="Household view")
a.fill_between(SZ.size_kWh, SZ.return_system_lo, SZ.return_system_hi, color=B, alpha=.15, lw=0)
a.plot(SZ.size_kWh, SZ.return_system_median, color=B, lw=1.6, label="System view")
a.axvline(14, color=GY, lw=.6, ls="--"); a.axvline(28, color=GY, lw=.6, ls="--")
a.set_ylim(-2, 30); a.set_xlim(5, 50)
a.set_xlabel("Battery size (usable kWh)"); a.set_ylabel("Avoided / manufacturing carbon"); a.set_title("Return by size")
a.legend(loc="upper right", fontsize=7); a.text(14.5, -1.6, "14", fontsize=6, color=GY); a.text(28.5, -1.6, "28", fontsize=6, color=GY)
panel_letter(a, "a")
a = ax[1]
x = np.arange(len(S_)); a.bar(x - .2, S_.return_household, .38, color=O, label="Household"); a.bar(x + .2, S_.return_system, .38, color=B, label="System")
a.axhline(1, color=GY, lw=.8, ls=":"); a.set_xticks(x); a.set_xticklabels(S_.state, fontsize=6.5, rotation=60, ha="right")
a.set_ylim(0, 15); a.set_ylabel("Avoided / manufacturing carbon"); a.set_title("Fleet return by state"); a.legend(loc="upper right", fontsize=7)
panel_letter(a, "b")
a = ax[2]
vals = [np.median(R["emb_fleet"]), np.median(R["fleet_hh"]), np.median(R["fleet_sys"]),
        np.median(R["emb_extra"]), np.median(R["extra_hh"]), np.median(R["extra_sys"])]
xx = [0, 1, 2, 3.8, 4.8, 5.8]
for xi, v, col in zip(xx, vals, [GY, O, B] * 2):
    a.bar(xi, v, color=col, width=.8)
    a.text(xi, v + .12, f"{v:.2f}" if v < 1 else f"{v:.1f}", ha="center", fontsize=6.5)
from matplotlib.patches import Patch
a.legend(handles=[Patch(color=GY, label="Manufacturing"), Patch(color=O, label="Avoided, household"), Patch(color=B, label="Avoided, system")],
         loc="upper right", fontsize=6.5)
a.set_xticks([1, 4.8]); a.set_xticklabels(["Fleet", "Extra\ncapacity"]); a.set_ylabel("Mt CO2e over life"); a.set_ylim(0, 13)
a.set_title("Manufacturing vs avoided")
panel_letter(a, "c")
fig.savefig(FIGURES / "paper_fig3_net_carbon.png"); plt.close(fig)

# ---- numbers for the check and the docs -----------------------------------------
num = {}
for _, r_ in head.iterrows():
    key = "".join(ch if ch.isalnum() else "_" for ch in r_.quantity.lower())[:90]
    num[key + "_med"], num[key + "_lo"], num[key + "_hi"] = r_["median"], r_["low_2.5"], r_["high_97.5"]
for _, r_ in FR.iterrows():
    if r_.kg_per_kWh in (105.0, 210.0, 179.0, 241.0):
        k_ = f"fp{int(r_.kg_per_kWh)}_{'fleet' if r_.group == 'all batteries' else 'extra'}_{'hh' if r_.view == 'household view' else 'sys'}"
        num[k_ + "_med"], num[k_ + "_lo"], num[k_ + "_hi"], num[k_ + "_share"] = r_.return_median, r_.return_lo_2_5, r_.return_hi_97_5, r_.share_of_draws_net_benefit_pct
save_numbers("12", num)
