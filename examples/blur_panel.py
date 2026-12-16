"""Simulate six seven-segment digits and test fixed and blur-matched templates.

Run from the repository root with python examples/blur_panel.py --out out.
"""
import argparse
import csv
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MplPath
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

STYLE = pf.STYLE
COLORS = ["#CC543C", "#6592B8", "#0A8877", "#914D9C", "#223E77", "#D7972C"]
INK, RULE, MUTED = "#231F20", "#BFC7D1", "#768594"
RAMP = ["#F3F6FB", "#AFCCE8", "#699FC9", "#2E6CA7", "#152E62"]
CMAP = LinearSegmentedColormap.from_list("calls", RAMP)

DIGITS = np.array([0, 3, 5, 6, 8, 9])
GLYPHS = ["abcdef", "abcdg", "acdfg", "acdefg", "abcdefg", "abcdfg"]
# Segment centres and half widths/heights in pixels, clockwise from the top.
SEGMENTS = [(0, -8, 4, 1), (4, -4, 1, 3.75), (4, 4, 1, 3.75), (0, 8, 4, 1),
            (-4, 4, 1, 3.75), (-4, -4, 1, 3.75), (0, 0, 4, 1)]
COUNT = 120
SIGMA = np.arange(0, 3.01, .25)
TWO = np.flatnonzero(SIGMA == 2).item()
WIDTH, HEIGHT = 183, 168


def displays(truth, dx, dy, bars):
    """Integrate the shifted luminous rectangles over 24 × 18 pixel cells."""
    y, x = np.mgrid[-12:12, -9:9] + .5
    ink = np.zeros((len(truth), 24, 18))
    for j, (x0, y0, w, h) in enumerate(SEGMENTS):
        on = np.array(["abcdefg"[j] in s for s in GLYPHS])[truth]
        strength = (on * bars[:, j])[:, None, None]
        sx = np.clip(w + .5 - abs(x - x0 - dx[:, None, None]), 0, 1)
        sy = np.clip(h + .5 - abs(y - y0 - dy[:, None, None]), 0, 1)
        ink = np.maximum(ink, sx * sy * strength)
    return ink


def simulate():
    rng = np.random.default_rng(12935)
    truth = np.repeat(np.arange(len(DIGITS)), COUNT)
    n = len(truth)
    dx, dy = rng.normal(0, .48, (2, n))
    bars = rng.uniform(.55, 1, (n, 7))
    images = displays(truth, dx, dy, bars)
    images = (images + rng.normal(0, .06, images.shape)).clip(0, 1)
    templates = displays(np.arange(6), np.zeros(6), np.zeros(6), np.ones((6, 7)))

    # Apply the same Gaussian transfer function to images and template copies.
    joined = np.concatenate([images, templates])
    pixels = np.fft.fft2(np.pad(joined, ((0, 0), (10, 10), (10, 10))))
    radius = np.fft.fftfreq(44)[:, None]**2 + np.fft.fftfreq(38)**2
    fixed, matched, middle, samples = [], [], [], []
    for s in SIGMA:
        filtered = np.fft.ifft2(pixels * np.exp(-2 * np.pi**2 * s*s * radius))
        data = filtered.real[:, 10:-10, 10:-10]
        middle.append(data[:n, 11:13, 6:12].mean(axis=(1, 2)))
        samples.append(data[:n:COUNT])
        matrix = data.reshape(n + 6, -1)
        matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)
        if s == 0:
            clean = matrix[n:]
        fixed.append(matrix[:n] @ clean.T)
        matched.append((matrix[:n] @ matrix[n:].T).argmax(axis=1))
    return dict(truth=truth, fixed=np.stack(fixed, axis=1), matched=np.stack(matched, axis=1),
                middle=np.stack(middle, axis=1), samples=np.array(samples), dx=dx, dy=dy,
                bars=bars)


def write_data(path, truth, fixed, matched, middle, dx, dy, bars, **_):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", "true_digit", "sigma_px", "x_shift_px", "y_shift_px",
                         *["gain_" + c for c in "abcdefg"], "centre_intensity",
                         *[f"cosine_{d}" for d in DIGITS], "fixed_call", "matched_call"])
        for i, label in enumerate(truth):
            for j, s in enumerate(SIGMA):
                writer.writerow([i+1, DIGITS[label], s, dx[i], dy[i], *bars[i], middle[i, j],
                                 *fixed[i, j], DIGITS[fixed[i, j].argmax()], DIGITS[matched[i, j]]])


