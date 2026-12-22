#!/usr/bin/env python3
"""Figures 12.3 and 12.4 of The Coupled World.

    python us_loop.py               # writes the file for Figure 12.3
    python eighteen_countries.py    # writes the file for Figure 12.4 (needs the download)
    python book_figures.py

Draws the figures whose input is present in out/.
"""
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from us_loop import required_response

OUT = Path(__file__).resolve().parent / "out"
MAROON = "#7A0019"
plt.rcParams.update({"font.family": ["Liberation Serif", "Times New Roman", "DejaVu Serif"], "font.size": 10.5, "axes.linewidth": 0.9,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white", "axes.facecolor": "white"})


def figure_12_3():
    s = pd.read_csv(OUT / "us_rolling_response.csv", index_col=0).rho
    b = pd.read_csv(OUT / "us_record.csv", index_col=0).b[2025]
    fig, a = plt.subplots(figsize=(6.15, 3.5))
    # required response at 2025 debt, r = 5, g = 4.5, for lenders' responses of 1.44 to 4 basis points a point
    a.axhspan(required_response(b, 0.5, 1.44), required_response(b, 0.5, 4), color="0.82", lw=0); a.axhline(0, color="k", lw=0.9)
    a.plot(s.index, s.values, color=MAROON, lw=2.2)
    a.set_xlim(1972, 2025); a.set_ylim(-0.2, 0.31)
    a.set_xlabel("last year of the 25-year window"); a.set_ylabel("budget response to debt, " + r"$\rho$")
    a.text(1973, 0.275, "above zero: budgets tightened as debt rose"); a.text(1973, -0.175, "below zero: budgets loosened as debt rose")
    a.text(1973, -0.045, "shaded: response required at 2025 debt\nrepriced at 5 percent, equation (12.6)", va="top")
    a.tick_params(width=0.9, length=4); fig.tight_layout(); fig.savefig(OUT / "figure_12_3.png", dpi=400); plt.close(fig)


def figure_12_4():
    e = pd.read_csv(OUT / "cases.csv")
    fig, a = plt.subplots(figsize=(6.15, 3.9))
    a.axhline(0, color="k", lw=0.8); a.axvline(0, color="k", lw=0.8)
    a.scatter(e.shortfall.clip(-0.35, 0.35), e.change, s=17, facecolors="none", edgecolors="0.35", lw=0.8)
    u = e[e.iso == "USA"]; a.scatter(u.shortfall.clip(-0.35, 0.35), u.change, s=30, color=MAROON, zorder=3, label="United States")
    a.set_xlabel("shortfall of the correction over the previous 20 years"); a.set_ylabel("change in debt over the next 10 years,\npoints of GDP")
    a.legend(frameon=True, facecolor="white", edgecolor="white", framealpha=1, loc="upper left", handletextpad=0.2)
    a.text(0.0, 1.03, "below zero: a departure should shrink", transform=a.transAxes); a.text(1.0, 1.03, "above zero: grow", transform=a.transAxes, ha="right")
    a.tick_params(width=0.9, length=4); fig.tight_layout(); fig.savefig(OUT / "figure_12_4.png", dpi=400); plt.close(fig)


for draw, needs in ((figure_12_3, "us_rolling_response.csv"), (figure_12_4, "cases.csv")):
    if (OUT / needs).exists(): draw(); print("drawn:", draw.__name__)
    else: print("skipped:", draw.__name__, "- run the script that writes out/" + needs)
