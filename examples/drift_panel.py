"""Separate daily drift, day effects and within-day variability on four balances.

Run from the repository root with python examples/drift_panel.py --out out.
"""
import argparse
import csv
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

WIDTH, HEIGHT = 183, 168
STYLE = pf.STYLE
COLORS = ["#4C4689", "#008C88", "#D16C29", "#AD3F6B"]
INK, RULE, GREY = "#231F20", "#BFC7CB", "#66717D"
TERMS = ["#A5ADB7", "#336088", "#84B8D6", "#E8B451"]
MARKERS = "os^D"
DAYS = np.arange(1, 25)
READS = np.arange(1, 7)
SCALES = ("S1", "S2", "S3", "S4")
TARGET = 100.


def simulate():
    """Balanced repeated readings of a 100 g mass. Errors are milligrams."""
    rng = np.random.default_rng(8676)
    # Four independent response patterns: drift, repeat scatter, day shifts and settling.
    start = np.array([-2.2, .35, -.35, 1.5])
    gain = np.array([.19, -.012, .018, -.055])
    day_sd = np.array([.17, .15, .95, .21])
    read_sd = np.array([.14, .88, .23, .21])
    within = np.array([.02, -.025, .045, -.45])
    day = start[:, None] + gain[:, None]*(DAYS-1) + day_sd[:, None]*rng.normal(size=(4, 24))
    error = (day[:, :, None] + within[:, None, None]*(READS-READS.mean())
             + read_sd[:, None, None]*rng.normal(size=(4, 24, 6)))
    return np.round(error, 3)


def summaries(error):
    """Project errors onto the mean, linear day trend, residual day means and repeats.

    The four terms are orthogonal on this complete, balanced grid. Divide each
    sum of squares by the same number of readings to obtain MSE contributions.
    """
    daily = error.mean(2)
    centred = error - daily[:, :, None]
    offset = daily.mean(1)
    t = DAYS - DAYS.mean()
    slope = daily @ t / (t @ t)
    trend = slope[:, None]*t
    resid = daily - offset[:, None] - trend
    se = np.sqrt((resid**2).sum(1) / ((len(DAYS)-2) * (t @ t)))
    parts = np.stack([offset**2, (trend**2).mean(1), (resid**2).mean(1),
                      (centred**2).mean((1, 2))], axis=1)
    np.testing.assert_allclose(parts.sum(1), (error**2).mean((1, 2)))
    # Restrict the comparison to data used by neither offset estimator.
    target = error[:, 1:, 1:]
    candidates = [target, target - daily[:, :1, None], target - error[:, 1:, :1]]
    rmse = np.stack([np.sqrt((term**2).mean((1, 2))) for term in candidates], axis=1)
    return daily, centred, slope, se, resid, parts, rmse


def write_data(path, error):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["balance", "day", "reading", "mass_g", "observed_g", "error_mg"])
        for (i, j, k), value in np.ndenumerate(error):
            writer.writerow([SCALES[i], DAYS[j], READS[k], TARGET, f"{TARGET+value/1000:.6f}",
                             f"{value:.3f}"])


def layout(fig):
    axes = []
    rows = [
        (3.6, 8.5, 42, [(2, 12, 127, "Error on a 100 g check mass"),
                        (132, 140, 180, "Linear drift (±2 SE)")]),
        (55, 60, 80.5, [(2, 12, 43, "Within-day SD"), (48, 58, 89, "Last − first"),
                         (94, 103, 134, "Daily mean"), (139, 148, 179, "After detrending")]),
        (93.5, 98.5, 119.5, [(2, 12, 88, "Position within a run"),
                             (93, 103, 179, "Changes across days")]),
        (132.5, 138, 158.5, [(2, 12, 88, "Squared error"),
                             (93, 103, 179, "Offset correction")]),
    ]
    for y, top, bottom, items in rows:
        for left, x, end, title in items:
            letter = chr(ord("A") + len(axes))
            fig.text(left/WIDTH, 1-y/HEIGHT, letter, va="center", weight="bold",
                     fontsize=10)
            fig.text(x/WIDTH, 1-y/HEIGHT, title, fontsize=7.2, va="center",
                     weight="normal")
            axes.append(fig.add_axes((x/WIDTH, 1-bottom/HEIGHT, (end-x)/WIDTH,
                                      (bottom-top)/HEIGHT)))
    return axes


