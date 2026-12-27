"""Step 14. The eight single-column figures of the manuscript.

  Input : results/australia_home_batteries_monthly.csv (step 1), retirement_curves_12y.csv and
          waste_kt_by_year.csv (step 4), size_band_installs_monthly.csv, size_band_support_vs_installs.csv and
          size_band_response_baselines.csv (step 13)
  Output: figures/fig_1_support_per_kwh.png            Figure 1  certificates per extra kWh under the three rule sets
          figures/fig_2_average_size.png               Figure 2  average size with fitted trends
          figures/fig_3_share_by_size_band.png         Figure 3  share of installations by size band
          figures/fig_4_installations_by_band.png      Figure 4  installations a month by band, log scale
          figures/fig_5_change_by_band.png             Figure 5  change in installations by band
          figures/fig_6_capacity_installed.png         Figure 6  capacity installed each month
          figures/fig_7_annual_waste.png               Figure 7  annual waste, median and 95% range
          figures/fig_8_retirement_timing.png          Figure 8  retirement under three timing scenarios

Each figure is 3.5 inches wide (one journal column) and is drawn at 400 dpi. Figure numbers follow the order in
which the manuscript first cites them. The figures replace the three multi-panel figures of the earlier draft.
Run after steps 1, 3, 4 and 13.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make `common` importable however the script is started
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from common import FIGURES, RESULTS, load_monthly
from style import apply_style

O, B, GY = "#B5470B", "#12436D", "#6B6B6B"      # orange, blue, grey
W, H = 3.5, 2.6                                  # figure width and standard height, inches
BANDS = ["0-14", "14-28", "28-50", "50+"]
RAMP = ["#5aa0d0", "#2f78b0", "#1b4f80", "#0a2644"]   # one hue, light to dark, for the four size bands
x15 = np.arange(15)                              # July 2025 = 0 ... September 2026 = 14


def new(h=H):
    return plt.subplots(figsize=(W, h))


def month_axes(ax):
    # month ticks, a dotted line at 1 January 2026 and a dashed line at 1 May 2026
    ax.set_xticks([0, 3, 6, 9, 12])
    ax.set_xticklabels(["Jul\n2025", "Oct", "Jan\n2026", "Apr", "Jul"])
    ax.set_xlim(-.8, 14.8)
    ax.axvline(9.5, color=GY, ls="--", lw=.9)
    ax.axvline(5.5, color=GY, ls=":", lw=.9)
    tr = ax.get_xaxis_transform()
    ax.text(5.6, 1.02, "1 Jan", transform=tr, fontsize=8, color=GY, ha="left", va="bottom")
    ax.text(9.6, 1.02, "1 May", transform=tr, fontsize=8, color=GY, ha="left", va="bottom")


def save(fig, name):
    fig.savefig(FIGURES / name)
    plt.close(fig)
    print("saved", FIGURES / name)


def fig1():
    # certificates earned per extra usable kWh: flat 9.3 (Jul-Dec 2025), flat 8.4 (Jan-Apr 2026), tiered from 1 May 2026
    fig, a = new()
    a.plot([0, 50], [9.3] * 2, ":", color=GY, lw=1.6)
    a.plot([0, 50], [8.4] * 2, "--", color=B)
    a.step([0, 14, 28, 50], [6.8, 6.8, 4.08, 1.02], where="pre", color=O, lw=1.8)
    a.text(49, 9.55, "July–December 2025", ha="right", color=GY, fontsize=8)
    a.text(49, 7.6, "January–April 2026", ha="right", color=B, fontsize=8)
    a.text(29, 1.4, "From 1 May 2026", color=O, fontsize=8)
    a.set_xlim(0, 50)
    a.set_ylim(0, 11)
    a.set_xlabel("Battery capacity (usable kWh)")
    a.set_ylabel("Certificates per extra kWh")
    save(fig, "fig_1_support_per_kwh.png")


def fig2(d):
    # average size with separate straight lines before and after 1 May 2026 (same model as step 3)
    fig, a = new()
    XX = np.c_[np.ones(15), x15, (x15 >= 10) * 1., (x15 - 10) * (x15 >= 10)]
    bb = np.linalg.lstsq(XX, d.avg_size_kWh.values, rcond=None)[0]
    f = XX @ bb
    a.plot(x15, d.avg_size_kWh, "o", color=O, ms=4, ls="none")
    a.plot(x15[:10], f[:10], color=O)
    a.plot(x15[10:], f[10:], color=O)
    a.plot(x15[9:12], bb[0] + bb[1] * x15[9:12], ":", color=GY)
    a.annotate("", xy=(10, f[10] + .6), xytext=(10, bb[0] + bb[1] * 10 - .6),
               arrowprops=dict(arrowstyle="->", color="black", lw=.9))
    a.text(10.35, 30.5, f"{bb[2]:.1f} kWh".replace("-", "−"), fontsize=8, color="black", ha="left", va="center")
    a.text(.2, 30, "Fitted trends", fontsize=8, color=O, ha="left", va="center")
    a.text(11.2, 40.5, "Earlier trend,\nextended", fontsize=8, color=GY, ha="left", va="center")
    a.set_ylim(0, 45)
    a.set_ylabel("Average battery size (kWh)")
    month_axes(a)
    save(fig, "fig_2_average_size.png")


def fig3(d):
    # stacked bars: the regulator's share of installations in each size band
    fig, a = new(2.6)
    bot = np.zeros(15)
    for c, cc, n, h in zip(["pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh"],
                           ["#D6E4EE", "#8FB3CE", "#3F7CA8", "#12436D"],
                           ["0–14", "14–28", "28–50", "50–100"], ["", "//", "", ".."]):
        a.bar(x15, d[c], bottom=bot, color=cc, edgecolor="white", lw=.4, hatch=h, label=n)
        bot += d[c].values
    a.set_ylabel("Share of installations (%)")
    a.set_ylim(0, 102)
    month_axes(a)
    a.legend(title="Size band (kWh)", ncol=4, loc="upper center", bbox_to_anchor=(.5, -.2),
             columnspacing=1, handlelength=1.2)
    save(fig, "fig_3_share_by_size_band.png")


def fig4(mon):
    # installations a month by band, February to August 2026, log scale; September is left out (incomplete)
    sel = mon[(mon.month >= "2026-02") & (mon.month <= "2026-08")].reset_index(drop=True)
    names = ["0–14 kWh", "14–28 kWh", "28–50 kWh", "50+ kWh"]
    txt = ["#2c6a99", RAMP[1], RAMP[2], RAMP[3]]
    nudge = [1.0, 1.25, 0.8, 1.0]              # keeps the end-of-line labels apart
    fig, a = new()
    xs = np.arange(len(sel))
    for b, c, t, n, fct in zip(BANDS, RAMP, txt, names, nudge):
        a.plot(xs, sel[b].values, "-o", color=c, lw=1.4, ms=3.2)
        a.text(xs[-1] + .25, sel[b].values[-1] * fct, n, color=t, fontsize=8, va="center", ha="left")
    a.axvline(2.5, color=GY, ls="--", lw=.9)
    a.set_yscale("log")
    a.set_ylim(60, 1.2e5)
    a.set_xlim(-.35, 8.9)
    a.text(2.6, 1.02, "1 May", transform=a.get_xaxis_transform(), fontsize=8, color=GY, ha="left", va="bottom")
    a.set_xticks(xs)
    a.set_xticklabels(["Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"])
    a.set_yticks([100, 1000, 10000, 100000])
    a.set_yticklabels(["100", "1k", "10k", "100k"])
    a.minorticks_off()
    a.set_xlabel("Month, 2026")
    a.set_ylabel("Installations a month")
    save(fig, "fig_4_installations_by_band.png")


def fig5(sup, base):
    # change in mean monthly installations, May-Aug against Feb-Mar, with the range across four baselines
    lo, hi = base[BANDS].min(), base[BANDS].max()
    tab = pd.DataFrame({"support_pct": sup.set_index("band").total_support_change_pct,
                        "installs_pct": sup.set_index("band").change_installs_pct, "bmin": lo, "bmax": hi})
    fig, a = new()
    for i, (b, c) in enumerate(zip(BANDS, RAMP)):
        r = tab.loc[b]
        a.bar(i, r.installs_pct, width=.55, color=c, zorder=2)
        a.plot([i, i], [r.bmin, r.bmax], color="black", lw=1.0, zorder=3)
        for v in (r.bmin, r.bmax):
            a.plot([i - .08, i + .08], [v, v], color="black", lw=1.0, zorder=3)
    a.plot(np.arange(4), tab.support_pct.values, "D", color="white", mec="black", mew=1.1, ms=5, ls="none", zorder=4)
    a.axhline(0, color="black", lw=.8)
    a.set_xticks(np.arange(4))
    a.set_xticklabels(["0–14", "14–28", "28–50", "50+"])
    a.set_xlabel("Battery size band (kWh)")
    a.set_ylabel("Change (%)")
    a.set_ylim(-108, 82)
    a.margins(x=.06)
    big = tab.loc["28-50", "installs_pct"]       # label of the 28-50 kWh bar, below the bar
    a.text(2, big - 7.5, f"{big:.1f}%".replace("-", "−"), ha="center", va="top", fontsize=8, color="black", zorder=5)
    a.legend(handles=[Patch(fc=GY, label="Installations"),
                      Line2D([0], [0], color="black", lw=1.0, label="Range across baselines"),
                      Line2D([0], [0], marker="D", mfc="white", mec="black", ls="none", ms=4.5,
                             label="Total support per battery")],
             loc="upper right", fontsize=8, handlelength=1.2, borderaxespad=.2)
    save(fig, "fig_5_change_by_band.png")


def fig6(d):
    # capacity installed each month; the last month is incomplete in the regulator's report
    fig, a = new()
    a.bar(x15, d.MWh_national / 1000, color=["#8A8A8A"] * 14 + ["#D0D0D0"], edgecolor="#555", lw=.5)
    a.set_ylabel("Capacity (GWh per month)")
    a.set_ylim(0, 3.6)
    month_axes(a)
    a.annotate("September\nincomplete", xy=(14, 0.45), xytext=(13.9, 1.45), ha="center", fontsize=8, color=GY,
               arrowprops=dict(arrowstyle="-", color=GY, lw=.7))
    save(fig, "fig_6_capacity_installed.png")


def fig7(wst):
    # median of the yearly draws and their central 95% (step 4)
    fig, a = new()
    a.fill_between(wst.year, wst["waste_kt_low_2.5"], wst["waste_kt_high_97.5"], color="#C9D8E4", lw=0, label="95% range")
    a.plot(wst.year, wst.waste_kt_median, color=B, label="Median")
    a.set_xlim(2026, 2054)
    a.set_ylim(0, 42)
    a.set_xticks([2030, 2040, 2050])
    a.legend(loc="upper right", fontsize=8)
    a.set_ylabel("Waste (thousand tonnes per year)")
    a.set_xlabel("Year")
    save(fig, "fig_7_annual_waste.png")


def fig8(cur):
    # capacity retiring each year, 12-year mean life: as installed, evenly over 15 months, evenly to end of 2029
    fig, a = new()
    y = cur.year
    a.plot(y, cur.as_installed_GWh, color=O, lw=2.4, label="As installed")
    a.plot(y, cur.even_15_months_GWh, "--", color=B, label="Same total, evenly over 15 months")
    a.plot(y, cur.even_to_2029_GWh, ":", color=GY, lw=1.8, label="Same total, to end of 2029")
    a.set_ylim(0, 2.7)
    a.set_xlim(2026, 2054)
    a.set_xticks([2030, 2040, 2050])
    a.legend(loc="upper right", fontsize=8)
    a.set_ylabel("Capacity retiring (GWh per year)")
    a.set_xlabel("Year")
    save(fig, "fig_8_retirement_timing.png")


if __name__ == "__main__":
    apply_style()
    d = load_monthly()
    mon = pd.read_csv(RESULTS / "size_band_installs_monthly.csv")
    sup = pd.read_csv(RESULTS / "size_band_support_vs_installs.csv")
    base = pd.read_csv(RESULTS / "size_band_response_baselines.csv")
    cur = pd.read_csv(RESULTS / "retirement_curves_12y.csv")
    wst = pd.read_csv(RESULTS / "waste_kt_by_year.csv")
    fig1()
    fig2(d)
    fig3(d)
    fig4(mon)
    fig5(sup, base)
    fig6(d)
    fig7(wst)
    fig8(cur)
