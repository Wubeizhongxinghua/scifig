#!/usr/bin/env python3
"""Simulated image classification errors in ten fixed centers.

Each version sees a different set of independent images at every center.
The two summaries target these centers at their observed volumes or with
equal weights. Intervals cover binomial sampling uncertainty conditional on
the centers and their volumes. They are pointwise, not simultaneous.
"""
import argparse
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as paper

BASE, UPGRADE = "#827E96", "#28847E"
IMAGE, CENTER = "#3E506E", "#AD5469"
INK, MUTED, LINK, STRIPE = paper.INK, paper.SUMMARY, paper.LINK, "#F4F6F9"
SLATE = "#72889F"

CENTERS = tuple(f"{i:02d}" for i in range(1, 11))
SEED = 4173
Z = 1.96


def simulate():
    """Return images per arm and the two independent binomial error counts."""
    rng = np.random.default_rng(SEED)
    n = np.array([5400, 3600, 2400, 1800, 1250, 960, 800, 650, 540, 440])
    p = np.array([.14, .12, .16, .09, .18, .11, .13, .17, .115, .155])
    shift = np.array([-.055, -.042, -.026, -.013, -.022, .01, -.012, .015, .021, .037])
    return n, rng.binomial(n, p), rng.binomial(n, p + shift)


def effects(n, baseline, upgrade):
    """Upgrade minus baseline in percentage points and its estimated variance."""
    p, q = baseline / n, upgrade / n
    return 100 * (q - p), 100**2 * (p * (1 - p) + q * (1 - q)) / n


def pool(delta, variance, weights):
    """Weighted average and normal 95% interval for independent centers."""
    w = np.asarray(weights) / np.sum(weights)
    estimate = w @ delta
    margin = Z * np.sqrt((w**2) @ variance)
    return estimate, estimate - margin, estimate + margin


def number(value, decimals=2, signed=False):
    fmt = ("+" if signed else "") + f".{decimals}f"
    return format(value, fmt).replace("-", "−")


def mark(ax, x, y, symbol, color, size=3.2, label=None):
    ax.plot(x, y, marker=symbol, ls="none", ms=size, mec=color,
            mfc=color, mew=.35,
            label=label, zorder=4)


