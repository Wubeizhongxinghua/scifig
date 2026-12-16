"""Simulated measurements. Render the ten frames in assets/panel-plan.json."""
import argparse
import json
from pathlib import Path

import camera_panel as camera
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from camera_panel import MODES, METRICS, HERE, label, axes, pf
from panel_plan import check
from reference_set import load

COLORS = ("#386F94", "#479789", "#C77B51", "#797D90")


def changes(fig, box, ids, values):
    """Two separate outward scales aligned on the same ordered camera IDs."""
    x, y, w, h = box
    delta = values[:, 0] - values[:, -1]  # Adaptive minus Raw
    order = np.argsort(delta[:, 0], kind="stable")
    gain, snr, energy = delta[order].T
    gain = -gain
    if min(gain.min(), energy.min(), snr.min()) < 0 or gain.max() > 2.1 or energy.max() > 3.2:
        raise ValueError("Retune the change directions, axis ranges and label space for these data.")
    rows = np.arange(len(ids))
    left, right = ("#386D8C", "#A45362")
    label(fig, x+w/2, y+4.8, "Raw to Adaptive", 7.5)
    top, height = y+14, h-21
    label(fig, x+18.5, y+11, "RMSE reduction (μm)", 6.8)
    label(fig, x+39, y+11, "Camera", 6.5)
    label(fig, x+61, y+11, "Energy increase (mJ)", 6.8)
    label(fig, x+86, y+10, "SNR gain\n(dB)", 6.5)
    for a, b, data, end, ticks, ink, marker, reverse in [
        (3, 34, gain, 2.65, [0, .5, 1, 1.5, 2], left, "o", True),
        (44, 79, energy, 4.1, [0, 1, 2, 3], right, "D", False)
    ]:
        ax = axes(fig, x+a, top, b-a, height)
        ax.set(ylim=(len(ids)-.5, -.5), xlim=(end, 0) if reverse else (0, end),
               yticks=[], xticks=ticks, xticklabels=[f"{t:g}" for t in ticks])
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.tick_params(axis="x", labelsize=6, length=2)
        ax.axvline(0, lw=.5, color=pf.SUMMARY, clip_on=False)
        expected = top + height*(rows+.5)/len(ids)
        centers = ax.transData.transform(np.column_stack((np.zeros_like(rows), rows)))[:, 1]
        np.testing.assert_allclose(centers, fig.bbox.height - expected*pf.MM*fig.dpi)
        ax.hlines(rows, 0, data, color=ink, lw=1.25)
        ax.plot(data, rows, marker, ms=3.3, color=ink, mew=0)
        for i, val in enumerate(data):
            ax.annotate(f"{val:.2f}", (val, i), xytext=(-3 if reverse else 3, 0),
                        textcoords="offset points", va="center", ha="right" if reverse else "left",
                        fontsize=6.1, color=ink)
    for i, k in enumerate(order):
        middle = top + height*(i+.5)/len(ids)
        label(fig, x+39, middle, ids[k], 6.5)
        label(fig, x+86, middle, f"{snr[i]:.1f}", 6.5, color=pf.SUMMARY)


def paired(fig, box, index):
    x, y, w, h = box
    _, title, limits, ticks, decimals = METRICS[index]
    ax = axes(fig, x+14, y+3, w-17, h-15)
    ax.set(ylim=limits, yticks=ticks, ylabel=title)
    return ax, decimals


def coverage(rmse, energy, budgets, limits):
    """Each recorded mode must meet both limits, then each camera counts once."""
    return np.array([[np.any((rmse <= x) & (energy <= y), axis=1).sum()
                      for x in limits] for y in budgets])


