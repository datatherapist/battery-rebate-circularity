"""Step 20. Where do published manufacturing footprints fall against the break-even footprints of step 19?
  Input : the model of step 12 (same draws, same seed, loaded from that script's own code), results/numbers_19.json
  Output: results/net_carbon_published_footprints.csv, numbers_20.json

Step 19 gives the footprint at which half of the draws repay: about 190 kg CO2e per kWh in the household view and 41 kg in the
system view, for the extra capacity. This step puts published footprints on that line, so that the reader can see which verdicts
depend on the footprint and which do not. The published values are:
  - 58 and 92 kg per kWh of cell (Degen, Mitterfellner and Kampker 2025: "about 58-92 kg CO2-eq per kWh cell" for lithium-ion cell
    production today; read through a search extract);
  - 62 kg (54-69), the cell value of the main analysis (Peiseler et al. 2024);
  - 210 kg (179-241), the full-system value of Fett et al. 2023 (working paper);
  - up to 226 kg, derived here from Jasper et al. 2022 (primary-data life cycle assessment of a home storage system, LFP, 20 years
    and 7,300 cycles): their 31 g CO2-eq per delivered kWh excluding the use phase, times 7,300 cycles, is 226 kg per kWh of
    nominal capacity if every cycle delivered the full nominal capacity, and less if capacity fades. The conversion is ours; the
    31 g and the 7,300 cycles were read through a summary.
Exploratory: added after the main results. No new draws: the model of step 12 is re-run at each footprint with its own spread.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import numpy as np
import pandas as pd

from common import RESULTS, SEED, save_numbers

SRC = (Path(__file__).resolve().parent / "12_net_carbon_outcome.py").read_text()
MARK = "rng = np.random.default_rng(SEED)\nP = draws(rng)"
assert MARK in SRC, "step 12 changed: update the marker in step 20"
ns = {"__file__": str(Path(__file__).resolve().parent / "12_net_carbon_outcome.py"), "__name__": "step12_model"}
exec(compile(SRC.split(MARK)[0], "12_net_carbon_outcome.py (model part)", "exec"), ns)
draws, run, N = ns["draws"], ns["run"], ns["N"]
P = draws(np.random.default_rng(SEED))


def outcome(uplift):
    Q = {k: v.copy() for k, v in P.items()}
    Q["uplift"] = np.full(N, uplift)
    return run(Q)


# consistency with step 12 at the cell footprint
head = pd.read_csv(RESULTS / "net_carbon_headline.csv").set_index("quantity")["median"]
o0 = outcome(1.0)
assert abs(np.median(o0["extra_hh"] / o0["emb_extra"])
           - head["Extra capacity (bought above the new benchmark size): carbon return, household view"]) < 1e-3

FOOT = [
    (58, "Degen et al. 2025", "cell, low end of the published range"),
    (62, "Peiseler et al. 2024", "cell, main analysis"),
    (92, "Degen et al. 2025", "cell, high end of the published range"),
    (210, "Fett et al. 2023", "full system, central value"),
    (226, "Jasper et al. 2022, derived", "full system, upper bound from 31 g per delivered kWh x 7,300 cycles"),
]
rows = []
for F, src, what in FOOT:
    o = outcome(F / 62.0)
    for tag, glab in (("extra", "extra capacity"), ("fleet", "all batteries")):
        for view, vlab in (("hh", "household view"), ("sys", "system view")):
            r = o[f"{tag}_{view}"] / o[f"emb_{tag}"]
            rows.append(dict(footprint_kg_per_kWh=F, source=src, covers=what, group=glab, view=vlab,
                             return_median=float(np.median(r)), share_of_draws_repaid_pct=float((r > 1).mean() * 100)))
T = pd.DataFrame(rows)
T.to_csv(RESULTS / "net_carbon_published_footprints.csv", index=False)
print(T[T.group == "extra capacity"].round(2).to_string(index=False))

b = json.loads((RESULTS / "numbers_19.json").read_text())
num = {"breakeven_extra_hh": b["half_footprint_extra_hh"], "breakeven_extra_sys": b["half_footprint_extra_sys"]}
for F, _, _ in FOOT:
    for tag in ("extra", "fleet"):
        for view in ("hh", "sys"):
            q = T[(T.footprint_kg_per_kWh == F) & (T.group == ("extra capacity" if tag == "extra" else "all batteries"))
                  & (T.view == ("household view" if view == "hh" else "system view"))].iloc[0]
            num[f"{tag}_{view}_{F}_return"] = float(q.return_median)
            num[f"{tag}_{view}_{F}_share"] = float(q.share_of_draws_repaid_pct)
# the verdict that does not depend on the footprint: lowest published footprint is above the system-view break-even
num["lowest_published_footprint"] = 58
num["system_view_breakeven_below_all_published"] = float(b["half_footprint_extra_sys"] < 58)
num["household_breakeven_inside_published_range"] = float(58 < b["half_footprint_extra_hh"] < 226)
num["jasper_upper_bound_kg_per_kWh"] = 31 * 7300 / 1000          # 31 g per delivered kWh x 7,300 cycles, in kg
save_numbers("20", num)
print(json.dumps({k: round(v, 3) for k, v in num.items() if "_58_" in k or "breakeven" in k or "jasper" in k}, indent=1))