def forest(ax, n, baseline, upgrade, delta, variance, summaries):
    """One row per center, with counts at left and interval endpoints at right."""
    ax.set(xlim=(0, 183), ylim=(77, 0))
    ax.axis("off")

    def label(x, y, txt, align="center", size=6.6, bold=False, color=INK):
        ax.text(x, y, txt, ha=align, va="center", fontsize=size, color=color,
                weight="bold" if bold else "normal")

    def pos(value):
        return 102 + 4.3 * value

    label(7, 3.2, "Simulated image classification", "left", 7.5, True)
    label(178.5, 3.2, f"{n.sum():,} independent images per version", "right", 6.5, color=MUTED)
    for x, txt in [(8, "Center"), (20, "Images"), (33, "Baseline"), (46, "Upgrade"),
                   (58, "Share"), (153, "Change"), (170, "95% CI")]:
        label(x, 8.2, txt, bold=True)
    label(85, 8.2, "Fewer errors", color=MUTED)
    label(119, 8.2, "More errors", color=MUTED)
    rows = 13.6 + 4.25 * np.arange(len(n))
    for y in rows[::2]:
        ax.axhspan(y - 2.125, y + 2.125, xmin=.014, xmax=.986, color=STRIPE, lw=0)
    ax.hlines([10.7, 54.65], 2.5, 180.5, lw=.55, color=LINK)
    ax.vlines(pos(0), 10.7, 65.4, color=MUTED, lw=.65)
    ax.vlines(pos(summaries[0][0]), 10.7, 57.6, color=IMAGE, lw=.65,
              linestyles=(0, (3, 2)), alpha=.7)
    for i, (y, d, error) in enumerate(zip(rows, delta, Z * np.sqrt(variance))):
        label(8, y, CENTERS[i])
        label(23, y, f"{n[i]:,}", "right")
        label(35, y, str(baseline[i]), "right")
        label(48, y, str(upgrade[i]), "right")
        label(61.4, y, f"{100*n[i]/n.sum():.1f}%", "right")
        label(156, y, number(d, signed=True), "right")
        label(170, y, f"({number(d-error)}, {number(d+error)})")
        ax.hlines(y, pos(d-error), pos(d+error), color=SLATE, lw=.95, zorder=2)
        mark(ax, pos(d), y, "s", IMAGE, size=9.5 * np.sqrt(n[i]/n.max()))

    for summary, y, caption, detail, color in zip(
            summaries, [57.6, 62.3], ["Per image", "Per center"],
            ["Weighted by image share", f"Each center receives {100/len(n):g}%"],
            [IMAGE, CENTER]):
        avg, lo, hi = summary
        label(5, y, caption, "left", 7, True, color)
        label(24, y, detail, "left", color=MUTED)
        label(156, y, number(avg), "right", 6.8, True, color)
        label(170, y, f"({number(lo)}, {number(hi)})", bold=True, color=color)
        vertices = [(pos(lo), y), (pos(avg), y - 1.37),
                    (pos(hi), y), (pos(avg), y + 1.37)]
        ax.add_patch(Polygon(vertices, fc=color,
                             ec=color, lw=.45, zorder=5))

    ticks = np.arange(-8, 9, 2)
    ax.hlines(65.4, pos(-9), pos(9), color=INK, lw=.5)
    ax.vlines(pos(ticks), 65.4, 66.3, color=INK, lw=.5)
    for tick in ticks:
        label(pos(tick), 68.3, number(tick, 0), size=6.3)
    label(102, 72.8, "Error rate, upgrade minus baseline (percentage points, pp)", size=7)
    label(5, 68.3, "Baseline and upgrade show error counts", "left", 6.2, color=MUTED)
    label(5, 72.8, "Square area shows image share", "left", 6.2, color=MUTED)
    for y, color, ls, title in [(68.3, MUTED, "-", "No change"),
                                (72.8, IMAGE, (0, (3, 2)), "Per image")]:
        ax.hlines(y, 151, 156, color=color, lw=.7, linestyles=ls)
        label(158, y, title, "left", 6.2, color=MUTED)


def diagnostics(axes, n, baseline, upgrade, delta, variance, weights, summaries):
    rates, shares, omit = axes
    x = np.arange(1, len(n) + 1)
    for ax in (rates, omit):
        ax.tick_params(labelsize=6.0)
        ax.set_xlim(.45, len(n) + .55)
        ax.set_xticks(x, CENTERS)
    rates.set(ylim=(5, 21), yticks=[5, 10, 15, 20], xlabel="Center", ylabel="Error rate (%)")
    mark(rates, x - .19, 100 * baseline / n, "o", BASE, 3.5, "Baseline")
    mark(rates, x + .19, 100 * upgrade / n, "^", UPGRADE, 3.75, "Upgrade")
    rates.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=2, frameon=False,
                 borderaxespad=0, fontsize=6.3, handlelength=1, columnspacing=1.2)

    shares.tick_params(labelsize=6.0)
    shares.set(xlim=(0, 10.25), ylim=(0, 105), xlabel="Number of largest centers",
               ylabel="Cumulative weight (%)", yticks=[0, 25, 50, 75, 100])
    shares.set_xticks(np.arange(0, 11, 2), [str(i) for i in range(0, 11, 2)])
    omit.set(ylim=(-3.6, .15), yticks=[-3, -2, -1, 0], xlabel="Center omitted",
             ylabel="Pooled change (pp)")
    for w, (mean, _, _), color, symbol, title, ls in zip(
            weights, summaries, [IMAGE, CENTER], ["s", "o"], ["Per image", "Per center"],
            ["-", (0, (3, 2))]):
        cumulative = np.r_[0, np.cumsum(w) * 100]
        shares.plot(np.arange(len(cumulative)), cumulative, color=color, lw=.9, ls=ls)
        mark(shares, x[:-1], cumulative[1:-1], symbol, color, 2.9, title)
        # Each deletion defines a new population of nine fixed centers.
        estimates = [pool(delta, variance, w * (x != i))[0] for i in x]
        omit.axhline(mean, color=color, lw=.65, ls=ls, alpha=.8)
        omit.plot(x, estimates, symbol, ms=4.8, color="white", zorder=3)
        mark(omit, x, estimates, symbol, color, 3.3)
    for j, (w, color) in enumerate(zip(weights, [IMAGE, CENTER])):
        value = 100 * w[:2].sum()
        shares.annotate(f"{value:.1f}%", (2, value), xytext=((-4, 8), (4, -10))[j],
                        textcoords="offset points", ha="center", color=color,
                        fontsize=6.1, weight="bold")
    shares.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=2,
                  borderaxespad=0, fontsize=6.3, handlelength=1, columnspacing=1.2)
    omit.text(.5, 1.09, "Lines show the full estimates", transform=omit.transAxes,
              fontsize=6.3, color=MUTED, va="center", ha="center")