def detail(fig, panels, frames, lost, values):
    def small(index):
        x, y, w, h = panels[index]["box_mm"]
        return axes(fig, x+12, y+5, w-15, h-15)

    rmse, snr, energy = values.transpose(2, 0, 1)
    delta = snr[:, 0] - snr[:, -1]
    reduction = rmse[:, -1] - rmse[:, 0]
    ax = small(6)
    ax.scatter(reduction, delta, s=11, facecolors="white" if camera.HOLLOW else COLORS[0],
               edgecolors=COLORS[0], linewidths=.65)
    ax.set(xlim=(.6, 2.2), xticks=[1, 1.5, 2], ylim=(3, 9), yticks=[4, 6, 8],
           xlabel="RMSE drop (μm)", ylabel="SNR gain (dB)")
    ax.axvline(reduction.mean(), lw=.5, color="#93999F", ls=":", zorder=0)
    ax.axhline(delta.mean(), lw=.5, color="#93999F", ls=":", zorder=0)

    if np.any(lost >= frames):
        raise ValueError("Energy per retained frame requires at least one retained frame.")
    cost = 1000*energy/(frames-lost)
    ax = small(7)
    for j, color in enumerate(COLORS):
        samples = cost[:, j]
        q1, med, q3 = np.percentile(samples, [25, 50, 75])
        ax.vlines(j, samples.min(), samples.max(), lw=.7, color=color)
        ax.add_patch(Rectangle((j-.29, q1), .58, q3-q1, ec=color, fc="white", lw=.8))
        ax.add_patch(Rectangle((j-.29, q1), .58, q3-q1, ec="none", fc=color, alpha=.28))
        ax.hlines(med, j-.29, j+.29, color=pf.INK, lw=1)
    short = ["Ad.", "Fix.", "Med.", "Raw"]
    ax.set(xlim=(-.55, 3.55), xticks=range(4), xticklabels=short,
           ylabel="μJ / retained frame", ylim=(15, 102), yticks=[20, 40, 60, 80, 100])
    ax.tick_params(axis="x", labelsize=5.8)

    # The measured threshold is inclusive. Keep the highest loss on the axis.
    ax = small(8)
    for j, color in enumerate(COLORS):
        rate = np.sort(100*lost[:, j]/frames[:, j])
        ax.step(np.r_[0, rate, 50], np.r_[0, np.arange(1, len(rate)+1), len(rate)],
                where="post", color=color, lw=1.1, ls=["-", "--", "-.", ":"][j])
    ax.set(xlim=(-1, 50), ylim=(0, 17), xticks=[0, 10, 20, 30, 40, 50],
           yticks=[0, 4, 8, 12, 16], xlabel="Loss limit (%)", ylabel="Cameras within limit")
    ax.tick_params(labelsize=5.7)
    ax.legend(short, frameon=False, fontsize=5.7, loc="lower right", handlelength=2.3,
              borderpad=.05, labelspacing=.22, handletextpad=.5)

    ax = small(9)
    budgets, limits = np.arange(3, 8), np.arange(1.5, 4.1, .5)
    counts = coverage(rmse, energy, budgets, limits)
    cmap = LinearSegmentedColormap.from_list("coverage", ["#F2F6F8", COLORS[1], COLORS[0]])
    for i, j in np.ndindex(counts.shape):
        value = counts[i, j]
        face = cmap(value/len(rmse))
        ax.add_patch(Rectangle((j-.5, i-.5), 1, 1, fc=face, ec="white", lw=.4))
        ax.text(j, i, str(value), ha="center", va="center", color=pf.cell_ink(face), fontsize=6)
    lower = np.sum(counts < len(rmse)/2, axis=0)
    ax.stairs(lower-.5, np.arange(len(limits)+1)-.5, baseline=None, color=pf.INK, lw=1.1,
              clip_on=False)
    ax.set(xlim=(-.5, len(limits)-.5), ylim=(-.5, len(budgets)-.5),
           xticks=np.arange(len(limits)), xticklabels=[f"{v:g}" for v in limits],
           yticks=np.arange(len(budgets)), yticklabels=budgets,
           xlabel="RMSE limit (μm)", ylabel="Energy limit (mJ)")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=2, labelsize=5.8)


def draw(fig, plan, ids, frames, lost, values):
    panels = plan["panels"]
    boxes = [p["box_mm"] for p in panels]
    if boxes[:2] != [[0, 0, 125, 45], [125, 0, 59, 45]] or plan["page_mm"][0] != 184:
        raise ValueError("The shared camera.loss_panel expects a 184 mm top row.")
    pooled = 100 * lost.sum(axis=0) / frames.sum(axis=0)
    camera.loss_panel(fig, ids, frames, lost, pooled, dict(zip(MODES, COLORS)))
    for p in panels[1:]:
        x, y, _, _ = p["box_mm"]
        label(fig, x+1.8, y+4.8, p["id"], camera.LETTER_PT, "left", "bold")
    changes(fig, boxes[5], ids, values)
    for index, box in enumerate(boxes[2:5]):
        x, y, w, h = box
        ax, decimals = paired(fig, box, index)
        data = values[:, :, index]
        xpos = pf.paired(ax, data, MODES, COLORS, diameter=2.0, hollow=camera.HOLLOW)
        ax.tick_params(axis="x", labelsize=5.85)
        for i, path in enumerate(ax.lines[:len(ids)]):
            np.testing.assert_allclose(path.get_xydata(), np.column_stack([xpos[i], data[i]]))
        label(fig, x+12, y+h-3.8, "Mean", 6.5, "right", color=pf.SUMMARY)
        for j, mean in enumerate(data.mean(axis=0)):
            label(fig, x+14+(w-17)*(j+.5)/4, y+h-3.8, f"{mean:.{decimals}f}", 6.5,
                  color=pf.SUMMARY)
        ax.add_line(Line2D([0, 1], [-.195, -.195], transform=ax.transAxes,
                           lw=.4, color="#BFC3C6", clip_on=False))
    detail(fig, panels, frames, lost, values)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output-dir", type=Path, default=Path("out"))
    cli.add_argument("--input", type=Path, default=HERE / "data/camera.csv")
    args = cli.parse_args()
    plan = json.loads((HERE.parent / "assets/panel-plan.json").read_text(encoding="utf-8"))
    check(plan, load())
    with plt.style.context(camera.STYLE):
        fig = plt.figure(figsize=np.array(plan["page_mm"])*pf.MM, dpi=150)
        draw(fig, plan, *camera.read_camera(args.input))
        pf.save(fig, args.output_dir / "reference-panel")
        plt.close(fig)


if __name__ == "__main__":
    main()