def layout(fig):
    axes = []
    rows = [
        (3.5, 8, 37.5, [(2, 10, 53, "Simulated displays"), (58, 70, 116, "Top-k accuracy"),
                        (121, 133, 175, "Calls at σ = 2 px")]),
        (50, 54.5, 79, [(2, 10, 96, "First miss among clean hits"),
                         (104, 116, 180, "Images called 8")]),
        (92, 97, 117, [(2, 10, 96, "Calls for the same 120 fives"),
                        (104, 116, 180, "Scores for fives at σ = 2 px")]),
        (130, 135, 158.5, [(2, 13, 58, "Middle segment"), (63, 74, 119, "Template blur"),
                            (124, 135, 180, "Recall at σ = 2 px")]),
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


def sigma_axis(ax):
    ax.set(xlim=(-.08, 3.08), xticks=np.arange(0, 3.01, .5), xlabel="Blur σ (px)")


def curve(ax, y, color, marker, label, **kwargs):
    ax.plot(SIGMA, y, lw=.95, ms=2.7, mew=.65, marker=marker, color=color,
            mfc=color, label=label, **kwargs)


def overview(a, b, c, samples, truth, fixed, pred):
    # The first image of every class, with one intensity range for all 24 cells.
    montage = np.stack([np.hstack([np.pad(pic, ((0, 0), (2, 2))) for pic in group])
                        for group in samples[::4]])
    a.imshow(montage.reshape(96, -1), vmin=0, vmax=1, cmap="gray", interpolation="none")
    a.set(xticks=np.arange(6)*22+10.5, xticklabels=DIGITS,
          yticks=np.arange(4)*24+11.5, yticklabels=np.arange(4),
          xlabel="True digit", ylabel="Blur σ (px)")
    a.tick_params(length=0)
    a.spines[:].set_visible(False)

    best_two = np.argsort(fixed, axis=2)[:, :, -2:]
    top2 = np.any(best_two == truth[:, None, None], axis=2)
    for valid, color, marker, name in [(pred == truth[:, None], COLORS[4], "o", "Top 1"),
                                       (top2, COLORS[0], "^", "Top 2")]:
        curve(b, 100 * valid.mean(0), color, marker, name)
    b.set(ylim=(-2, 106), yticks=np.arange(0, 101, 25), ylabel="Correct (%)")
    b.legend(loc="lower left")
    sigma_axis(b)

    counts = np.bincount(truth*6 + pred[:, TWO], minlength=36).reshape(6, 6)
    np.testing.assert_array_equal(counts.sum(1), np.full(6, COUNT))
    c.pcolormesh(np.arange(7)-.5, np.arange(7)-.5, counts, cmap=CMAP,
                 vmin=0, vmax=COUNT, edgecolors="white", lw=.6)
    for (i, j), n in np.ndenumerate(counts):
        c.text(j, i, str(n), ha="center", va="center", fontsize=6.4,
               color=pf.cell_ink(CMAP(n/COUNT)) if n else MUTED)
    c.set(ylim=(5.5, -.5), xticks=np.arange(6), xticklabels=DIGITS,
          yticks=np.arange(6), yticklabels=DIGITS, xlabel="Predicted digit", ylabel="True digit")
    c.tick_params(length=0)
    c.spines[:].set_visible(False)


def first_misses(d, e, truth, pred):
    for i, color in enumerate(COLORS):
        keep = (truth == i) & (pred[:, 0] == i)
        base = 5-i
        never_missed = np.logical_and.accumulate(pred[keep] == i, axis=1).mean(0)
        losses = -np.diff(never_missed, prepend=1.)
        np.testing.assert_allclose(losses.sum() + never_missed[-1], 1)
        d.hlines(base, 0, 3, lw=.45, color=RULE)
        d.step(SIGMA, base + .53*never_missed, where="post", lw=.8, color=color)
        d.fill_between(SIGMA, base, base+.53*never_missed, step="post", color=color,
                       alpha=.14, lw=0)
        d.bar(SIGMA, -.53*losses, bottom=base, width=.14, color=color, lw=0)
        crossed = np.flatnonzero(never_missed <= .5)
        if len(crossed):
            j = crossed[0]
            d.plot(SIGMA[j], base+.53*never_missed[j], "D", color=INK, ms=2.8, mew=.25)
        d.text(3.25, base+.21, str(keep.sum()), va="center", ha="right", fontsize=6.1)
    d.set(ylim=(-.34, 5.75), yticks=np.arange(6)+.21, yticklabels=DIGITS[::-1],
          xlim=(-.08, 3.25), xticks=np.arange(0, 3.01, .5),
          xlabel="Blur σ (px)", ylabel="True digit")
    d.spines["left"].set_visible(False)
    d.tick_params(axis="y", length=0)
    d.plot([], [], "D", color=INK, ms=2.7, label="Half lost")
    d.plot([], [], lw=.9, color=INK, label="Intact")
    d.plot([], [], "|", color=INK, ms=4, mew=1.8, label="New loss")
    d.legend(loc="lower right", bbox_to_anchor=(.9, 1.115), ncol=3, borderaxespad=0,
             handlelength=1.05, fontsize=6)
    d.text(1, 1.18, "n", transform=d.transAxes, va="center", ha="right")

    total = np.zeros(len(SIGMA))
    for i in (4, 0, 2, 3, 5, 1):
        calls = (pred[truth == i] == 4).sum(axis=0)
        e.bar(SIGMA, calls, bottom=total, color=COLORS[i], label=str(DIGITS[i]),
              width=.197, lw=0)
        e.text(SIGMA[-1], total[-1]+calls[-1]/2, str(DIGITS[i]), color=pf.cell_ink(COLORS[i]),
               ha="center", va="center", fontsize=5.6, weight="bold")
        total += calls
    np.testing.assert_array_equal(total, (pred == 4).sum(axis=0))
    e.set(xlim=(-.16, 3.16), xticks=np.arange(0, 3.01, .5), xlabel="Blur σ (px)",
          ylabel="Images", ylim=(0, 730), yticks=np.arange(0, 721, 180))
    e.legend(loc="upper left", ncol=2, handlelength=.85, columnspacing=.9,
             title="True digit", title_fontsize=6.2, fontsize=6.1)


def alluvial(ax, pred):
    """Colour each transition by its source call. Heights count individuals."""
    indices = [6, 8, 9, 10, 12]
    subset = pred[:, indices]
    classes = [2, 3, 4, 5]
    assert np.isin(subset, classes).all()
    starts = []
    for x, col in enumerate(subset.T):
        total, offsets = 0, {}
        for label in classes:
            offsets[label] = total
            n = int((col == label).sum())
            if n:
                ax.add_patch(Rectangle((x-.065, total), .13, n, lw=0,
                                       facecolor=COLORS[label]))
            if n >= 17:
                ax.text(x, total+n/2, str(DIGITS[label]), color=pf.cell_ink(COLORS[label]),
                        ha="center", va="center", fontsize=5.5, weight="bold")
            total += n
        starts.append(offsets)
        assert total == COUNT
    for x in range(len(indices)-1):
        left, right = starts[x].copy(), starts[x+1].copy()
        for src in classes:
            for dst in classes:
                n = ((subset[:, x] == src) & (subset[:, x+1] == dst)).sum()
                if not n:
                    continue
                y, z = left[src], right[dst]
                p, q, mid = x+.065, x+.935, x+.5
                verts = [(p, y), (mid, y), (mid, z), (q, z), (q, z+n),
                         (mid, z+n), (mid, y+n), (p, y+n), (p, y)]
                path = MplPath(verts, [1, 4, 4, 4, 2, 4, 4, 4, 79])
                ax.add_patch(PathPatch(path, fc=COLORS[src], ec="none", alpha=.54))
                left[src] += n
                right[dst] += n
        for j in classes:
            assert left[j] - starts[x][j] == (subset[:, x] == j).sum()
            assert right[j] - starts[x+1][j] == (subset[:, x+1] == j).sum()
    ax.set(xlim=(-.12, 4.12), ylim=(0, COUNT), ylabel="Images", yticks=[0, 40, 80, 120],
           xticks=range(5), xticklabels=[f"{s:g}" for s in SIGMA[indices]],
           xlabel="Sampled blur σ (px)")
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    handles = [Rectangle((0, 0), 1, 1, fc=COLORS[i], lw=0, label=f"{DIGITS[i]}")
               for i in classes]
    ax.legend(handles=handles, ncol=4, loc="lower right", bbox_to_anchor=(1.03, 1.13),
              handlelength=1.2, borderaxespad=0)


def scores(g, matrix, calls):
    x, y = matrix[:, 3]-matrix[:, 2], matrix[:, 5]-matrix[:, 2]
    assert np.isin(calls, [2, 3, 5]).all()
    lo, hi = -.03, .03
    g.axhline(0, color=RULE, lw=.5)
    g.axvline(0, color=RULE, lw=.5)
    assert np.abs([x, y]).max() < hi
    for i, shape in zip((2, 3, 5), "os^"):
        mask = calls == i
        g.scatter(x[mask], y[mask], s=7, marker=shape, edgecolors=COLORS[i],
                  facecolors=COLORS[i], lw=.5, alpha=.88,
                  label=f"{DIGITS[i]}  ({mask.sum()})")
    g.set(xlim=(lo, hi), ylim=(lo, hi), xticks=[-.03, -.015, 0, .015, .03],
          yticks=[-.03, 0, .03], xlabel="Cosine score, 6 − 5", ylabel="Score, 9 − 5")
    g.legend(loc="upper right", fontsize=6, handletextpad=.28, handlelength=1)


def comparison(h, i, j, middle, truth, pred, matched):
    for k, symbol in [(0, "s"), (4, "o")]:
        values = middle[truth == k]
        lower, upper = np.percentile(values, [25, 75], axis=0)
        h.fill_between(SIGMA, lower, upper, color=COLORS[k], alpha=.16, lw=0)
        curve(h, np.median(values, axis=0), COLORS[k], symbol, f"Digit {DIGITS[k]}")
    h.set(ylabel="Intensity (a.u.)", ylim=(0, 1), yticks=np.arange(0, 1.1, .25))
    h.legend(loc="upper right", fontsize=6)
    sigma_axis(h)

    for labels, color, symbol, name in [(matched, COLORS[2], "^", "Matched"),
                                        (pred, COLORS[4], "o", "Clean")]:
        correct = labels == truth[:, None]
        curve(i, 100 * correct.mean(0), color, symbol, name)
        recall = correct[:, TWO].reshape(6, COUNT).mean(1)*100
        offset = .085 if labels is matched else -.085
        j.plot(np.arange(6)+offset, recall, ls="none", color=color, marker=symbol, ms=3.9,
               mfc=color, mew=.75, label=name, zorder=3)
    for k in range(6):
        pair = [100 * (labels[truth == k, TWO] == k).mean() for labels in (pred, matched)]
        j.plot([k-.085, k+.085], pair, color=RULE, lw=1.15)
    i.set(ylabel="Top 1 (%)", yticks=np.arange(0, 101, 25), ylim=(-2, 107))
    sigma_axis(i)
    i.legend(loc="lower left", fontsize=6)
    j.set(ylabel="Correct (%)", ylim=(-6, 108), yticks=np.arange(0, 101, 25),
          xlim=(-.42, 5.42), xticks=np.arange(6), xticklabels=DIGITS, xlabel="True digit")


def render(truth, fixed, matched, middle, samples, **_):
    pred = fixed.argmax(axis=2)
    np.testing.assert_array_equal(pred[:, 0], matched[:, 0])
    fig = plt.figure(figsize=(WIDTH*pf.MM, HEIGHT*pf.MM), dpi=150)
    a, b, c, d, e, f, g, h, i, j = layout(fig)
    overview(a, b, c, samples, truth, fixed, pred)
    first_misses(d, e, truth, pred)
    alluvial(f, pred[truth == 2])
    scores(g, fixed[truth == 2, TWO], pred[truth == 2, TWO])
    comparison(h, i, j, middle, truth, pred, matched)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out"))
    out = parser.parse_args().out
    out.mkdir(exist_ok=True, parents=True)
    data = simulate()
    write_data(out / "blur.csv", **data)
    with plt.style.context(STYLE):
        fig = render(**data)
        pf.save(fig, out / "blur-panel", dpi=350)
        plt.close(fig)


if __name__ == "__main__":
    main()