def instrument_key(fig, x, y, bars=False):
    handles = [Line2D([], [], color=color, marker=marker, lw=.75, ms=2.85,
                      mfc=color, label=name)
               for color, marker, name in zip(COLORS, MARKERS, SCALES)]
    if bars:
        handles = [Rectangle((0, 0), 1, 1, fc=c, lw=0, label=name)
                   for c, name in zip(COLORS, SCALES)]
    fig.legend(handles=handles, loc="center right", ncol=4, borderaxespad=0, borderpad=0,
               handlelength=1.3, handletextpad=.34, columnspacing=1.05,
               bbox_to_anchor=(x/WIDTH, 1-y/HEIGHT), fontsize=6.2)


def tracks(a, b, error, daily, slope, se):
    """Map 1 mg to the same vertical distance in each row, including the scale bar."""
    assert np.abs(error).max() < 3
    bases = np.arange(3, -1, -1)*6.2
    for row, base in enumerate(bases):
        color = COLORS[row]
        a.hlines(base, .5, 24.5, color=RULE, lw=.53, zorder=0)
        for day, readings in zip(DAYS, error[row]):
            xs = day + np.linspace(-.36, .36, 6)
            a.plot(xs, base+readings, lw=.66, marker="o", ms=1.5, mew=.36,
                   color=color, mfc=color, zorder=2)
        a.plot(DAYS, base+daily[row], color=INK, lw=.5, marker="_", ms=3.5,
               mew=.8, zorder=3)
        b.errorbar(slope[row], base, xerr=2*se[row], fmt=MARKERS[row], ms=4.1, mew=.8,
                   mfc=color, lw=1, color=color, capsize=2.3)
        b.text(slope[row], base+1.65, f"{slope[row]:+.3f}".replace("-", "−"),
               ha="center", va="center", fontsize=6.15,
               bbox=dict(fc="white", ec="none", pad=.3))
    a.plot([25.1, 25.1], [-1, 1], color=INK, lw=.65, marker="_", ms=2.3)
    a.text(25.4, 0, "2 mg", fontsize=5.9, va="center")
    for ax in (a, b):
        ax.set(ylim=(-3.1, bases[0]+3.1), yticks=bases, yticklabels=SCALES)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    a.set(xlim=(.3, 26.8), xticks=[1, 4, 8, 12, 16, 20, 24], xlabel="Day")
    a.plot([], [], marker="o", color=GREY, lw=.66, ms=1.7, label="Six readings")
    a.plot([], [], color=INK, lw=.5, marker="_", ms=3.5, label="Daily mean")
    a.legend(ncol=2, loc="lower right", bbox_to_anchor=(1, 1.075), borderaxespad=0)
    b.axvline(0, color=RULE, ls="--", lw=.7, zorder=0)
    b.set(xlim=(-.11, .235), xticks=[-.1, 0, .1, .2], xlabel="Slope (mg/day)")


def distributions(c, d, e, f, error, daily, resid):
    """Every offset on x refers to the same day across the four panels."""
    summaries = [
        (c, error.std(axis=2, ddof=1), (0, 1.55), [0, .5, 1, 1.5], "SD (mg)"),
        (d, error[:, :, -1] - error[:, :, 0], (-3.5, 3.5), [-3, 0, 3], "Change (mg)"),
        (e, daily, (-2.8, 2.8), [-2, 0, 2], "Error (mg)"),
        (f, resid, (-2.8, 2.8), [-2, 0, 2], "Residual (mg)"),
    ]
    for ax, values, bounds, ticks, label in summaries:
        if bounds[0] < 0:
            ax.axhline(0, color=RULE, lw=.5, zorder=0)
        assert bounds[0] < values.min() <= values.max() < bounds[1]
        for k, (color, data) in enumerate(zip(COLORS, values)):
            q1, median, q3 = np.percentile(data, [25, 50, 75])
            ax.add_patch(Rectangle((k-.32, q1), .64, q3-q1, lw=0, fc=color, alpha=.17))
            ax.plot(k+np.linspace(-.26, .26, len(DAYS)), data, "o", ms=1.95, mew=.47,
                    color=color, mfc=color, alpha=.82)
            ax.plot([k-.32, k+.32], [median, median], color=INK, lw=.85)
        ax.set(xlim=(-.55, 3.55), ylim=bounds, yticks=ticks, ylabel=label, xticks=np.arange(4),
               xticklabels=SCALES, xlabel="Balance")


