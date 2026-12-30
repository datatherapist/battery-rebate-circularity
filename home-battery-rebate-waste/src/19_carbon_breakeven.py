"""Step 19. When does the extra capacity repay its manufacturing carbon? A break-even rule instead of a flip.
  Input : the model of step 12 (same draws, same seed, loaded from that script's own code), results/net_carbon_headline.csv
  Output: results/net_carbon_breakeven_footprint.csv, net_carbon_usefulness_threshold.csv, numbers_19.json

Step 12 shows that the extra capacity repays its cell manufacturing carbon at the cell footprint (62 kg CO2e per kWh) but
not at the full-system footprint (210), in most draws. That is a statement about a number the study cannot pin down. Two
break-even questions turn it into a rule that a reader can apply to any footprint they prefer:
  (1) Footprint: at what manufacturing footprint do half of the draws repay? (household and system view, extra capacity
      and whole fleet). Each row keeps the footprint's own spread (lognormal, 12% on either side of the median), as step 12.
  (2) Use: how much of the capacity above the size that homes normally cycle (phi in step 12, drawn from 0 to 0.3) has to be
      cycled for the extra capacity to repay its carbon at 62 and at 210 kg per kWh? phi is held fixed at each value in a
      grid from 0 to 1, and every other input is drawn as in step 12.
Exploratory: added after the main results. No new data, no new assumptions: the same draws as step 12.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import RESULTS, SEED, save_numbers

# Load the model exactly as step 12 defines it (everything up to the first draw), so that this step cannot drift from it.
SRC = (Path(__file__).resolve().parent / "12_net_carbon_outcome.py").read_text()
MARK = "rng = np.random.default_rng(SEED)\nP = draws(rng)"
assert MARK in SRC, "step 12 changed: update the marker in step 19"
ns = {"__file__": str(Path(__file__).resolve().parent / "12_net_carbon_outcome.py"), "__name__": "step12_model"}
exec(compile(SRC.split(MARK)[0], "12_net_carbon_outcome.py (model part)", "exec"), ns)
draws, run, N = ns["draws"], ns["run"], ns["N"]
P = draws(np.random.default_rng(SEED))


def outcome(uplift=1.0, phi=None):
    Q = {k: v.copy() for k, v in P.items()}
    Q["uplift"] = np.full(N, uplift)
    if phi is not None:
        Q["phi"] = np.full(N, float(phi))
    return run(Q)


def summarise(o, tag, view):
    ratio = o[f"{tag}_{view}"] / o[f"emb_{tag}"]
    return float(np.median(ratio)), float((ratio > 1).mean() * 100)


# consistency with step 12 at the cell footprint
o0 = outcome(1.0)
head = pd.read_csv(RESULTS / "net_carbon_headline.csv").set_index("quantity")["median"]
r_hh = np.median(o0["extra_hh"] / o0["emb_extra"])
assert abs(r_hh - head["Extra capacity (bought above the new benchmark size): carbon return, household view"]) < 1e-3
assert abs(np.median(o0["extra_sys"] / o0["emb_extra"]) - head["Extra capacity (bought above the new benchmark size): carbon return, system view"]) < 1e-3

# ---- (1) footprint grid -------------------------------------------------------------------------------------
grid = list(range(20, 301, 10)) + [62, 105, 179, 241] + list(range(350, 751, 50))   # 62-241 are the footprints used in the paper
grid = sorted(set(grid))
rows = []
for F in grid:
    o = outcome(F / 62.0)
    for tag, glab in (("extra", "extra capacity"), ("fleet", "all batteries")):
        for view, vlab in (("hh", "household view"), ("sys", "system view")):
            med, share = summarise(o, tag, view)
            rows.append(dict(footprint_kg_per_kWh=F, group=glab, view=vlab, return_median=med, share_of_draws_repaid_pct=share))
FT = pd.DataFrame(rows)


def half_footprint(group, view):
    q = FT[(FT.group == group) & (FT.view == view)].sort_values("footprint_kg_per_kWh")
    x, y = q.footprint_kg_per_kWh.values.astype(float), q.share_of_draws_repaid_pct.values
    # share falls as the footprint rises; find where it crosses 50%
    for i in range(len(x) - 1):
        if y[i] >= 50 > y[i + 1]:
            return float(x[i] + (y[i] - 50) / (y[i] - y[i + 1]) * (x[i + 1] - x[i]))
    return float("nan") if y[0] < 50 else float(x[-1])


half = []
for group in ("extra capacity", "all batteries"):
    for view in ("household view", "system view"):
        half.append(dict(group=group, view=view, footprint_with_half_of_draws_repaid=half_footprint(group, view)))
HF = pd.DataFrame(half)
print(HF.round(1).to_string(index=False))
FT.round(3).to_csv(RESULTS / "net_carbon_breakeven_footprint.csv", index=False)
HF.round(1).to_csv(RESULTS / "net_carbon_breakeven_footprint_half.csv", index=False)

# ---- (2) how much of the large-battery capacity has to be used --------------------------------------------
rows = []
for phi in [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0]:
    for F in (62, 105, 210):
        o = outcome(F / 62.0, phi=phi)
        for view, vlab in (("hh", "household view"), ("sys", "system view")):
            med, share = summarise(o, "extra", view)
            rows.append(dict(phi=phi, footprint_kg_per_kWh=F, view=vlab, return_median=med, share_of_draws_repaid_pct=share))
PH = pd.DataFrame(rows)
PH.round(3).to_csv(RESULTS / "net_carbon_usefulness_threshold.csv", index=False)
print(PH.pivot_table(index="phi", columns=["footprint_kg_per_kWh", "view"], values="share_of_draws_repaid_pct").round(0).to_string())


def phi_half(F, view):
    q = PH[(PH.footprint_kg_per_kWh == F) & (PH.view == view)].sort_values("phi")
    x, y = q.phi.values, q.share_of_draws_repaid_pct.values
    if y[0] >= 50: return 0.0
    for i in range(len(x) - 1):
        if y[i] < 50 <= y[i + 1]:
            return float(x[i] + (50 - y[i]) / (y[i + 1] - y[i]) * (x[i + 1] - x[i]))
    return float("nan")


num = {}
for _, r in HF.iterrows():
    key = ("extra" if r.group == "extra capacity" else "fleet") + ("_hh" if r.view == "household view" else "_sys")
    num[f"half_footprint_{key}"] = r.footprint_with_half_of_draws_repaid
for F in (62, 210):
    for view, k in (("household view", "hh"), ("system view", "sys")):
        num[f"phi_half_{F}_{k}"] = phi_half(F, view)
sub = FT[FT.group == "extra capacity"].set_index(["footprint_kg_per_kWh", "view"])
for F in (62, 105, 179, 210, 241):
    for view, k in (("household view", "hh"), ("system view", "sys")):
        num[f"extra_share_repaid_{F}_{k}"] = float(sub.loc[(F, view), "share_of_draws_repaid_pct"])
        num[f"extra_return_{F}_{k}"] = float(sub.loc[(F, view), "return_median"])
save_numbers("19", num)
print({k: round(v, 2) for k, v in num.items()})
