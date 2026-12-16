#!/usr/bin/env python3
"""Render diagnostics for two cohorts of synthetic predictions."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
INK = "#202d38"
GRID = "#e7ecef"
AXIS = "#9ba9b3"
BLUE = "#527ba0"
RUST = "#a95340"
WIDTH, HEIGHT = 7.2, 7.85
SCORE_LIMITS = (5, 95)
BINS = np.arange(SCORE_LIMITS[0], SCORE_LIMITS[1] + 1, 5)


def synthetic_cohorts():
    rng = np.random.default_rng(23)
    observed_a = rng.normal(54, 11.5, 72)
    observed_b = rng.normal(62, 12.0, 72)
    predicted_a = observed_a + rng.normal(0, 3.8, observed_a.size)
    predicted_b = observed_b - 2.5 - 0.27 * (observed_b - 54)
    predicted_b += rng.normal(0, 4.2, observed_b.size)
    return (
        ("Cohort A", BLUE, "o", "-", observed_a, predicted_a),
        ("Cohort B", RUST, "s", "--", observed_b, predicted_b),
    )


def diagnostic_figure():
    fig = plt.figure(figsize=(WIDTH, HEIGHT))

    def axes(left, bottom, width, height, **kwargs):
        return fig.add_axes([left / WIDTH, bottom / HEIGHT, width / WIDTH, height / HEIGHT], **kwargs)

    left, side = 0.82, 4.61
    main = axes(left, 2.16, side, side)
    top = axes(left, 6.88, side, 0.45, sharex=main)
    right = axes(5.55, 2.16, 0.92, side, sharey=main)
    residual = axes(left, 0.88, side, 1.08, sharex=main)

    fig.text(left / WIDTH, 7.48 / HEIGHT, "Cohort B underpredicts high scores",
             fontsize=15.4, weight="bold")
    fig.text(6.47 / WIDTH, 7.51 / HEIGHT, "Synthetic data", fontsize=10, ha="right")
    fig.text(left / WIDTH, 0.17 / HEIGHT,
             "Residual = predicted − observed.   MAE = mean absolute error.")

    ideal = Line2D([], [], color=INK, lw=1.1, ls="--", label="Ideal agreement")
    main.plot(SCORE_LIMITS, SCORE_LIMITS, color=INK, lw=1.1, ls="--")
    residual.axhline(0, color=INK, lw=1.0, ls=(0, (2, 3)), zorder=2)
    handles = []
    maximum_count = 0
    for index, (name, color, marker, linestyle, observed, predicted) in enumerate(synthetic_cohorts()):
        errors = predicted - observed
        face = color if index == 0 else "white"
        alpha = 0.80 if index == 0 else 0.94
        for axis, values in ((main, predicted), (residual, errors)):
            axis.scatter(
                observed, values, s=20, marker=marker, facecolors=face, edgecolors=color,
                linewidths=0.85, alpha=alpha, zorder=3,
            )
        if index == 1:
            extent = np.array([observed.min(), observed.max()])
            slope, intercept = np.polyfit(observed, errors, 1)
            residual.plot(extent, slope * extent + intercept, color=color, lw=1.75,
                          zorder=4, label="Cohort B linear fit")

        observed_counts = np.histogram(observed, bins=BINS)[0]
        predicted_counts = np.histogram(predicted, bins=BINS)[0]
        maximum_count = max(maximum_count, observed_counts.max(), predicted_counts.max())
        for axis, counts, orientation in (
            (top, observed_counts, "vertical"),
            (right, predicted_counts, "horizontal"),
        ):
            axis.stairs(counts, BINS, orientation=orientation, color=color, fill=True, alpha=0.09)
            axis.stairs(counts, BINS, orientation=orientation, color=color, lw=1.25, ls=linestyle)

        mae = np.mean(np.abs(errors))
        handles.append(Line2D(
            [], [], marker=marker, markerfacecolor=face, markeredgecolor=color,
            markersize=5.1, color=color, ls=linestyle, lw=1.2,
            label=f"{name}   n = {observed.size}   ·   MAE {mae:.1f}",
        ))

    main.legend(
        handles=[*handles, ideal], loc="upper left", bbox_to_anchor=(0.018, 0.98),
        fontsize=9.2, handlelength=2.1, handletextpad=0.5, labelspacing=0.60,
    )
    main.set(
        xlim=SCORE_LIMITS, ylim=SCORE_LIMITS,
        xticks=np.arange(20, 81, 20), yticks=np.arange(20, 81, 20),
        ylabel="Predicted score (a.u.)",
    )
    main.set_aspect("equal", adjustable="box")
    residual.set(
        xlim=SCORE_LIMITS, ylim=(-20, 20), yticks=(-15, 0, 15),
        xlabel="Observed score (a.u.)", ylabel="Residual (a.u.)",
    )
    residual.legend(loc="upper right", fontsize=8.3)
    main.tick_params(labelbottom=False)
    top.tick_params(axis="x", bottom=False, labelbottom=False)
    right.tick_params(axis="y", left=False, labelleft=False)
    count_limit = 5 * int(np.ceil(maximum_count / 5))
    top.set(ylim=(0, count_limit * 1.08), yticks=(0, count_limit))
    right.set(xlim=(0, count_limit * 1.08), xticks=(0, count_limit))
    top.set_ylabel("Count", fontsize=9)
    right.set_xlabel("Count", fontsize=9)
    top.tick_params(axis="y", labelsize=8)
    right.tick_params(axis="x", labelsize=8)
    for axis in (main, residual):
        axis.grid(color=GRID, linewidth=0.8)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    with plt.style.context([ROOT / "assets" / "scifig.mplstyle", {
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": 9.4,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.labelsize": 11,
        "axes.edgecolor": AXIS,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "savefig.bbox": "standard",
        "svg.hashsalt": "scifig-diagnostic-demo",
    }]):
        fig = diagnostic_figure()
        for extension, metadata in (("png", None), ("svg", {"Date": None}),
                                    ("pdf", {"CreationDate": None})):
            path = args.output_dir / f"demo-diagnostics.{extension}"
            fig.savefig(path, metadata=metadata)
            print(f"wrote {path}")
        plt.close(fig)


if __name__ == "__main__":
    main()