def time_scales(g, h, daily, centred):
    g.axhline(0, lw=.5, color=RULE, zorder=0)
    lags = np.arange(1, 13)
    for k, (color, marker) in enumerate(zip(COLORS, MARKERS)):
        style = dict(marker=marker, color=color, ms=3, lw=.95, mew=.65,
                     mfc=color)
        means = centred[k].mean(axis=0)
        se = centred[k].std(axis=0, ddof=1) / np.sqrt(len(DAYS))
        g.errorbar(READS + .058*(k-1.5), means, yerr=2*se, elinewidth=.6,
                   capsize=1.4, **style)
        deltas = [np.sqrt(np.mean((daily[k, lag:] - daily[k, :-lag])**2)) for lag in lags]
        h.plot(lags, deltas, **style)
    h.yaxis.labelpad = 3.4
    g.set(xlim=(.7, 6.3), xticks=READS, xlabel="Reading number", ylim=(-1.4, 1.4),
          yticks=[-1, 0, 1], ylabel="Deviation (mg)")
    h.set(xlim=(.6, 12.4), xticks=[1, 2, 4, 6, 8, 10, 12], xlabel="Lag (days)",
          ylim=(0, 2.5), yticks=[0, .5, 1, 1.5, 2, 2.5], ylabel="RMS change (mg)")


def contributions(i, j, parts, rmse):
    keys = ("Bias", "Trend", "Day residual", "Within")
    y = np.arange(3, -1, -1)
    bounds = np.column_stack([np.zeros(4), np.cumsum(parts, axis=1)])
    for k, color in enumerate(TERMS):
        i.barh(y, parts[:, k], left=bounds[:, k], color=color, lw=0, height=.46, label=keys[k])
    for row, base in enumerate(y):
        x1, x2 = bounds[row, [1, 3]]
        i.plot([x1, x1, x2, x2], base+np.array([.30, .41, .41, .30]), lw=.6, color=INK)
        i.text(2.1, base+.05, f"{(x2-x1)/bounds[row, -1]:.1%}", ha="right", va="center",
               fontsize=6.25)
    i.set(ylim=(-.46, 3.58), yticks=y, yticklabels=SCALES, xlim=(0, 2.1),
          xticks=[0, .5, 1, 1.5], xlabel="Mean squared error (mg²)")
    i.tick_params(axis="y", length=0)
    i.spines["left"].set_visible(False)
    i.legend(ncol=4, handlelength=1.05, handletextpad=.38, columnspacing=1.05, fontsize=6,
             loc="lower right", bbox_to_anchor=(.852, 1.14), borderaxespad=0)
    i.text(1, 1.255, "Day share", ha="right", va="center", transform=i.transAxes, fontsize=5.8)
    for k, color in enumerate(COLORS):
        x = np.arange(rmse.shape[1]) + .18*(k-1.5)
        j.bar(x, rmse[k], width=.157, lw=0, color=color)
    j.set(xticks=[0, 1, 2], xticklabels=["None", "Day 1 mean", "First each day"],
          ylabel="RMSE (mg)", ylim=(0, 3), yticks=[0, 1, 2, 3], xlabel="Offset subtracted")


def render(error):
    daily, centred, slope, se, resid, parts, rmse = summaries(error)
    fig = plt.figure(figsize=(WIDTH*pf.MM, HEIGHT*pf.MM), dpi=150)
    a, b, c, d, e, f, g, h, i, j = layout(fig)
    tracks(a, b, error, daily, slope, se)
    distributions(c, d, e, f, error, daily, resid)
    time_scales(g, h, daily, centred)
    contributions(i, j, parts, rmse)
    instrument_key(fig, 88, 93.5)
    instrument_key(fig, 179, 132.5, bars=True)
    np.testing.assert_allclose(a.transData.transform([[0, 0], [0, 18.6]])[:, 1],
                               b.transData.transform([[0, 0], [0, 18.6]])[:, 1])
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out"))
    out = parser.parse_args().out
    out.mkdir(exist_ok=True, parents=True)
    data = simulate()
    write_data(out / "drift.csv", data)
    with plt.style.context(STYLE):
        fig = render(data)
        pf.save(fig, out / "drift-panel", dpi=350)
        plt.close(fig)


if __name__ == "__main__":
    main()