def bridge(ax, delta, weights, summaries):
    """Exact signed contributions to the gap, in descending volume order."""
    terms = (weights[0] - weights[1]) * delta
    start, end = summaries[1][0], summaries[0][0]
    levels = np.r_[start, start + np.cumsum(terms)]
    np.testing.assert_allclose(levels[-1], end)
    last = len(levels)
    ax.set(xlim=(-.6, last + .6), ylim=(-3.28, .13), yticks=[-3, -2, -1, 0],
           ylabel="Change (pp)")
    ax.set_xticks(range(last+1), ["Per center", *CENTERS, "Per image"])
    ax.tick_params(axis="x", length=0, pad=3)
    ax.spines["bottom"].set_visible(False)
    ax.axhline(0, color=LINK, lw=.6)
    for i, level in enumerate(levels):
        ax.hlines(level, i + .3, i + .7, lw=.65, color=SLATE)
    for i, term in enumerate(terms, 1):
        ax.bar(i, term, bottom=levels[i-1], width=.6, color=SLATE,
               edgecolor=SLATE, lw=.5, alpha=.8 if term < 0 else .35)
        ax.text(i, 1.085, number(term, 3, signed=True), transform=ax.get_xaxis_transform(),
                fontsize=6.4, ha="center", va="center", color=MUTED)
    for i, value, color in [(0, start, CENTER), (last, end, IMAGE)]:
        ax.bar(i, value, width=.6, color=color, lw=0)
        ax.text(i, 1.085, number(value), transform=ax.get_xaxis_transform(),
                ha="center", va="center", fontsize=6.8, color=color, weight="bold")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output-dir", type=Path, default=Path("out"))
    args = cli.parse_args()
    plt.style.use(paper.STYLE)
    n, baseline, upgrade = simulate()
    delta, variance = effects(n, baseline, upgrade)
    weights = [n/n.sum(), np.full(len(n), 1/len(n))]
    summaries = [pool(delta, variance, w) for w in weights]
    np.testing.assert_allclose(summaries[0][0], 100*(upgrade.sum()-baseline.sum())/n.sum())
    plan = json.loads((ROOT / "assets/plans/forest.json").read_text())
    width, height = plan["page_mm"]
    fig = plt.figure(figsize=(width * paper.MM, height * paper.MM))

    def axes(x, top, w, h):
        return fig.add_axes([x/width, 1-(top+h)/height, w/width, h/height])

    titles = ["", "Error rates", "Cumulative weight", "Leave one center out",
              "Contribution of each center to the difference between summaries"]
    for panel, title in zip(plan["panels"], titles):
        x, y, _, _ = panel["box_mm"]
        fig.text((x+1.3)/width, 1-(y+3.2)/height, panel["id"], va="center",
                 weight="bold", fontsize=10)
        if title:
            fig.text((x+7)/width, 1-(y+3.2)/height, title, va="center",
                     weight="bold", fontsize=7.3)
    forest(axes(*plan["panels"][0]["box_mm"]), n, baseline, upgrade,
           delta, variance, summaries)
    row = [axes(x, 88.5, w, 24.5) for x, w in [(12, 44.5), (73, 40), (130, 50)]]
    diagnostics(row, n, baseline, upgrade, delta, variance, weights, summaries)
    bridge(axes(12, 134, 168, 23), delta, weights, summaries)
    paper.save(fig, args.output_dir / "forest-panel")
    plt.close(fig)


if __name__ == "__main__":
    main()
