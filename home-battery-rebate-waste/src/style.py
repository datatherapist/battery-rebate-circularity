# Plain-matplotlib figure style used for all figures.
import matplotlib as mpl


def apply_style():
    mpl.rcParams.update({
        "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
        "axes.titleweight": "normal", "axes.titlelocation": "left",
        "legend.fontsize": 8, "legend.title_fontsize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "legend.frameon": False,
        "savefig.dpi": 400, "savefig.bbox": "tight",
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def panel_letter(ax, letter, dx=-0.18, dy=1.02):
    # Bold panel letter outside the top-left corner of the axes.
    ax.text(dx, dy, letter, transform=ax.transAxes, fontsize=10,
            fontweight="bold", ha="left", va="bottom")
