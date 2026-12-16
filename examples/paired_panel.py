"""Paired sound levels for a simulated survey of four roadside barriers.

Each of 32 microphones per site records a matched reading before and after
installation. The simulation imposes weaker attenuation near openings and ends.
The 6 dB and 65 dBA cutoffs are illustrative. Fractions describe the sampled
positions, with no inference to other roads or independent replications.

Rainclouds use Gaussian kernels (fixed 1 dB bandwidth, shared density scale).
Boxes span quartiles, with median lines and whiskers to the farthest values
within 1.5 IQR. All measurements appear as points. Panel D assigns zero distance
to microphones opposite openings. It pools microphones at each distance and
shows their median and interquartile range. Panel E connects readings for the same site.
"""
import argparse
import json
from pathlib import Path
import sys

from matplotlib.figure import Figure
import matplotlib.style as style
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

PLAN = json.loads((ROOT / "assets/plans/paired.json").read_text(encoding="utf-8"))
WIDTH, HEIGHT = PLAN["page_mm"]
SITES = ("Grove", "Wharf", "Market", "Depot")
GAPS = ((), (80,), (50, 110), (40, 80, 120))
TARGET, LIMIT = 6, 65
SEED = 20349
STYLE = pf.STYLE
BEFORE, AFTER = "#3E506E", "#B45A44"
COLORS = ("#41678D", "#C78646", "#3D8C83", "#915779")
INK, MUTED, LINK, GRID = pf.INK, pf.SUMMARY, pf.LINK, "#E7E7E7"
RULE = "#A84942"


def simulate():
    """Return one paired survey along each 160 m road, in site order."""
    rng = np.random.default_rng(SEED)
    x = np.arange(2.5, 160, 5)
    records = []
    for i, gaps in enumerate(GAPS):
        # Wall segments separated by 10 m openings. Outside a wall the
        # distance to an unshielded position is zero, including in a gap.
        sections = list(zip([0] + [g + 5 for g in gaps], [g - 5 for g in gaps] + [160]))
        d = np.maximum(0, np.max([np.minimum(x - a, b - x) for a, b in sections], axis=0))
        before = (69 + (0, 2, -1, 1)[i] + 4.1 * np.sin(x / 19 + i)
                  + rng.normal(0, 2.0, len(x)))
        reduction = 2.4 + 8.5 * (1 - np.exp(-d / 11)) + rng.normal(0, np.where(d == 0, 0.55, 1))
        records.append((sections, d, before, before - reduction))
    return x, records


def axes(fig, left, top, width, height):
    return fig.add_axes([left / WIDTH, 1 - (top + height) / HEIGHT, width / WIDTH, height / HEIGHT])


def label(fig, x, y, text, **kwargs):
    fig.text(x / WIDTH, 1 - y / HEIGHT, text, va="center", **kwargs)


def marker(color, shape="o", size=3.0):
    return dict(marker=shape, ms=size, mfc=color, mec=color,
                mew=.35, ls="none", zorder=4)


def transects(fig, x, records):
    handles = [Line2D([], [], **marker(BEFORE)), Line2D([], [], **marker(AFTER, "s")),
               Line2D([], [], color=MUTED, lw=2.6, solid_capstyle="butt")]
    fig.legend(handles, ["Before", "After", "Barrier"], loc="center", ncol=3,
               bbox_to_anchor=(.5, 1 - 3.8 / HEIGHT), borderpad=0, handlelength=1.3)
    for i, (sections, _, before, after) in enumerate(records):
        ax = axes(fig, 13 + 43 * i, 14, 37.5, 25.5)
        ax.set(xlim=(-1, 161), ylim=(50, 82), xticks=range(0, 161, 40),
               yticks=[50, 60, 70, 80])
        ax.grid(axis="y", lw=.38, color=GRID)
        ax.set_axisbelow(True)
        if i:
            ax.spines["left"].set_visible(False)
            ax.tick_params(axis="y", left=False, labelleft=False)
        else:
            ax.set_ylabel("Sound level (dBA)")
        label(fig, 31.75 + 43 * i, 9, SITES[i], ha="center", color=COLORS[i], weight="bold")
        for a, b in sections:
            ax.plot([a, b], [1.04, 1.04], transform=ax.get_xaxis_transform(),
                    lw=2.6, color=MUTED, solid_capstyle="butt", clip_on=False)
        ax.vlines(x, after, before, color=LINK, lw=.72, zorder=1)
        ax.plot(x, before, **marker(BEFORE, size=2.18))
        ax.plot(x, after, **marker(AFTER, "s", size=2.05))
    label(fig, 96, 46.4, "Position along road (m)", ha="center")


