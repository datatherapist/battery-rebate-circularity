"""Step 5. Figures 1 and 2 of the paper.
  Input : results/australia_home_batteries_monthly.csv, retirement_curves_12y.csv, waste_kt_by_year.csv
  Output: figures/paper_fig1.png, figures/paper_fig2.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import FIGURES, RESULTS, load_monthly
from style import apply_style, panel_letter

O, B, GY = "#B5470B", "#12436D", "#6B6B6B"
TICKS = [0, 3, 6, 9, 12]
TICK_LABELS = ["Jul\n2025", "Oct", "Jan\n2026", "Apr", "Jul"]


def make_fig1(d):
    apply_style()
    x = np.arange(15)
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.4), gridspec_kw=dict(wspace=.32, hspace=.55))
    # a. certificates earned per extra kWh
    a = ax[0, 0]
    a.plot([0, 50], [9.3] * 2, ":", color=GY, lw=1.6)
    a.plot([0, 50], [8.4] * 2, "--", color=B)
    a.step([0, 14, 28, 50], [6.8, 6.8, 4.08, 1.02], where="pre", color=O, lw=1.8)
    a.text(49, 9.5, "July–December 2025", ha="right", color=GY, fontsize=8)
    a.text(49, 7.5, "January–April 2026", ha="right", color=B, fontsize=8)
    a.text(29, 1.35, "From 1 May 2026", color=O, fontsize=8)
    a.set_xlim(0, 50); a.set_ylim(0, 11)
    a.set_xlabel("Battery capacity (usable kWh)"); a.set_ylabel("Certificates per extra kWh")
    a.set_title("Support for each extra kWh")
    # b. capacity installed each month (the last month is incomplete)
    a = ax[0, 1]
    a.bar(x, d.MWh_national / 1000, color=["#8A8A8A"] * 14 + ["#D0D0D0"], edgecolor="#555", lw=.5)
    a.set_ylabel("Capacity (GWh per month)"); a.set_ylim(0, 3.6); a.set_title("Capacity installed")
    # c. average size with separate straight-line fits before and after May 2026
    a = ax[1, 0]
    a.plot(x, d.avg_size_kWh, "o", color=O, ms=4)
    XX = np.c_[np.ones(15), x, (x >= 10) * 1., (x - 10) * (x >= 10)]
    bb = np.linalg.lstsq(XX, d.avg_size_kWh.values, rcond=None)[0]
    f = XX @ bb
    a.plot(x[:10], f[:10], color=O); a.plot(x[10:], f[10:], color=O)
    a.plot(x[9:12], bb[0] + bb[1] * x[9:12], ":", color=GY)
    a.set_ylim(0, 45); a.set_ylabel("Average battery size (kWh)"); a.set_title("Average size and fitted trends")
    # d. share of installations by size band
    a = ax[1, 1]
    bot = np.zeros(15)
    for c, cc, n, h in zip(["pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh"],
                           ["#D6E4EE", "#8FB3CE", "#3F7CA8", "#12436D"],
                           ["0–14", "14–28", "28–50", "50–100"], ["", "//", "", ".."]):
        a.bar(x, d[c], bottom=bot, color=cc, edgecolor="white", lw=.4, hatch=h, label=n)
        bot += d[c].values
    a.legend(title="kWh", ncol=4, loc="upper center", bbox_to_anchor=(.5, -.24), columnspacing=1, handlelength=1.2)
    a.set_ylabel("Share of installations (%)"); a.set_title("Share by size band"); a.set_ylim(0, 102)
    for q in (ax[0, 1], ax[1, 0], ax[1, 1]):
        q.set_xticks(TICKS); q.set_xticklabels(TICK_LABELS); q.set_xlim(-.8, 14.8)
        q.axvline(9.5, color=GY, ls="--", lw=.9)    # 1 May 2026
        q.axvline(5.5, color=GY, ls=":", lw=.9)     # 1 January 2026
    for q, l in zip(ax.flat, "abcd"):
        panel_letter(q, l, dx=-.2, dy=1.05)
    return fig


def make_fig2(curves, waste):
    apply_style()
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(wspace=.3))
    y = curves.year
    a = ax[0]
    a.plot(y, curves.as_installed_GWh, color=O, lw=2.4, label="As installed")
    a.plot(y, curves.even_15_months_GWh, "--", color=B, label="Same total, no rush")
    a.plot(y, curves.even_to_2029_GWh, ":", color=GY, lw=1.8, label="Same total, to end of 2029")
    a.set_ylim(0, 2.7); a.set_xlim(2026, 2054); a.legend(loc="upper right")
    a.set_ylabel("Capacity retiring (GWh per year)"); a.set_title("Retirement with a 12-year mean life")
    a = ax[1]
    a.fill_between(waste.year, waste["waste_kt_low_2.5"], waste["waste_kt_high_97.5"], color="#C9D8E4", lw=0, label="95% range")
    a.plot(waste.year, waste.waste_kt_median, color=B, label="Median")
    a.set_xlim(2026, 2054); a.set_ylim(0, 42); a.legend(loc="upper right")
    a.set_ylabel("Waste (thousand tonnes/year)"); a.set_title("Waste with all inputs varied")
    for q in ax:
        q.set_xticks([2030, 2040, 2050])
    for q, l in zip(ax, "ab"):
        panel_letter(q, l, dx=-.16)
    return fig


if __name__ == "__main__":
    d = load_monthly()
    fig = make_fig1(d); fig.savefig(FIGURES / "paper_fig1.png"); plt.close(fig)
    curves = pd.read_csv(RESULTS / "retirement_curves_12y.csv")
    waste = pd.read_csv(RESULTS / "waste_kt_by_year.csv")
    fig = make_fig2(curves, waste); fig.savefig(FIGURES / "paper_fig2.png"); plt.close(fig)
    print("saved", FIGURES / "paper_fig1.png", FIGURES / "paper_fig2.png")
