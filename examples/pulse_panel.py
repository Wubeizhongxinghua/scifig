"""Synthetic electrical pulses, viewed on the clock and relative to a trigger.

Sixty-four independent trials are sampled on the integer millisecond grid.
The trigger is recorded separately from the output; no peak picking, amplitude
normalization, interpolation or circular shifting is used. A fixed margin on
both sides of the record keeps every aligned window fully observed.
"""
import argparse
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

PRINT_STYLE = pf.STYLE
CLOCK, EVENT = "#346681", "#AF4835"
SCALE = LinearSegmentedColormap.from_list(
    "voltage", ["#203365", "#357590", "#B9DADD", "#F7F6EF", "#F4CD96", "#D86B43", "#7D2439"])

PLAN = json.loads((ROOT / "assets/plans/pulse.json").read_text(encoding="utf8"))
W, H = PLAN["page_mm"]
ROWS = [3, 14, 25, 38, 49, 60]
GRAY = "#626E7A"


def simulate():
    rng = np.random.default_rng(761904)
    count = 64
    delay = np.sort(rng.integers(-19, 20, count))
    time = np.arange(-35, 46)
    full = np.arange(-60, 71)
    age = full[None, :] - delay[:, None] - rng.normal(0, .8, (count, 1))
    peak = rng.uniform(.83, 1.18, (count, 1))
    signal = peak * (np.exp(-.5*((age-3)/2.8)**2) - .69*np.exp(-.5*((age-11)/4.1)**2))
    signal += rng.normal(0, .040, signal.shape)
    idx = time - full[0]
    return time, delay, signal[:, idx], signal[np.arange(count)[:, None], idx + delay[:, None]]


def axes(fig, x, y, width, height):
    return fig.add_axes((x/W, 1-(y+height)/H, width/W, height/H))


def header(fig, k, title):
    x, y = PLAN["panels"][k]["box_mm"][:2]
    fig.text((x+1)/W, 1-(y+4)/H, PLAN["panels"][k]["id"], weight="bold",
             size=10, va="center")
    fig.text((x+7)/W, 1-(y+4)/H, title, weight="bold", size=7, va="center")


def heat(fig, x, t, data):
    ax = axes(fig, x, 12, 56, 53)
    image = ax.imshow(data, aspect="auto", cmap=SCALE, interpolation="nearest", vmin=-1.2, vmax=1.2,
                      extent=(t[0]-.5, t[-1]+.5, len(data)+.5, .5))
    ax.set_yticks([1, 16, 32, 48, 64])
    ax.set_ylabel("Trial rank", size=7)
    ax.tick_params(axis="both", length=2, width=.50, labelsize=6)
    ax.set_xticks([-30, -15, 0, 15, 30, 45])
    ax.tick_params(labelbottom=False)
    for row in ROWS:
        ax.plot(t[-1]+1.8, row+1, marker="<", color=GRAY, ms=2.6, clip_on=False)
    return image


def average(fig, x, t, data, label, color):
    ax = axes(fig, x, 79, 56, 24.5)
    ax.axvline(0, lw=.65, color=GRAY, ls=(0, (2.2, 2.4)))
    ax.axhline(0, lw=.45, color="#BDC5C9")
    mean = data.mean(axis=0)
    se = data.std(axis=0, ddof=1)/np.sqrt(len(data))
    ax.fill_between(t, mean-1.96*se, mean+1.96*se, color=color, alpha=.23, lw=0)
    ax.plot(t, mean, color=color, lw=1.25)
    ax.text(.985, .92, f"Peak {mean.max():.2f} mV", color=color, transform=ax.transAxes,
            size=6.4, weight="bold", ha="right", va="top")
    ax.set(xlim=(t[0]-.5, t[-1]+.5), ylim=(-.78, 1.12), xticks=[-30, -15, 0, 15, 30, 45],
           yticks=[-.5, 0, .5, 1])
    ax.set_xlabel(label+" (ms)", size=7)
    ax.set_ylabel("Voltage (mV)", size=7)
    ax.tick_params(length=2, labelsize=6)


def matched(fig, t, delays, clock, aligned):
    """Show where exactly the same samples move, keeping their amplitude scale."""
    ax = axes(fig, 143, 17, 37.7, 86.5)
    ax.set(xlim=(-35.5, 45.5), ylim=(-.9, 16.65), xticks=[-30, 0, 30], yticks=[])
    ax.set_xlabel("Time (ms)", size=7)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=2, labelsize=6)
    ax.axvline(0, color=GRAY, lw=.6, ls=(0, (2, 2.4)))
    for y, row in zip(np.arange(5, -1, -1)*2.9, ROWS):
        ax.axhline(y, lw=.4, color="#DCDFE4")
        for data, color, ls in [(clock, CLOCK, (0, (3, 1.3))), (aligned, EVENT, "-")]:
            ax.plot(t, y+.86*data[row], color=color, lw=.85, ls=ls)
        delta = int(delays[row])
        ax.text(-35, y+1.57, f"{row+1:02}", ha="left", va="center", size=6.4, color=GRAY)
        ax.annotate("", (0, y+1.57), (delta, y+1.57),
                    arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=.65, mutation_scale=5,
                                    shrinkA=0, shrinkB=0))
        ax.text(45, y+1.57, f"{-delta:+d} ms", ha="right", va="center", size=6, color=GRAY)
    for i, (color, label) in enumerate(((CLOCK, "Clock"), (EVENT, "Aligned"))):
        x = .02+.456*i
        ax.plot([x, x+.122], [1.055]*2, lw=1, ls="-" if i else "--", color=color,
                transform=ax.transAxes, clip_on=False)
        ax.text(x+.155, 1.055, label, va="center", color=color, size=6.4, transform=ax.transAxes)


def main(out):
    plt.style.use(PRINT_STYLE)
    t, delays, clock, aligned = simulate()
    assert max(abs(clock).max(), abs(aligned).max()) <= 1.2
    fig = plt.figure(figsize=(W/25.4, H/25.4))
    for i, title in enumerate(("Clock time", "Trigger time", "Mean on the clock",
                               "Mean after alignment", "Matched traces")):
        header(fig, i, title)
    im = heat(fig, 11.5, t, clock)
    heat(fig, 80.5, t, aligned)
    bar = fig.colorbar(im, cax=axes(fig, 111, 2.6, 25, 1.9), orientation="horizontal", ticks=[-1.2, 0, 1.2])
    bar.ax.tick_params(labelsize=5.5, length=1, pad=1)
    fig.text(109/W, 1-3.55/H, "mV", va="center", ha="right", fontsize=6.3)
    average(fig, 11.5, t, clock, "Clock time", CLOCK)
    average(fig, 80.5, t, aligned, "Time from trigger", EVENT)
    matched(fig, t, delays, clock, aligned)
    pf.save(fig, out/"pulse-panel")
    plt.close(fig)
    print("Peak of trial mean (mV)", *(round(float(d.mean(0).max()), 4) for d in (clock, aligned)))
    print("Offsets for selected traces (ms)", delays[ROWS])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("out"))
    main(parser.parse_args().output_dir)
