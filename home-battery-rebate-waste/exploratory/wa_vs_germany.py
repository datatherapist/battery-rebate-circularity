# Exploratory (not used in the paper): home batteries added per year in Western Australia and Germany.
#   Input : exploratory/inputs_wa_vs_germany.csv (hand-entered yearly values; see Germany_source column)
#   Output: results/exploratory_wa_vs_germany_home_batteries.csv, figures/exploratory_wa_vs_germany_home_batteries.png
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import matplotlib.pyplot as plt
import pandas as pd

from common import FIGURES, RESULTS, ROOT
from style import apply_style, panel_letter

POP_WA, POP_DE = 3.0e6, 83.5e6      # rounded populations entered by hand; replace with ABS and Destatis figures before relying on per-person rates

T = pd.read_csv(ROOT / "exploratory" / "inputs_wa_vs_germany.csv")
T["WA_total_recorded"] = T[["WA_voluntary_batteries", "WA_program_batteries"]].sum(axis=1).astype(int)
T["WA_per1000"] = T.WA_total_recorded / POP_WA * 1000
T["DE_per1000"] = T.Germany_home_batteries / POP_DE * 1000
T = T[["year", "WA_voluntary_batteries", "WA_program_batteries", "WA_total_recorded", "WA_new_solar_systems",
       "Germany_home_batteries", "Germany_source", "note", "WA_per1000", "DE_per1000"]]
T.round(3).to_csv(RESULTS / "exploratory_wa_vs_germany_home_batteries.csv", index=False)
print(T.drop(columns=["Germany_source", "note"]).round(2).to_string(index=False))

apply_style()
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(wspace=.3))
a = ax[0]
v = T.WA_voluntary_batteries.fillna(0) / 1000
p = T.WA_program_batteries.fillna(0) / 1000
a.bar(T.year, v, color="#C9C9C9", edgecolor="#555", lw=.5, hatch="////", label="Voluntary reports")
a.bar(T.year, p, bottom=v, color="#B5470B", edgecolor="#555", lw=.5, label="Rebate program records")
a.legend(loc="upper left"); a.set_ylim(0, 52); a.set_title("Western Australia")
b = ax[1]
G = T.dropna(subset=["Germany_home_batteries"])
r = G.year <= 2022
b.bar(G.year[r], G.Germany_home_batteries[r] / 1000, color="#7FA6C4", edgecolor="#555", lw=.5, hatch="....", label="RWTH Aachen estimates")
b.bar(G.year[~r], G.Germany_home_batteries[~r] / 1000, color="#12436D", edgecolor="#555", lw=.5, label="BSW-Solar estimates")
b.axvline(2022.5, ymax=.62, color="#6B6B6B", ls="--", lw=.8)
b.text(2022.35, 330, "Sales tax\ncut to 0%", ha="right", fontsize=8, color="#6B6B6B")
b.legend(loc="upper left"); b.set_ylim(0, 850); b.set_title("Germany")
for q in ax:
    q.set_xlim(2015.3, 2026.7); q.set_xticks([2016, 2018, 2020, 2022, 2024, 2026]); q.set_ylabel("New batteries (thousand/year)")
for q, l in zip(ax, "ab"):
    panel_letter(q, l, dx=-.17)
fig.savefig(FIGURES / "exploratory_wa_vs_germany_home_batteries.png")
plt.close(fig)
