"""Protocol schematic for the simulated pulse assay."""

from matplotlib.patches import Polygon

INK = "#202a32"
PULSE = "#a94832"
SHAM = "#306b79"
SECONDARY = "#4d5b63"
LINE = "#c9d3d6"
WHITE = "#ffffff"


def draw_protocol(ax, counts):
    """Show a shared baseline, two conditions and the observed readout times."""
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()

    for x, label in [
        (0.012, "Pre-exposure baseline"),
        (0.281, "Treatment groups"),
        (0.557, "Shared readouts"),
    ]:
        ax.text(x, 0.845, label, color=INK, fontsize=6.8, fontweight="bold", va="center")

    total = sum(counts[group] for group in ("Sham", "Pulse"))
    columns = (total + 3) // 4
    specimens = [divmod(i, columns) for i in range(total)]
    ax.scatter(
        [0.015 + 0.078 * col / max(1, columns - 1) for row, col in specimens],
        [0.620 - 0.084 * row for row, col in specimens],
        s=7,
        facecolors=WHITE,
        edgecolors=SECONDARY,
        linewidths=0.52,
    )
    ax.text(0.111, 0.565, f"{total} specimens", va="center", fontsize=6.4, color=INK)
    ax.text(0.111, 0.389, "0 min", va="center", fontsize=5.8, color=SECONDARY)

    sham_y, pulse_y, fork_x = 0.655, 0.304, 0.235
    branch_color = "#93a1a7"
    ax.plot(
        [0.203, fork_x, fork_x, 0.264],
        [0.479, 0.479, sham_y, sham_y],
        color=branch_color, lw=0.68, solid_capstyle="round",
    )
    ax.plot(
        [fork_x, fork_x, 0.264], [0.479, pulse_y, pulse_y],
        color=branch_color, lw=0.68, solid_capstyle="round",
    )
    for group, y, color in [("Sham", sham_y, SHAM), ("Pulse", pulse_y, PULSE)]:
        ax.text(0.281, y, group, fontsize=6.7, weight="bold", va="center", color=color)
        ax.text(0.330, y, f"n = {counts[group]}", fontsize=5.8, va="center", color=SECONDARY)

    times = (0, 20, 40, 60, 90, 120)
    start, end = 0.443, 0.978
    positions = [start + (end - start) * minute / times[-1] for minute in times]
    pulse_end = positions[1]
    for x, minute in zip(positions, times):
        ax.plot([x, x], [0.203, sham_y + 0.045], color=LINE, lw=0.55, zorder=0)
        ax.text(x, 0.107, str(minute), ha="center", va="center", fontsize=5.9, color=INK)
    ax.text(0.419, 0.107, "Time (min)", ha="right", va="center", fontsize=5.8, color=SECONDARY)

    rise = 0.487
    ax.add_patch(Polygon([(start, pulse_y), (start, rise), (pulse_end, rise), (pulse_end, pulse_y)],
                         closed=True, facecolor=PULSE, edgecolor="none", alpha=0.15))
    ax.text((start + pulse_end) / 2, 0.546, "Exposure", ha="center", va="center",
            fontsize=5.4, color=PULSE)

    ax.plot([start, end], [sham_y, sham_y], color=SHAM, lw=0.84)
    ax.plot([start, start, pulse_end, pulse_end, end], [pulse_y, rise, rise, pulse_y, pulse_y],
            color=PULSE, lw=0.84)
    for y, color in [(sham_y, SHAM), (pulse_y, PULSE)]:
        ax.scatter(positions[1:], [y] * (len(times) - 1), s=10, color=color,
                   linewidths=0.45, edgecolors=WHITE, zorder=3)
