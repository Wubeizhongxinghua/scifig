"""Pooled frame loss and three matched outcomes in 16 simulated cameras."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.container import ErrorbarContainer
from matplotlib.legend_handler import HandlerErrorbar, HandlerLine2D
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import paper_figure as pf

STYLE = pf.STYLE
COLORS = pf.RELATED
HEAT = pf.ROSE
LETTERS = "ABCD"
LETTER_PT = 10
HOLLOW = False

W, H = 184, 113  # millimetres
MODES = ("Adaptive", "Fixed", "Median", "Raw")
METRICS = (
    ("rmse_um", "Localization RMSE (μm)", (0.8, 4.6), [1, 2, 3, 4], 2),
    ("snr_db", "Signal-to-noise ratio (dB)", (24, 41), [25, 30, 35, 40], 1),
    ("energy_mJ", "Energy (mJ)", (2.3, 7.1), [3, 4, 5, 6, 7], 2),
)


def read_camera(path):
    """Join on camera ID and mode, independently of CSV row order."""
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["camera"], row["mode"])
            if key in records or key[1] not in MODES:
                raise ValueError(f"Duplicate or unexpected record {key}")
            n, k = int(row["frames"]), int(row["lost"])
            if n <= 0 or not 0 <= k <= n:
                raise ValueError(f"Invalid counts at {key}")
            records[key] = [n, k] + [float(row[m[0]]) for m in METRICS]
    cameras = sorted({c for c, m in records})
    if len(cameras) != 16 or len(records) != len(cameras) * len(MODES):
        raise ValueError("This plate expects a complete 16-camera × 4-mode design.")
    values = np.asarray([[records[c, m] for m in MODES] for c in cameras])
    if not np.isfinite(values).all():
        raise ValueError("A measurement is missing or nonfinite.")
    return cameras, values[:, :, 0].astype(int), values[:, :, 1].astype(int), values[:, :, 2:]


def axes(fig, left, top, width, height):
    """Page coordinates in mm from the upper left."""
    page_h = fig.get_figheight() / pf.MM
    return fig.add_axes((left / W, 1 - (top + height) / page_h, width / W, height / page_h))


def label(fig, x, y, s, size=7, align="center", weight="normal", **kw):
    return fig.text(x / W, 1 - y * pf.MM / fig.get_figheight(), s, fontsize=size, ha=align, va="center",
                    fontweight=weight, **kw)


def loss_panel(fig, ids, frames, lost, pooled, colors):
    rates = 100 * lost / frames
    if rates.max() > 50 or pooled.max() > 15:
        raise ValueError("Extend the heatmap or pooled axis to accommodate the new data.")
    label(fig, 2.2, 4.8, LETTERS[0], LETTER_PT, "left", "bold")
    label(fig, 14.5, 4.8, "Frame loss by camera (%)", 7.5, "left")
    label(fig, 142, 4.8, "Pooled loss (%)", 7.5)
    label(fig, 172.6, 4.8, "Lost / total", 7.5)
    # Overlap adjacent strips to avoid PDF antialiasing seams at screen resolution.
    norm = matplotlib.colors.Normalize(0, 50)
    key = axes(fig, 79.5, 2.25, 40.5, 2.25)
    key.set(xlim=(0, 50), ylim=(0, 1), yticks=[], xticks=[0, 10, 20, 30, 40, 50])
    key.spines[:].set_visible(False)
    key.tick_params(axis="x", length=1.3, pad=.8, labelsize=5.6)
    for i in range(256):
        # A slight underlap keeps vector PDF viewers from showing tile seams.
        key.add_patch(Rectangle((50*i/256, 0), 2*50/256, 1, lw=0,
                                fc=HEAT(i/255), antialiased=False))

    top, height = 10, 26
    heat = axes(fig, 14.5, top, 110.4, height)
    heat.set(xlim=(-.5, len(ids)-.5), ylim=(3.5, -.5))
    heat.set_xticks(range(len(ids)), ids, fontsize=6.2)
    heat.set_yticks(range(4), MODES)
    heat.tick_params(axis="both", length=0, pad=4)
    heat.spines[:].set_visible(False)
    for i, j in np.ndindex(rates.shape):
        pct = rates[i, j]
        face = HEAT(norm(pct))
        heat.add_patch(Rectangle((i-.5, j-.5), 1, 1, facecolor=face,
                                 edgecolor="white", linewidth=.5))
        # Use half-up rounding, so e.g. 9/80 is shown as 11.3%.
        text = "0" if pct == 0 else str(Decimal(str(pct)).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP))
        heat.text(i, j, text, ha="center", va="center", fontsize=6.15,
                  color=pf.cell_ink(face))

    bars = axes(fig, 127, top, 34.3, height)
    bars.set(xlim=(0, 19.5), ylim=(3.5, -.5), yticks=[], xticks=[0, 5, 10, 15])
    bars.barh(range(4), pooled, color=[colors[m] for m in MODES], height=.58)
    counts = axes(fig, 162, top, 20.7, height)
    counts.set(xlim=(0, 1), ylim=bars.get_ylim())
    counts.set_axis_off()
    for j, pct in enumerate(pooled):
        bars.text(pct+.55, j, f"{pct:.2f}", ha="left", va="center", fontsize=6.5)
        counts.text(.51, j, f"{lost[:, j].sum():,} / {frames[:, j].sum():,}",
                    ha="center", va="center", fontsize=6.5)
    rows = np.column_stack([np.zeros(4), np.arange(4)])
    for ax in (bars, counts):
        np.testing.assert_allclose(heat.transData.transform(rows)[:, 1],
                                   ax.transData.transform(rows)[:, 1])


def tradeoff_panels(fig, values, colors):
    diameter = 2.8
    for idx, (_, title, limits, ticks, decimals) in enumerate(METRICS):
        x = 14.5 + 59.3 * idx
        label(fig, x - 12.3, 46.6, LETTERS[idx + 1], LETTER_PT, "left", "bold")
        ax = axes(fig, x, 47.5, 48.5, 46)
        ax.set_ylim(*limits)
        ax.set_yticks(ticks)
        ax.set_ylabel(title)
        y = values[:, :, idx]
        xpos = pf.paired(ax, y, MODES, [colors[m] for m in MODES], diameter=diameter, hollow=HOLLOW)
        # A point may move on the category axis only. Verify the actual paired paths.
        for i, path in enumerate(ax.lines[:len(y)]):
            np.testing.assert_allclose(path.get_xydata(), np.column_stack([xpos[i], y[i]]))
        for j, v in enumerate(y.T):
            p = ax.transData.transform(np.column_stack([xpos[:, j], v]))
            dist = np.linalg.norm(p[:, None] - p[None, :], axis=2)
            if dist[np.triu_indices(len(y), 1)].min() * 72 / fig.dpi < diameter + .3:
                raise ValueError(f"Points overlap in {title}, {MODES[j]}")
            label(fig, x + 48.5 * (j+.5)/4, 102, f"{v.mean():.{decimals}f}", 6.5,
                  color=pf.SUMMARY)
        label(fig, x-1.6, 102, "Mean", 6.5, "right", color=pf.SUMMARY)
        fig.add_artist(Line2D([x/W, (x+48.5)/W], [1-99.4/H]*2,
                               transform=fig.transFigure, lw=.35, color="#c2c4c7"))

    # Shared key. Use the actual errorbar container to match caps and line widths.
    pair = Line2D([], [], color="#D4D6D8", lw=.55, marker="o",
                  ms=diameter, mfc="white" if HOLLOW else colors["Adaptive"],
                  mec=colors["Adaptive"], mew=.58 if HOLLOW else .32)
    fig.legend([pair, ax.containers[0]], ["Same camera across modes (n = 16)", "Mean ± SD"],
               loc="center", bbox_to_anchor=(.5, 1-108.5/H), ncol=2,
               borderaxespad=0, columnspacing=2.5, handlelength=2.7,
               handler_map={Line2D: HandlerLine2D(numpoints=2),
                            ErrorbarContainer: HandlerErrorbar(yerr_size=.78, numpoints=1)})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=HERE / "data" / "camera.csv")
    p.add_argument("--output-dir", type=Path, default=Path("out"))
    args = p.parse_args()
    ids, frames, lost, values = read_camera(args.input)
    pooled = 100 * lost.sum(axis=0) / frames.sum(axis=0)
    colors = dict(zip(MODES, COLORS))
    with plt.style.context(STYLE):
        fig = plt.figure(figsize=(W * pf.MM, H * pf.MM), dpi=150)
        loss_panel(fig, ids, frames, lost, pooled, colors)
        tradeoff_panels(fig, values, colors)
        pf.save(fig, args.output_dir / "camera-panel")
        plt.close(fig)


if __name__ == "__main__":
    main()
