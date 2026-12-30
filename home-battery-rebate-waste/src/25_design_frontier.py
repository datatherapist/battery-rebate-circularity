"""Step 25. What should the rebate have looked like? Alternative rebate shapes, costed against the response seen in May 2026.
  Input : the model of step 12 (same draws, same seed, loaded from that script's own code), results/size_band_support_vs_installs.csv and
          results/size_band_response_baselines.csv (step 13), results/predictions_2027_scenarios.csv (step 22), data/raw/carbon_price_reference.csv
  Output: results/design_response_function.csv, design_downsizing_bounds.csv, design_response_fit.csv, design_frontier.csv, design_frontier_sensitivity.csv,
          design_vs_step22.csv, figures/fig_design_frontier.png, numbers_25.json

Question: the rebate paid for capacity above the size a household can cycle (step 24). Which shape of rebate would have bought more
net carbon, and more evening storage, per public dollar, and what would it have cost in lost participation?

Design of the comparison (a scenario analysis, not a forecast).
  Reference demand. 100,000 installations with the size mix of February and March 2026, the last full months under the old rule (all of the first
    50 kWh at 100%). Sizes inside a band are spread evenly (5 to 14, 14 to 28, 28 to 50, 50 to 74 kWh, so the band means are 9.5, 21, 39 and 62).
  Schedules. Eight shapes, all at the certificate factor of May to December 2026 (6.8) so that only the shape differs, and the two announced
    2027 shapes again at their own factors (5.7 and 5.0) to cost them ahead of time. Support = certificates x A$40.
  Response. How many households of each size still buy depends on how much the SHAPE cuts their support, measured against the old rule at
    the same factor. The curve is fitted to the four bands of May 2026 (the only change we have seen), under two readings that the data
    cannot yet tell apart (step 22, Spearman 0.8 against -0.4, p 0.17 and 0.79):
       T  total support: the fall in the support a household of that size gets in all
       M  marginal rate: the fall in the support for its LAST kWh (above the old 50 kWh limit the marginal rate was zero both times, so T is used there)
    Between anchors the curve is linear; beyond the last anchor it is flat at the largest fall seen (90.4%). Households of 0 to 14 kWh saw no change of
    shape and did not respond (-2.7%), so a lower factor alone does not move the mix (as in step 22).
    Four baselines for the anchors (Feb, Feb-Mar, Jan-Mar, Dec-Apr; step 13) are drawn at random.
  Downsizing. Households that stop buying a large battery may buy a smaller one instead. The 14-28 kWh band gained installations, so at least
    gain / (loss in the bands above) of the lost buyers must have downsized (6.5% for Feb-Mar). The main run uses this minimum (own-band loss
    zero in the 14-28 band); the sensitivity table runs 25% and 50% with the 14-28 band's own loss raised to stay consistent with its net gain.
    A downsizer buys the largest size whose marginal rate is at least half the schedule's top rate.
  Outcomes (same draws as steps 12 and 24; household and system views of avoided carbon, manufacturing carbon at the cell footprint):
    public cost, retained installations, capacity, energy cycled per year, capacity above the cycling limit S*, avoided and net CO2e,
    battery mass, and public cost per net tonne (median among draws with a positive net, as in step 24, with the share positive).
What this cannot say: the response is observational (all states changed on one day), the two readings differ for the shapes that remove the
marginal rate altogether, and S*, phi and c are assumed (step 12). The 2027 changes test the readings (step 22); the ranking of shapes is the
result to look at, not any single number.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from common import FIGURES, RESULTS, SEED, save_numbers
from style import apply_style, panel_letter

SRC = (Path(__file__).resolve().parent / "12_net_carbon_outcome.py").read_text()
MARK = "rng = np.random.default_rng(SEED)\nP = draws(rng)"
assert MARK in SRC, "step 12 changed: update the marker in step 25"
ns = {"__file__": str(Path(__file__).resolve().parent / "12_net_carbon_outcome.py"), "__name__": "step12_model"}
exec(compile(SRC.split(MARK)[0], "12_net_carbon_outcome.py (model part)", "exec"), ns)
draws, N, mean_factor = ns["draws"], ns["N"], ns["mean_factor"]
d, n_m, avg, pre_idx, EF26, MWh_s = ns["d"], ns["n_m"], ns["avg"], ns["pre_idx"], ns["EF26"], ns["MWh_s"]
P = draws(np.random.default_rng(SEED))
extra = ((avg[None, pre_idx] - P["bm"][:, None]) * n_m[None, pre_idx]).sum(1) / 1e6
assert abs(np.median(extra) - 2.382) < 5e-3, "extra capacity no longer matches Table 1"

PRICE = 40.0                                                # A$ per certificate, excluding GST
F_NOW = 6.8                                                 # certificate factor May to December 2026
rng = np.random.default_rng(SEED + 25)
KGK = rng.uniform(10.9, 13.9, N)                            # battery mass, kg per kWh (as step 4)
BASE_I = rng.integers(0, 4, N)                              # which baseline anchors the response (Feb, Feb-Mar, Jan-Mar, Dec-Apr)

w_pre = MWh_s[pre_idx].sum(0) / MWh_s[pre_idx].sum()
FBAR = mean_factor(EF26, P["dec"], P["L"]) @ w_pre          # kg per kWh, mean grid factor over life, state-weighted (as step 24)
SYS = 1 - P["r"] / P["eta"]

# ---- reference demand and the observed response ------------------------------------------------------------------------
SUP = pd.read_csv(RESULTS / "size_band_support_vs_installs.csv").set_index("band")
BL = pd.read_csv(RESULTS / "size_band_response_baselines.csv").set_index("baseline")
BANDS = [("0-14", 5, 14), ("14-28", 14, 28), ("28-50", 28, 50), ("50+", 50, 74)]
n_band = SUP["installs_per_month_Feb_Mar"].reindex([b[0] for b in BANDS]).values
p_band = n_band / n_band.sum()
GRID = np.arange(5.5, 74.0, 1.0)                            # 1 kWh size bins, centres
G = len(GRID)
NREF = np.zeros(G)                                          # installations per 100,000 in each bin
for (name, lo, hi), p in zip(BANDS, p_band):
    m = (GRID > lo) & (GRID < hi)
    NREF[m] = 1e5 * p / m.sum()
assert abs(NREF.sum() - 1e5) < 1e-6
ref_avg = float((NREF * GRID).sum() / NREF.sum())
obs_avg = float(d.avg_size_kWh.loc["2026-02":"2026-03"].mean())
print(f"reference mix: average size {ref_avg:.1f} kWh against {obs_avg:.1f} observed in Feb-Mar 2026")
assert abs(ref_avg - obs_avg) < 3.0, "the within-band spread no longer matches the observed average size"

gain14 = float(SUP.loc["14-28", "change_installs_abs"])     # net gain of the 14-28 band, installs per month (Feb-Mar baseline)
lost_hi = -float(SUP.loc["28-50", "change_installs_abs"] + SUP.loc["50+", "change_installs_abs"])
K14 = lost_hi / float(SUP.loc["14-28", "installs_per_month_Feb_Mar"])   # lost buyers above 28 kWh per install in the 14-28 band
SIGMA_MIN = gain14 / lost_hi
print(f"minimum downsizing share consistent with the 14-28 band's gain: {SIGMA_MIN:.3f}")


def certs_t(size, tiers, F, S):
    # certificates for a battery of `size` kWh; tiers = [(upper limit kWh or "S", rate), ...]; "S" is the cycling limit of each draw
    tot, lo = 0.0, 0.0
    for hi, rate in tiers:
        h = S[:, None] if hi == "S" else hi
        tot = tot + np.clip(np.minimum(size, h) - lo, 0, None) * F * rate
        lo = h
    return tot


def deltas(tiers, F, S):
    # certificates, marginal certificates and the two falls in support relative to the old rule (100% to 50 kWh) at the same factor
    c = certs_t(GRID, tiers, F, S)
    ref = F * np.minimum(GRID, 50.0)
    dT = np.clip(1 - c / ref, 0, 1)
    m = certs_t(GRID + 0.5, tiers, F, S) - certs_t(GRID - 0.5, tiers, F, S)
    dM = np.where(GRID < 50, np.clip(1 - m / F, 0, 1), dT)
    return c, m, dT, dM


MAY_TIERS = [(14, 1.0), (28, 0.6), (50, 0.15)]
DT_MAY = deltas(MAY_TIERS, 1.0, None)[2]                    # fall in total support of each size bin under the May 2026 shape (tiers only)
MASKS = {nm: (GRID > lo) & (GRID < hi) for nm, lo, hi in BANDS}
X14 = float(DT_MAY[MASKS["14-28"]].max())                   # largest fall that the 14-28 band saw (its gross loss was nil)
X28 = float((NREF[MASKS["28-50"]] * DT_MAY[MASKS["28-50"]]).sum() / NREF[MASKS["28-50"]].sum())
X50 = float(DT_MAY[MASKS["50+"]].mean())
A_M = [1 - float(certs_t(s, MAY_TIERS, 1.0, None) - certs_t(s - 1.0, MAY_TIERS, 1.0, None)) for s in (21.5, 39.5)]   # fall in the marginal rate at 21 and 39 kWh
print(f"fall in total support (tiers only): 14-28 band up to {X14:.3f}, 28-50 band mean {X28:.3f}, 50+ band {X50:.3f}; "
      f"fall in the marginal rate: {A_M[0]:.3f} (14-28), {A_M[1]:.3f} (28-50)")
CAL = {}


def calibrated_T(l14, l28, l50):
    # Loss curve of total support: zero up to t0, then linear up to t1, flat at the 50+ band's loss (the largest seen) beyond it.
    # t0 and t1 are set so that the band means over the size bins reproduce the observed losses of the 14-28 and 28-50 bands (the 50+ band
    # sits at one fall in support, X50, at or beyond t1). Returns None where no monotone curve of this form can do it.
    m14, m28 = MASKS["14-28"], MASKS["28-50"]
    w14, w28, d14, d28 = NREF[m14], NREF[m28], DT_MAY[m14], DT_MAY[m28]

    def mean(dd, w, t0, t1):
        return float((w * l50 * np.clip((dd - t0) / (t1 - t0), 0, 1)).sum() / w.sum())

    def solve(f, lo, hi):                                     # root of a decreasing f on [lo, hi], or None
        if f(lo) < 0 or f(hi) > 0:
            return None
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
        return 0.5 * (lo + hi)

    if l14 <= 1e-12:
        t0 = X14
        t1 = solve(lambda t: mean(d28, w28, t0, t) - l28, t0 + 1e-6, X50)
        return None if t1 is None else (t0, t1, l50)
    best = None
    for t1 in np.linspace(0.02, X50, 400):
        t0 = solve(lambda t: mean(d14, w14, t, t1) - l14, 0.0, min(X14, t1 - 1e-6))
        if t0 is None:
            continue
        g = mean(d28, w28, t0, t1) - l28
        if best is not None and best[1] * g < 0:
            return (t0, t1, l50)
        best = (t1, g)
    return None


def _bounds(b):
    # per-baseline downsizing share: the minimum that the 14-28 band's gain requires, and the largest at which a response that rises
    # with the fall in support can still reproduce the three upper bands
    row = BL.loc[BL.index[b]]
    l28, l50, gain_b = max(0.0, -row["28-50"] / 100), max(0.0, -row["50+"] / 100), max(0.0, row["14-28"] / 100)
    lo = gain_b / K14
    if ("max", b) not in CAL:
        hi = 0.99
        ok = lambda sg: sg * K14 - gain_b <= l28 and calibrated_T(max(0.0, sg * K14 - gain_b), l28, l50) is not None
        if ok(hi):
            CAL[("max", b)] = hi
        else:
            a_, b_ = lo, hi
            for _ in range(40):
                m_ = 0.5 * (a_ + b_)
                a_, b_ = (m_, b_) if ok(m_) else (a_, m_)
            CAL[("max", b)] = a_
    return lo, CAL[("max", b)]


def curves(b, sigma, m_flat):
    # sigma: None (the minimum), a number, or ("frac", f) for the share f of the way from the minimum to the largest consistent one
    key = (b, sigma, m_flat)
    if key not in CAL:
        row = BL.loc[BL.index[b]]
        l28, l50 = max(0.0, -row["28-50"] / 100), max(0.0, -row["50+"] / 100)
        gain_b = max(0.0, row["14-28"] / 100)
        s_lo, s_hi = _bounds(b)
        s_b = s_lo if sigma is None else (s_lo + sigma[1] * (s_hi - s_lo) if isinstance(sigma, tuple) else sigma)
        l14 = max(0.0, s_b * K14 - gain_b)                   # the 14-28 band's own loss that goes with that share
        cal = calibrated_T(l14, l28, l50)
        xM, yM = np.array([0.0, A_M[0], A_M[1], 1.0]), np.array([0.0, l14, l28, l28 if m_flat else l50])
        if cal is None or l14 > l28:
            CAL[key] = None                                  # no monotone response reproduces the three bands at this downsizing share
        else:
            t0, t1, sat = cal
            CAL[key] = (np.array([-1e-9, t0, t1]), np.array([0.0, 0.0, sat]), xM, yM, s_b)
    return CAL[key]


def loss_curve(dT, dM, reading, sigma, strength, m_flat):
    out = np.empty((N, G))
    sg = np.empty(N)
    for b in range(4):
        idx = BASE_I == b
        cv = curves(b, sigma, m_flat)
        if cv is None:
            return None, None
        xT, yT, xM, yM, s_b = cv
        sg[idx] = s_b
        dTb = dT[idx] if dT.ndim == 2 else dT
        dMb = dM[idx] if dM.ndim == 2 else dM
        lt = np.interp(dTb, xT, yT)
        out[idx] = lt if reading == "T" else np.where(GRID[None, :] < 50, np.interp(dMb, xM, yM), lt)
    return np.clip(out * strength, 0, 0.999), sg


def evaluate(tiers, F, reading, sigma=None, strength=1.0, m_flat=False):
    S = P["S"]
    c, m, dT, dM = deltas(tiers, F, S)
    c = np.broadcast_to(c, (N, G))
    loss, sg = loss_curve(dT, dM, reading, sigma, strength, m_flat)
    if loss is None:
        return None
    keep = NREF[None, :] * (1 - loss)
    lost = (NREF[None, :] * loss).sum(1)
    down = sg * lost
    mx = m.max(axis=-1, keepdims=True)
    k = np.broadcast_to(np.max(np.where(m >= 0.5 * mx - 1e-12, GRID, -1.0), axis=-1), (N,))
    ck = certs_t(k[:, None], tiers, F, S)[:, 0]
    inst = keep.sum(1) + down
    cost = ((keep * c).sum(1) + down * ck) * PRICE / 1e6                     # A$ million
    cap = (keep * GRID[None, :]).sum(1) + down * k                            # kWh
    Sx, phi = S[:, None], P["phi"][:, None]
    use = np.minimum(GRID[None, :], Sx) + phi * np.clip(GRID[None, :] - Sx, 0, None)
    use_k = np.minimum(k, S) + P["phi"] * np.clip(k - S, 0, None)
    disch = ((keep * use).sum(1) + down * use_k) * 365 * P["c"]               # kWh a year
    above = (keep * np.clip(GRID[None, :] - Sx, 0, None)).sum(1) + down * np.clip(k - S, 0, None)
    avoided = disch * P["L"] * FBAR / 1e9                                     # Mt CO2e over life, household view
    manuf = cap * P["cf"] * P["uplift"] / 1e9
    o = dict(inst=inst, cost=cost, cap=cap / 1e6, cycled=disch / 1e6, above=above / 1e6, above_share=above / np.maximum(cap, 1) * 100,
             avoided_hh=avoided, manuf=manuf, net_hh=avoided - manuf, net_sys=avoided * SYS - manuf,
             waste_kt=cap * KGK / 1e6, avg_size=cap / inst, share28=((keep[:, GRID > 28].sum(1) + down * (k > 28)) / inst) * 100,
             cost_per_install=cost * 1e6 / inst / 1e3, kink=k, sigma=sg, lost=lost,
             band_inst=np.stack([keep[:, (GRID > lo) & (GRID < hi)].sum(1) + down * ((k > lo) & (k < hi)) for _, lo, hi in BANDS], 1))
    return o


def per_tonne(cost_m, net_mt):
    pos = net_mt > 0
    r = cost_m[pos] / net_mt[pos] if pos.any() else np.array([np.nan])           # A$ per tonne
    return (float(np.median(r)), float(np.percentile(r, 25)), float(np.percentile(r, 75)), float(pos.mean()))


def q3(x):
    return float(np.median(x)), float(np.percentile(x, 5)), float(np.percentile(x, 95))


def summarise(o, **tags):
    row = dict(tags)
    for key, nm in (("inst", "installs_retained_per_100k"), ("cost", "public_cost_A_million"), ("cost_per_install", "support_per_install_A_thousand"),
                    ("cap", "capacity_GWh"), ("avg_size", "average_size_kWh"), ("cycled", "cycled_GWh_per_year"), ("above", "capacity_above_S_GWh"),
                    ("above_share", "capacity_above_S_pct"), ("net_hh", "net_household_Mt"), ("net_sys", "net_system_Mt"),
                    ("waste_kt", "battery_mass_kt"), ("share28", "share_above_28kWh_pct")):
        m, lo, hi = q3(o[key])
        row[nm + "_median"], row[nm + "_p05"], row[nm + "_p95"] = m, lo, hi
    for tag, net in (("hh", o["net_hh"]), ("sys", o["net_sys"])):
        m, lo, hi, pos = per_tonne(o["cost"], net)
        row[f"A_per_net_t_{tag}"], row[f"A_per_net_t_{tag}_p25"], row[f"A_per_net_t_{tag}_p75"], row[f"share_positive_{tag}"] = m, lo, hi, pos
        row[f"net_t_per_A_million_{tag}"] = float(np.median(net * 1e6 / o["cost"]))
    return row


DESIGNS = [("A", "Old shape: 100% to 50 kWh", [(50, 1.0)], F_NOW),
           ("B", "Tiers May 2026 to Feb 2027", MAY_TIERS, F_NOW),
           ("C", "Announced Mar 2027 shape", [(14, 1.0), (28, 0.3), (50, 0.15)], F_NOW),
           ("D", "Announced Apr 2027 shape", [(14, 1.0), (25, 0.3)], F_NOW),
           ("E", "Hard cap at 14 kWh", [(14, 1.0)], F_NOW),
           ("F", "Hard cap at 20 kWh", [(20, 1.0)], F_NOW),
           ("G", "Hard cap at 28 kWh", [(28, 1.0)], F_NOW),
           ("H", "Cap at the cycling limit S*", [("S", 1.0)], F_NOW)]
ANNOUNCED = [("C'", "Announced Mar 2027 rule, at its factor 5.7", [(14, 1.0), (28, 0.3), (50, 0.15)], 5.7),
             ("D'", "Announced Apr 2027 rule, at its factor 5.0", [(14, 1.0), (25, 0.3)], 5.0)]
READ = {"T": "total support", "M": "marginal rate"}

BOUNDS = pd.DataFrame([dict(baseline=BL.index[b], downsizing_min=_bounds(b)[0], downsizing_max_monotone=_bounds(b)[1]) for b in range(4)])
BOUNDS.round(3).to_csv(RESULTS / "design_downsizing_bounds.csv", index=False)
print(BOUNDS.round(3).to_string(index=False))

# ---- response function table -------------------------------------------------------------------------------------------------
rf = []
for b in range(4):
    xT, yT, xM, yM, s_b = curves(b, None, False)
    for rd, xs, ys in (("T", xT, yT), ("M", xM, yM)):
        for x_, y_ in zip(xs, ys):
            rf.append(dict(baseline=BL.index[b], reading=READ[rd], fall_in_support_pct=100 * x_, share_of_buyers_lost_pct=100 * y_, downsizing_share_min=s_b))
pd.DataFrame(rf).round(3).to_csv(RESULTS / "design_response_function.csv", index=False)

# ---- in-sample fit: the May 2026 rule must reproduce the four bands --------------------------------------------------------------
fit = []
OBS_B = SUP["installs_per_month_May_Aug"].reindex([b[0] for b in BANDS]).values
for rd in ("T", "M"):
    o = evaluate(MAY_TIERS, F_NOW, rd)
    assert o is not None, "no monotone response reproduces the observed bands at the minimum downsizing share"
    scale = n_band.sum() / 1e5                                                     # reference installs per month in the data
    pred = np.median(o["band_inst"], 0) * scale
    for (nm, lo, hi), ob, pr, rf_ in zip(BANDS, OBS_B, pred, n_band):
        fit.append(dict(reading=READ[rd], band=nm, reference_per_month=rf_, observed_May_Aug=ob, model_May_rule=pr,
                        observed_change_pct=(ob / rf_ - 1) * 100, model_change_pct=(pr / rf_ - 1) * 100))
FIT = pd.DataFrame(fit)
FIT.round(2).to_csv(RESULTS / "design_response_fit.csv", index=False)
print(FIT.round(1).to_string(index=False))
for rd in ("total support", "marginal rate"):
    for b in ("28-50", "50+"):
        r_ = FIT[(FIT.reading == rd) & (FIT.band == b)].iloc[0]
        assert abs(r_.model_change_pct - r_.observed_change_pct) < 6.0, f"the {rd} curve no longer reproduces the {b} band"

# ---- the frontier --------------------------------------------------------------------------------------------------------------
rows, store = [], {}
for code, name, tiers, F in DESIGNS + ANNOUNCED:
    for rd in ("T", "M"):
        o = evaluate(tiers, F, rd)
        assert o is not None
        store[(code, rd)] = o
        rows.append(summarise(o, design=code, name=name, factor=F, reading=READ[rd]))
FR = pd.DataFrame(rows)
FR.round(3).to_csv(RESULTS / "design_frontier.csv", index=False)
show = ["design", "reading", "installs_retained_per_100k_median", "public_cost_A_million_median", "support_per_install_A_thousand_median",
        "capacity_GWh_median", "capacity_above_S_pct_median", "net_household_Mt_median", "A_per_net_t_hh", "share_positive_hh",
        "A_per_net_t_sys", "share_positive_sys", "net_t_per_A_million_hh"]
print(FR[show].round(2).to_string(index=False))

# ---- sensitivity: downsizing share, response strength, flat extension of the marginal curve ---------------------------------------
sens = []
for lab, kw in (("main (minimum downsizing)", {}), ("downsizing halfway to the largest consistent share", dict(sigma=("frac", 0.5))),
                ("downsizing at the largest consistent share", dict(sigma=("frac", 0.999))),
                ("response half as strong", dict(strength=0.5)), ("response 1.5 times as strong", dict(strength=1.5)),
                ("marginal curve flat beyond the 28-50 band", dict(m_flat=True))):
    for code, name, tiers, F in DESIGNS:
        for rd in ("T", "M"):
            if kw.get("m_flat") and rd == "T":
                continue
            o = store[(code, rd)] if not kw else evaluate(tiers, F, rd, **kw)
            if o is None:
                sens.append(dict(scenario=lab, design=code, name=name, reading=READ[rd], infeasible=True))
                continue
            sens.append(summarise(o, scenario=lab, design=code, name=name, reading=READ[rd]))
SE = pd.DataFrame(sens)
SE = SE.reindex(columns=["scenario", "design", "name", "reading", "infeasible"] + [c for c in SE.columns if c not in ("scenario", "design", "name", "reading", "infeasible")])
SE[["scenario", "design", "reading", "infeasible", "installs_retained_per_100k_median", "public_cost_A_million_median", "net_household_Mt_median",
    "net_system_Mt_median", "A_per_net_t_hh", "share_positive_hh", "A_per_net_t_sys", "share_positive_sys",
    "net_t_per_A_million_hh", "net_t_per_A_million_sys"]].round(3).to_csv(RESULTS / "design_frontier_sensitivity.csv", index=False)

# ---- compare with the pre-registered 2027 scenarios of step 22 ------------------------------------------------------------------
sc = pd.read_csv(RESULTS / "predictions_2027_scenarios.csv").set_index("scenario")
cmp = []
for rd in ("T", "M"):
    cur = store[("B", rd)]
    for code in ("B", "C'", "D'"):
        o = store[(code, rd)]
        cmp.append(dict(reading=READ[rd], rule=code, share_above_28_pct=float(np.median(o["share28"])), average_size_kWh=float(np.median(o["avg_size"])),
                        share_above_28_vs_current_rule_ratio=float(np.median(o["share28"]) / np.median(cur["share28"])),
                        average_size_vs_current_rule_kWh=float(np.median(o["avg_size"]) - np.median(cur["avg_size"]))))
CMP = pd.DataFrame(cmp)
s22_no, s22_tot, s22_mar = sc.loc["no rule effect (reference mix)"], sc.loc["total-support rule"], sc.loc["marginal-rate rule"]
CMP["step22_share_above_28_ratio_total_rule"] = s22_tot.share_above_28_pct / s22_no.share_above_28_pct
CMP["step22_share_above_28_ratio_marginal_rule"] = s22_mar.share_above_28_pct / s22_no.share_above_28_pct
CMP["step22_average_size_change_total_rule_kWh"] = s22_tot.average_size_kWh - s22_no.average_size_kWh
CMP["step22_average_size_change_marginal_rule_kWh"] = s22_mar.average_size_kWh - s22_no.average_size_kWh
CMP.round(3).to_csv(RESULTS / "design_vs_step22.csv", index=False)
print(CMP.round(3).to_string(index=False))

# ---- numbers for the check and the docs ------------------------------------------------------------------------------------------
num = {"downsizing_min_feb_mar": float(BOUNDS.downsizing_min[1]), "downsizing_max_feb_mar": float(BOUNDS.downsizing_max_monotone[1]),
       "downsizing_max_lowest": float(BOUNDS.downsizing_max_monotone.min()), "downsizing_max_highest": float(BOUNDS.downsizing_max_monotone.max()),
       "reference_avg_size": ref_avg, "observed_avg_size_feb_mar": obs_avg, "sigma_min": SIGMA_MIN, "lost_buyers_above_28_per_month": lost_hi,
       "fall_total_support_14_28_max": X14, "fall_total_support_28_50_mean": X28, "fall_total_support_50plus": X50,
       "fall_marginal_21": A_M[0], "fall_marginal_39": A_M[1]}
for _, r in FR.iterrows():
    rd = "T" if r.reading == "total support" else "M"
    k_ = f"d{r.design.replace(chr(39), 'p')}_{rd}"
    for c in ("installs_retained_per_100k_median", "public_cost_A_million_median", "support_per_install_A_thousand_median", "capacity_GWh_median",
              "capacity_above_S_pct_median", "net_household_Mt_median", "net_system_Mt_median", "A_per_net_t_hh", "A_per_net_t_sys",
              "share_positive_hh", "share_positive_sys", "battery_mass_kt_median", "cycled_GWh_per_year_median", "net_t_per_A_million_hh",
              "net_t_per_A_million_sys", "average_size_kWh_median", "share_above_28kWh_pct_median"):
        num[f"{k_}_{c}"] = float(r[c])
save_numbers("25", num)

# ---- figure ----------------------------------------------------------------------------------------------------------------------------
apply_style()
from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter
O, B, GY, GR = "#B5470B", "#12436D", "#6B6B6B", "#2E7D32"
fig, ax = plt.subplots(1, 3, figsize=(7.4, 3.5), gridspec_kw=dict(wspace=.5, width_ratios=[1.15, 1, 1]))
a = ax[0]
sz = np.arange(5, 60.5, 0.5)
Smed = float(np.median(P["S"]))
SHOW = [("A", [(50, 1.0)], GY, "-", 0.0), ("G", [(28, 1.0)], GR, "--", 0.0), ("B", MAY_TIERS, O, "-", 0.0),
        ("C", [(14, 1.0), (28, 0.3), (50, 0.15)], B, "--", 0.25), ("F", [(20, 1.0)], GR, "--", -0.25),
        ("D", [(14, 1.0), (25, 0.3)], B, "-", 0.0), ("E", [(14, 1.0)], GR, "-", 0.0), ("H", [(Smed, 1.0)], GR, ":", 0.0)]
for code, t, col, ls, dy in SHOW:
    y = certs_t(sz, t, F_NOW, np.full(1, Smed)) * PRICE / 1e3
    a.plot(sz, y, color=col, lw=1.3, ls=ls)
    a.text(60.8, float(y[-1]) + dy, code, color=col, fontsize=7, va="center")
a.set_xlabel("Battery size (usable kWh)"); a.set_ylabel("Support per battery (A$ thousand)")
a.set_title("Rebate shapes at factor 6.8"); a.set_xlim(5, 64); a.set_ylim(0, 14.5); panel_letter(a, "a", dx=-0.26)
order = [c for c, *_ in DESIGNS]
ypos = np.arange(len(order))[::-1]
handles = {}
for ax_i, key, xlabel, ttl, let in ((1, "A_per_net_t_hh", "A$ per net tonne CO2e", "Public cost per net tonne", "b"),
                                   (2, "installs", "% of reference buyers", "Buyers still buying", "c")):
    a = ax[ax_i]
    for rd, col, mk in (("T", O, "o"), ("M", B, "s")):
        xs_, lo_, hi_ = [], [], []
        for code in order:
            o = store[(code, rd)]
            if key == "installs":
                m_, lo, hi = q3(o["inst"] / 1000)
                xs_.append(m_); lo_.append(lo); hi_.append(hi)
            else:
                m_, p25, p75, _ = per_tonne(o["cost"], o["net_hh"])
                xs_.append(m_); lo_.append(p25); hi_.append(p75)
        off = .15 if rd == "T" else -.15
        a.hlines(ypos + off, lo_, hi_, color=col, lw=1.0, alpha=.6)
        handles[rd] = a.plot(xs_, ypos + off, mk, color=col, ms=4, label="Total-support reading" if rd == "T" else "Marginal-rate reading")[0]
    a.set_yticks(ypos); a.set_yticklabels(order)
    a.set_xlabel(xlabel); a.set_title(ttl)
    if key != "installs":
        a.set_xscale("log")
        a.xaxis.set_major_locator(FixedLocator([200, 300, 400, 600]))
        a.xaxis.set_major_formatter(FixedFormatter(["200", "300", "400", "600"]))
        a.xaxis.set_minor_formatter(NullFormatter())
    else:
        a.set_xlim(0, 105)
    panel_letter(a, let, dx=-0.26 if ax_i == 1 else -0.2)
fig.legend([handles["T"], handles["M"]], ["Total-support reading", "Marginal-rate reading"], loc="lower center", ncol=2, fontsize=7, frameon=False)
fig.subplots_adjust(bottom=0.27, left=0.09, right=0.98, top=0.9)
fig.savefig(FIGURES / "fig_design_frontier.png"); plt.close(fig)
print("figure saved")
