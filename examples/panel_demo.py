"""Render a seven-panel simulated pulse assay at Nature double-column width."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.ticker import FuncFormatter

import numpy as np

from protocol_panel import PULSE, SHAM, draw_protocol

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "data" / "pulse-assay.csv"
TIMES = np.array([0, 20, 40, 60, 90, 120])
GROUPS = ("Pulse", "Sham")
RESAMPLES = 12_000
SEED = 31415

INK = "#202a32"
SECONDARY = "#4d5b63"
GRID = "#e3e9ea"
REFERENCE = "#8c9b9e"
GROUP_STYLE = {
    "Pulse": (PULSE, "o", "-"),
    "Sham": (SHAM, "s", "--"),
}
CHANGE_CMAP = LinearSegmentedColormap.from_list(
    "baseline change",
    [
        (0.00, "#154752"),
        (0.24, "#5e939b"),
        (0.50, "#f8f5ed"),
        (0.70, "#e5a17d"),
        (1.00, "#822812"),
    ],
    N=511,
)


def read_measurements(path):
    measurements = {group: {} for group in GROUPS}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            group = row["condition"]
            specimen = row["specimen"]
            minute = int(row["minute"])
            signal = float(row["signal_au"])
            trace = measurements[group].setdefault(specimen, {})
            if minute in trace or not np.isfinite(signal):
                raise ValueError(f"Invalid or duplicate reading for {group}/{specimen} at {minute} min")
            trace[minute] = signal

    readings = {}
    for group, traces in measurements.items():
        if len(traces) < 2 or any(set(trace) != set(TIMES) for trace in traces.values()):
            raise ValueError(f"{group} requires complete specimen trajectories")
        readings[group] = np.array([[traces[specimen][t] for t in TIMES] for specimen in sorted(traces)])
    return readings


def effect_summary(changes):
    rng = np.random.default_rng(SEED)
    resampled_means = {}
    means = {}
    for group, matrix in changes.items():
        indices = rng.integers(len(matrix), size=(RESAMPLES, len(matrix)))
        resampled_means[group] = matrix[indices].mean(axis=1)
        means[group] = matrix.mean(axis=0)
    estimate = means["Pulse"] - means["Sham"]
    interval = np.quantile(resampled_means["Pulse"] - resampled_means["Sham"], [0.025, 0.975], axis=0)
    return estimate, interval


def integrated_change(matrix):
    midpoint_height = 0.5 * (matrix[:, :-1] + matrix[:, 1:])
    return np.sum(midpoint_height * np.diff(TIMES), axis=1)


def heading(fig, x, y, letter, title):
    fig.text(x, y, letter, fontsize=8, weight="bold", va="top")
    fig.text(x + 0.024, y, title, fontsize=7, weight="bold", va="top")


def chart_axes(ax, *, grid=True):
    ax.spines[["left", "bottom"]].set_color(REFERENCE)
    ax.spines[["left", "bottom"]].set_linewidth(0.45)
    ax.tick_params(colors=SECONDARY, width=0.45, length=2, labelsize=5.8)
    if grid:
        ax.grid(axis="y", color=GRID, linewidth=0.5)


def draw_group_mean(ax, changes):
    chart_axes(ax)
    ax.axvspan(0, 20, color="#f6ede8", zorder=0)
    ax.axhline(0, color=REFERENCE, lw=0.55)
    for group, values in changes.items():
        color, marker, linestyle = GROUP_STYLE[group]
        ax.plot(TIMES, values.mean(axis=0), color=color, marker=marker, ms=3.3,
                mfc=color if group == "Pulse" else "white", mec=color, mew=0.65,
                lw=1.1, ls=linestyle, label=group, zorder=3)
    ax.legend(loc="upper right", ncol=2, handlelength=1.5, columnspacing=1.1,
              borderaxespad=0.25, fontsize=6)
    ax.set(ylim=(-0.12, 0.77), yticks=(0, 0.2, 0.4, 0.6),
           ylabel="Mean change (a.u.)")
    ax.tick_params(axis="x", bottom=False, labelbottom=False)


def draw_heatmap(fig, changes):
    left, width = 0.625, 0.344
    top, bottom, gap = 0.730, 0.407, 0.012
    row_height = (top - bottom - gap) / sum(map(len, changes.values()))
    half_cell = 10
    max_change = max(np.abs(matrix).max() for matrix in changes.values())
    limit = max(0.3, np.ceil(max_change / 0.3) * 0.3)
    norm = Normalize(-limit, limit)

    for group, matrix in changes.items():
        height = len(matrix) * row_height
        axis = fig.add_axes((left, top - height, width, height))
        order = np.argsort(-matrix[:, 1], kind="stable")
        for column, minute in enumerate(TIMES):
            axis.pcolormesh(
                [minute - half_cell, minute + half_cell],
                np.arange(len(matrix) + 1),
                matrix[order, column:column + 1],
                cmap=CHANGE_CMAP, norm=norm, edgecolors="white", linewidth=0.28,
            )
        axis.set(xlim=(-half_cell, TIMES[-1] + half_cell), ylim=(len(matrix), 0))
        axis.set_axis_off()
        if group == GROUPS[0]:
            for minute in TIMES:
                axis.text(minute, 1.045, str(minute), transform=axis.get_xaxis_transform(),
                          fontsize=5.8, ha="center", va="bottom", color=SECONDARY)
        fig.text(left - 0.014, top - height / 2 + 0.008, group, fontsize=6.5,
                 ha="right", va="center")
        fig.text(left - 0.014, top - height / 2 - 0.011, f"n = {len(matrix)}",
                 fontsize=5.5, color=SECONDARY, ha="right", va="center")
        top -= height + gap

    fig.text(left - 0.014, 0.750, "Time (min)", fontsize=5.7, ha="right", color=SECONDARY)
    key = fig.add_axes((left + 0.035, 0.368, width - 0.070, 0.010))
    colorbar = fig.colorbar(
        matplotlib.cm.ScalarMappable(norm=norm, cmap=CHANGE_CMAP),
        cax=key, orientation="horizontal", ticks=[-limit, 0, limit],
        format=FuncFormatter(lambda value, _: f"{value:.1f}".replace("-", "−") if value else "0"),
    )
    colorbar.outline.set_visible(False)
    colorbar.solids.set_rasterized(False)
    colorbar.ax.tick_params(length=1.8, width=0.4, pad=2, labelsize=5.8)
    colorbar.set_label("Change from baseline (a.u.)", size=6.1, labelpad=2)


def draw_contrast(ax, changes):
    chart_axes(ax)
    estimate, (lower, upper) = effect_summary(changes)
    ax.axhline(0, color=REFERENCE, lw=0.6, ls=(0, (2.5, 2.5)))
    ax.errorbar(TIMES[1:], estimate[1:], yerr=[estimate[1:] - lower[1:], upper[1:] - estimate[1:]],
                fmt="o", color=INK, ms=3, lw=0.8, capsize=2, zorder=3)
    for index in (1, len(TIMES) - 1):
        ax.annotate(f"{estimate[index]:+.2f}", (TIMES[index], upper[index]),
                    xytext=(0, 3), textcoords="offset points", ha="center",
                    fontsize=6, weight="bold", color=GROUP_STYLE["Pulse"][0])
    ax.set(xlim=(-5, 127), xticks=TIMES, ylim=(-0.08, 0.87), yticks=(0, 0.3, 0.6),
           ylabel="Pulse − Sham (a.u.)", xlabel="Time from baseline (min)")


def draw_raw_pair(ax, readings):
    chart_axes(ax)
    positions = []
    for lane, (group, matrix) in enumerate(readings.items()):
        color, marker, _ = GROUP_STYLE[group]
        x = np.array([0, 1]) + lane * 2.4
        positions.extend(x)
        jitter = np.linspace(-0.115, 0.115, len(matrix))[:, None]
        paired = matrix[:, [0, -1]]
        ax.plot((x + jitter).T, paired.T, color=color, lw=0.55, alpha=0.35)
        ax.scatter(x + jitter, paired, s=10, c=color if group == "Pulse" else "white",
                   marker=marker, edgecolor=color, linewidth=0.45, zorder=3)
        ax.text(x.mean(), 1.035, group, transform=ax.get_xaxis_transform(),
                fontsize=6.2, ha="center", va="bottom")
    ax.axvline(1.7, lw=0.55, color=GRID)
    ax.set(xlim=(-0.38, 3.78), ylim=(0.73, 1.42), yticks=(0.8, 1.0, 1.2, 1.4),
           ylabel="Signal (a.u.)", xlabel="Time from baseline (min)")
    ax.set_xticks(positions, ["0", "120", "0", "120"])


def draw_recovery(ax, changes):
    chart_axes(ax, grid=False)
    bounds = (-0.13, 0.91)
    ax.plot(bounds, bounds, color=REFERENCE, lw=0.6, ls=(0, (2.5, 2.5)))
    for group, matrix in changes.items():
        color, marker, _ = GROUP_STYLE[group]
        ax.scatter(matrix[:, 1], matrix[:, -1], s=12, marker=marker,
                   c=color if group == "Pulse" else "white",
                   edgecolor=color, linewidth=0.55, zorder=3)
    ax.set(xlim=bounds, ylim=bounds, xticks=(0, 0.4, 0.8), yticks=(0, 0.4, 0.8),
           xlabel="20-min change (a.u.)", ylabel="120-min change (a.u.)")
    ax.set_aspect("equal", adjustable="box")


def draw_integral(ax, changes):
    chart_axes(ax, grid=False)
    ax.spines["left"].set_visible(False)
    ax.axvline(0, color=REFERENCE, lw=0.55, ls=(0, (2.5, 2.5)))
    rng = np.random.default_rng(SEED)
    for lane, (group, matrix) in enumerate(changes.items()):
        color, marker, _ = GROUP_STYLE[group]
        values = integrated_change(matrix)
        offsets = rng.uniform(-0.20, 0.20, len(values))
        ax.scatter(values, lane + offsets, s=13, marker=marker,
                   c=color if group == "Pulse" else "white",
                   edgecolor=color, linewidth=0.55, zorder=3)
    ax.set(xlim=(-10, 65), ylim=(1.48, -0.48), xticks=(0, 20, 40, 60),
           xlabel="Integral of change (a.u.·min)")
    ax.set_yticks([0, 1], GROUPS)
    ax.tick_params(axis="y", length=0)


def make_figure(readings):
    changes = {group: matrix - matrix[:, :1] for group, matrix in readings.items()}
    fig = plt.figure(figsize=(183 / 25.4, 160 / 25.4))
    heading(fig, 0.032, 0.985, "a", "Simulated pulse assay")
    draw_protocol(fig.add_axes((0.035, 0.818, 0.939, 0.148)),
                  {group: len(matrix) for group, matrix in readings.items()})

    heading(fig, 0.032, 0.789, "b", "Group response")
    trend = fig.add_axes((0.100, 0.595, 0.396, 0.151))
    draw_group_mean(trend, changes)

    heading(fig, 0.538, 0.789, "c", "Individual responses")
    draw_heatmap(fig, changes)

    heading(fig, 0.032, 0.550, "d", "Difference in mean change")
    contrast = fig.add_axes((0.100, 0.355, 0.396, 0.150), sharex=trend)
    draw_contrast(contrast, changes)

    heading(fig, 0.032, 0.285, "e", "Paired endpoint readings")
    draw_raw_pair(fig.add_axes((0.100, 0.076, 0.255, 0.158)), readings)

    heading(fig, 0.387, 0.285, "f", "Early and late response")
    draw_recovery(fig.add_axes((0.468, 0.076, 0.166, 0.184)), changes)

    heading(fig, 0.686, 0.285, "g", "Integrated response")
    draw_integral(fig.add_axes((0.758, 0.076, 0.207, 0.180)), changes)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    plt.style.use(ROOT / "assets" / "scifig-print.mplstyle")
    plt.rcParams.update({
        "font.sans-serif": ["DejaVu Sans"],
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.labelsize": 6.4,
        "savefig.bbox": None,
        "svg.hashsalt": "scifig-pulse-assay",
    })
    fig = make_figure(read_measurements(DATA))
    options = {"png": {}, "svg": {"Date": None}, "pdf": {"CreationDate": None}}
    for extension, metadata in options.items():
        path = args.output_dir / f"demo-panel.{extension}"
        fig.savefig(path, dpi=300, metadata=metadata)
        print(f"wrote {path}")
    plt.close(fig)


if __name__ == "__main__":
    main()