def rainclouds(ax, reductions):
    # Pack only along the categorical axis. The reduction in dB stays exact.
    ax.set(xlim=(-1, 16), ylim=(-.58, 3.77), xlabel="Reduction in sound level (dB)",
           xticks=np.arange(0, 17, 2))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=.4)
    ax.axvline(TARGET, ls=(0, (3, 2.4)), color=RULE, lw=.75, zorder=1)
    xx = np.linspace(-1, 16, 400)
    for i, values in enumerate(reductions):
        y, c = 3 - i, COLORS[i]
        ax.text(-.04, y, SITES[i], transform=ax.get_yaxis_transform(),
                ha="right", va="center", color=c, weight="bold")
        density = np.exp(-.5 * (xx[:, None] - values) ** 2).mean(axis=1) / np.sqrt(2 * np.pi)
        base = y + .115
        ax.fill_between(xx, base, base + 1.62 * density, color=c, alpha=.46, lw=0)
        ax.plot(xx, base + 1.62 * density, color=c, lw=.72)
        q1, med, q3 = np.percentile(values, [25, 50, 75])
        fence = 1.5 * (q3 - q1)
        lo, hi = values[values >= q1 - fence].min(), values[values <= q3 + fence].max()
        ax.hlines(y, lo, hi, color=INK, lw=.48)
        ax.vlines([lo, hi], y - .04, y + .04, color=INK, lw=.5)
        ax.add_patch(Rectangle((q1, y - .065), q3 - q1, .13, fc="white", ec=INK, lw=.58, zorder=3))
        ax.vlines(med, y - .065, y + .065, color=INK, lw=.95, zorder=4)
        sx, sy = np.diag(ax.transData.get_matrix())[:2]
        pitch = 2.25 * ax.figure.dpi / 72
        offset = pf._spread(values * sx, pitch, .21 * sy)
        ax.plot(values, y - .345 + offset / sy, **marker(c, size=1.62))


def coverage(ax, reductions):
    ax.set(xlim=(0, 100), ylim=(-.58, 3.77), xticks=range(0, 101, 25),
           xlabel="Microphones meeting target (%)")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=.38)
    ax.set_axisbelow(True)
    for i, v in enumerate(reductions):
        n = int((v >= TARGET).sum())
        pct, y, c = 100 * n / len(v), 3 - i, COLORS[i]
        ax.barh(y, pct, height=.42, color=c, alpha=.73, lw=0)
        ax.text(106, y, f"{n}/{len(v)}", ha="left", va="center", fontsize=6.3)


def profile(ax, records, reductions):
    ax.set(xlim=(-1.8, 80), ylim=(0, 14), xticks=range(0, 81, 10),
           yticks=range(0, 15, 2), xlabel="Distance to nearest opening or barrier end (m)",
           ylabel="Reduction (dB)")
    ax.axhline(TARGET, ls=(0, (3, 2.4)), color=RULE, lw=.75)
    ax.text(79, TARGET + .45, "6 dB target", color=RULE, fontsize=6.25, ha="right")
    distance = np.concatenate([r[1] for r in records])
    unique = np.unique(distance)
    quartiles = np.array([np.percentile(reductions.ravel()[distance == d], [25, 50, 75])
                          for d in unique])
    color = "#465773"
    band = ax.fill_between(unique, quartiles[:, 0], quartiles[:, 2], color=color, alpha=.22, lw=0)
    ax.plot(unique, quartiles[:, 1], color=color, lw=1.05)
    ax.plot(unique, quartiles[:, 1], **marker(color, size=3.45))
    symbol = Line2D([], [], **marker(color, size=3.45))
    ax.legend([symbol, band], ["Median", "Interquartile range"], loc="lower right",
              ncol=2, handlelength=1.25, borderaxespad=.65)


def exceedance(ax, records):
    ax.set(xlim=(-.5, 3.5), ylim=(0, 105), ylabel="Above 65 dBA (%)",
           yticks=range(0, 101, 25))
    ax.set_xticks(range(4), SITES)
    for i, (_, _, b, a) in enumerate(records):
        pre, post = 100 * np.mean(b > LIMIT), 100 * np.mean(a > LIMIT)
        ax.vlines(i, post, pre, color=LINK, lw=1.2)
        ax.plot(i, pre, **marker(BEFORE, size=4.1))
        ax.plot(i, post, **marker(AFTER, "s", size=3.8))


def make_figure():
    x, records = simulate()
    reductions = np.array([b - a for _, _, b, a in records])
    with style.context(STYLE):
        fig = Figure(figsize=(WIDTH * pf.MM, HEIGHT * pf.MM))
        for p in PLAN["panels"]:
            left, top = p["box_mm"][:2]
            label(fig, left + .7, top + 2.5, p["id"], fontsize=10, weight="bold")
        transects(fig, x, records)
        label(fig, 14, 52.7, "Paired reductions", fontsize=7.5)
        label(fig, 109, 52.7, "32 simulated microphones per site", ha="right", fontsize=6.5, color=MUTED)
        label(fig, 126, 52.7, "Reduction of at least 6 dB", fontsize=7.5)
        rainclouds(axes(fig, 14, 55, 95, 43), reductions)
        coverage(axes(fig, 126, 55, 43, 43), reductions)
        profile(axes(fig, 14, 113, 95, 31), records, reductions)
        exceedance(axes(fig, 126, 113, 53.5, 31), records)
        return fig


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output-dir", type=Path, default=Path("out"))
    args = cli.parse_args()
    fig = make_figure()
    with style.context(STYLE):
        pf.save(fig, args.output_dir / "paired-panel")
    fig.clear()


if __name__ == "__main__":
    main()
