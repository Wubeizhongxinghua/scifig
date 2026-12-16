"""Draw ten linked views of the simulated transient absorption grid."""
import argparse
import csv
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "scripts"))
import paper_figure as pf

WIDTH, HEIGHT = 183, 170
STYLE = pf.STYLE
LIM = 4.5
HALF_WIDTH = 8
DELAYS = (.225, 1, 4)
CENTRES = (504, 572, 632)

BAND_COLORS = ("#225C92", "#B03240", "#007F73")
SLICE_COLORS = ("#242238", "#825097", "#A36713")
INK, RULE = "#231F20", "#7D8791"
RAMP = ["#18375E", "#2869A0", "#6AA5C8", "#B1D4E5", "#FAFAF8",
        "#F5C1A3", "#EC8465", "#C64146", "#881A32"]

BANDS = list(zip(CENTRES, BAND_COLORS, ("o", "s", "^")))
SLICES = list(zip(DELAYS, SLICE_COLORS, ("D", "v", "P")))
CMAP = LinearSegmentedColormap.from_list("signed_absorption", RAMP, N=513)


def load_grid(path):
    """Require one finite observation per cell on the simulator's physical grid."""
    with path.open(newline="", encoding="utf-8-sig") as source:
        rows = csv.DictReader(source)
        data = np.asarray([(float(r["delay_ps"]), float(r["wavelength_nm"]),
                            float(r["delta_mOD"])) for r in rows])
    if data.ndim != 2 or not np.isfinite(data).all():
        raise ValueError("Empty input or nonfinite value")
    t, it = np.unique(data[:, 0], return_inverse=True)
    w, iw = np.unique(data[:, 1], return_inverse=True)
    expected = np.r_[np.arange(-1000, 0, 100), np.arange(0, 1000, 25),
                     np.arange(1000, 4000, 75), np.arange(4000, 12001, 200)] / 1000
    if not np.array_equal(t, expected) or not np.array_equal(w, np.arange(420, 681, 4)):
        raise ValueError("Unexpected sampling grid for this simulation")
    if not np.all(np.bincount(it * len(w) + iw, minlength=len(t)*len(w)) == 1):
        raise ValueError("Expected one observation per delay and wavelength")
    z = np.empty((t.size, w.size))
    z[it, iw] = data[:, 2]
    if np.abs(z).max() > LIM:
        raise ValueError("The selected colour range would clip observations")
    means = {centre: z[:, np.abs(w-centre) <= HALF_WIDTH].mean(axis=1)
             for centre in CENTRES}
    return t, w, z, means


def peak_and_half(t, y):
    """Indices of the largest absolute response and first later sample at ≤50%."""
    peak = np.flatnonzero(t > 0)[np.argmax(np.abs(y[t > 0]))]
    after = np.flatnonzero((t > t[peak]) & (np.abs(y) <= .5 * abs(y[peak])))
    if not len(after) or not y[peak]:
        raise ValueError("A band lacks a measured peak or a following half-amplitude sample")
    return peak, after[0]


def crossover(t, means):
    """The measured bracket, without inferring a precise crossing between samples."""
    gap = means[632] - means[572]
    flips = np.flatnonzero((t[:-1] > 0) & (gap[:-1] <= 0) & (gap[1:] > 0))
    if len(flips) != 1 or not (1.3 <= t[flips[0]] < 2.5):
        raise ValueError("Expected one post-zero crossover in the plotted time window")
    k = flips[0]
    return gap, t[k], t[k + 1]


def integrate(x, values):
    """Signed trapezoidal integral along the last axis, including irregular steps."""
    return np.sum(.5 * (values[..., 1:] + values[..., :-1]) * np.diff(x), axis=-1)


def edges(x):
    """Place cell boundaries at midpoints and crop at the first and last sample."""
    return np.r_[x[0], (x[1:] + x[:-1]) / 2, x[-1]]


def axes(fig, left, top, right, bottom):
    """Coordinates use millimetres from the upper left of the page."""
    return fig.add_axes((left/WIDTH, 1-bottom/HEIGHT, (right-left)/WIDTH,
                         (bottom-top)/HEIGHT))


def text(fig, x, y, label, **kwargs):
    fig.text(x/WIDTH, 1-y/HEIGHT, label, va="center", **kwargs)


def symbol(color, marker, size=2.8):
    return dict(marker=marker, ms=size, mec=color, mew=.35,
                mfc=color, color=color)


def key(fig, x1, x2, y, entries, unit):
    artists = [Line2D([], [], **symbol(c, mk, 3.1), lw=.8, label=f"{v:g} {unit}")
               for v, c, mk in entries]
    fig.legend(handles=artists, loc="center", mode="expand", fontsize=6.2,
               bbox_to_anchor=(x1/WIDTH, 1-y/HEIGHT, (x2-x1)/WIDTH, 0),
               bbox_transform=fig.transFigure, ncol=len(entries),
               handlelength=1.45, handletextpad=.38, borderaxespad=0, borderpad=0)


def layout(fig):
    panels = []
    rows = [
        (3.8, 10, 46.5, ["Transient absorption", "Spectra"]),
        (59.2, 63.9, 86.5, ["Band means (±8 nm)", "Peak to half amplitude"]),
        (99, 103.4, 123.5, ["Initial rise", "632 nm − 572 nm", "Band trajectory"]),
        (136, 140.4, 160.5, ["Peak wavelength", "Spectral area", "Time integral (0–12 ps)"]),
    ]
    for head, top, bottom, titles in rows:
        frames = ([(2, 13.5, 106.5), (112, 123, 180)] if len(titles) == 2 else
                  [(2+61*j, 13.5+61*j, 58+61*j) for j in range(3)])
        for title, (left, start, end) in zip(titles, frames):
            letter = chr(ord("A") + len(panels))
            text(fig, left, head, letter, fontsize=10, weight="bold")
            text(fig, start, head, title, fontsize=7.2, weight="normal")
            panels.append(axes(fig, start, top, end, bottom))
    key(fig, 137.5, 180, 3.8, SLICES, "ps")
    key(fig, 50, 106.5, 59.2, BANDS, "nm")
    text(fig, 179.3, 59.2, "Elapsed time", fontsize=6.2, ha="right")
    return panels


def vector_map(ax, t, w, z):
    """Extend each tile underneath the next one to avoid PDF hairline seams."""
    tx, wy = edges(t), edges(w)
    x0, y0 = np.meshgrid(tx[:-1], wy[:-1])
    x1, y1 = np.meshgrid(tx[1:], wy[1:])
    box = ax.get_window_extent().transformed(ax.figure.dpi_scale_trans.inverted())
    x1[:, :-1] += .4 * np.ptp(t) / (72 * box.width)
    y1[:-1, :] += .4 * np.ptp(w) / (72 * box.height)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    vertices = np.stack([np.column_stack((x.ravel(), y.ravel()))
                         for x, y in corners], axis=1)
    tiles = PolyCollection(vertices, cmap=CMAP, norm=Normalize(-LIM, LIM),
                           edgecolors="none", linewidths=0, antialiased=False)
    tiles.set_array(z.T.ravel())
    ax.add_collection(tiles)
    return tiles


def map_profiles(a, b, c, t, w, z, means):
    fig = a.figure
    mesh = vector_map(a, t, w, z)
    cb = fig.colorbar(mesh, cax=axes(fig, 64.5, 1.8, 106.5, 4.1),
                      orientation="horizontal", ticks=[-4, -2, 0, 2, 4])
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=1.5, pad=.8, labelsize=6)
    text(fig, 62.5, 3.2, "ΔA (mOD)", ha="right", fontsize=6.8)
    for ax in (a, c):
        ax.set(xlim=(-1, 12), xticks=[-1, 0, 2, 4, 6, 8, 10, 12], xlabel="Delay (ps)")
        ax.axvline(0, ls=(0, (3, 2)), lw=.55, color=INK if ax is a else RULE)
    a.set(ylim=(420, 680), yticks=[420, 460, 500, 540, 580, 620, 660, 680],
          ylabel="Wavelength (nm)")
    a.spines[["top", "right"]].set_visible(True)
    a.spines[["top", "right"]].set_linewidth(.35)
    b.set(ylim=(420, 680), yticks=[420, *CENTRES, 680],
          xlim=(-LIM, LIM), xticks=[-4, -2, 0, 2, 4], xlabel="ΔA (mOD)")
    b.axvline(0, color=RULE, lw=.5)
    c.set(ylim=(-LIM, LIM), yticks=[-4, -2, 0, 2, 4], ylabel="ΔA (mOD)")
    c.axhline(0, color=RULE, lw=.5)
    for index, (centre, color, mk) in enumerate(BANDS):
        b.axhspan(centre-HALF_WIDTH, centre+HALF_WIDTH, fc=color, alpha=.11, ec="none")
        a.plot([1.014, 1.014], [centre-HALF_WIDTH, centre+HALF_WIDTH],
               transform=a.get_yaxis_transform(), color=color, clip_on=False, lw=1.5)
        marks = np.searchsorted(t, np.arange(.25 + .18*index, 11.9, .8))
        c.plot(t, means[centre], lw=.9, **symbol(color, mk, 2.55), markevery=marks)
    for i, (delay, color, mk) in enumerate(SLICES):
        a.plot(delay, 1.06, transform=a.get_xaxis_transform(), **symbol(color, mk, 3.6),
               clip_on=False)
        b.plot(z[t == delay][0], w, lw=.82, **symbol(color, mk, 2.55),
               markevery=np.flatnonzero(np.isin(w, [504, 556, 572, 596, 632, 648])),
               zorder=4-i)


def amplitude_tracks(d, e, t, means):
    """Each row has its own zero and unit peak. The shaded span ends at a sample."""
    d.set(xlim=(0, 12), xticks=np.arange(0, 13, 2), xlabel="Delay (ps)",
          ylim=(-.06, 3.08), yticks=[2.4, 1.4, .4], yticklabels=[f"{c} nm" for c in CENTRES])
    d.spines["left"].set_visible(False)
    d.tick_params(axis="y", length=0, pad=3)
    e.set(xlim=(-.1, .5), ylim=(-3, 109), ylabel="|ΔA| (% of peak)",
          yticks=[0, 25, 50, 75, 100], xlabel="Delay (ps)")
    e.set_xticks([-.1, 0, .1, .2, .3, .4, .5], labels=["−0.1", "0", "0.1", "0.2", "0.3", "0.4", "0.5"])
    e.axvline(0, ls=(0, (3, 2)), lw=.5, color=RULE)
    for j, (centre, color, mk) in enumerate(BANDS):
        y = means[centre]
        peak, half = peak_and_half(t, y)
        rel = abs(y / y[peak])
        base = 2.05-j
        heights = base + .76 * rel
        span = slice(peak, half+1)
        d.axhline(base, color=RULE, lw=.4, alpha=.6)
        d.fill_between(t[span], base, heights[span], color=color, lw=0, alpha=.23)
        d.plot(t, heights, color=color, lw=.7)
        d.plot(t[peak], heights[peak], **symbol(color, mk, 3.1))
        d.vlines(t[half], base, heights[half], color=color, lw=1)
        d.text(11.85, base+.74, f"{t[half]-t[peak]:g} ps", va="center",
               ha="right", fontsize=6.2)
        use = (t >= -.1) & (t <= .5)
        e.plot(t[use], 100*rel[use], color=color, lw=.85)
        e.plot(t[use], 100*rel[use], **symbol(color, mk, 2.3), markevery=(3+j, 5),
               ls="none", zorder=3)


def positive_bands(f, g, t, means):
    gap, lo, hi = crossover(t, means)
    use = (t >= 1.3) & (t <= 2.5)
    f.set(xlim=(1.27, 2.53), xticks=[1.3, 1.6, 1.9, 2.2, 2.5], xlabel="Delay (ps)",
          ylim=(-1.06, .59), yticks=[-1, -.5, 0, .5], ylabel="ΔA difference (mOD)")
    f.axhline(0, color=RULE, lw=.5)
    f.axvspan(lo, hi, fc=RULE, alpha=.17, ec="none")
    f.plot(t[use], gap[use], color=INK, lw=.75)
    for pos, color, mk in [(False, BAND_COLORS[1], "s"), (True, BAND_COLORS[2], "^")]:
        keep = use & ((gap > 0) == pos)
        f.plot(t[keep], gap[keep], ls="none", **symbol(color, mk, 2.65))
    f.text(1.32, .36, f"{lo:.3f}–{hi:.3f} ps", fontsize=6.1, va="center")
    # Each vertex is a simultaneous pair. Arrowheads follow actual consecutive points.
    x, y = means[572], means[632]
    g.set(xlim=(-.32, 4.5), ylim=(-.12, 1.47), xticks=[0, 1, 2, 3, 4],
          yticks=[0, .4, .8, 1.2], xlabel="572 nm band (mOD)", ylabel="632 nm band (mOD)")
    g.plot(x[t >= 0], y[t >= 0], color=RULE, lw=.8)
    for delay in [.025, .5, 1.375]:
        k = np.searchsorted(t, delay)
        g.annotate("", (x[k+1], y[k+1]), (x[k], y[k]),
                   arrowprops=dict(arrowstyle="-|>", color=INK, lw=.7, shrinkA=0,
                                   shrinkB=0, mutation_scale=7))
    for delay, color, mk in SLICES:
        k = np.searchsorted(t, delay)
        g.plot(x[k], y[k], **symbol(color, mk, 3.5))
    for delay, offset in [(0, (.14, .14)), (12, (.14, -.03))]:
        k = np.searchsorted(t, delay)
        g.plot(x[k], y[k], "o", color=INK, ms=2.2)
        g.text(x[k]+offset[0], y[k]+offset[1], f"{delay} ps", va="center", fontsize=6)


def spectral_summaries(h, i, j, t, w, z):
    peak_w = w[np.argmax(z[t > 0], axis=1)]
    h.set(xlim=(-.3, 12.3), xticks=np.arange(0, 13, 2), xlabel="Delay (ps)",
          ylim=(555, 655), yticks=[560, 580, 600, 620, 640], ylabel="Wavelength (nm)")
    for centre, color, _ in BANDS[1:]:
        h.axhspan(centre-HALF_WIDTH, centre+HALF_WIDTH, color=color, alpha=.12, lw=0)
    h.plot(t[t > 0], peak_w, "o", color=INK, ms=1.9, mew=0, alpha=.65)
    for delay, color, mk in SLICES:
        h.plot(delay, w[z[t == delay][0].argmax()], **symbol(color, mk, 3.8))
    i.set(xlim=(-1, 12), xticks=[-1, 0, 2, 4, 6, 8, 10, 12], xlabel="Delay (ps)",
          ylim=(-142, 253), yticks=[-100, 0, 100, 200], ylabel="Area (mOD·nm)")
    i.axvline(0, ls=(0, (3, 2)), lw=.5, color=RULE)
    i.axhline(0, color=RULE, lw=.5)
    for field, color in [(np.maximum(z, 0), CMAP(.83)), (np.minimum(z, 0), CMAP(.17))]:
        vals = integrate(w, field)
        i.fill_between(t, 0, vals, fc=color, alpha=.23, lw=0)
        i.plot(t, vals, color=color, lw=.68)
    i.plot(t, integrate(w, z), color=INK, lw=.88)
    i.text(5.7, 167, "Net", fontsize=6.2, va="center")
    i.plot([4, 5.35], [167, 167], color=INK, lw=.88)
    signed = integrate(t[t >= 0], z[t >= 0].T)
    j.set(xlim=(420, 680), xticks=[420, 480, 540, 600, 660], xlabel="Wavelength (nm)",
          ylim=(-19.5, 13.5), yticks=[-15, -10, -5, 0, 5, 10], ylabel="Integral (mOD·ps)")
    j.axhline(0, color=RULE, lw=.5)
    for mask, color in [(signed > 0, CMAP(.83)), (signed < 0, CMAP(.17))]:
        j.fill_between(w, 0, signed, where=mask, interpolate=True, lw=0, color=color, alpha=.25)
    j.plot(w, signed, color=INK, lw=.78)
    for centre, color, mk in BANDS:
        j.plot(centre, signed[w == centre][0], **symbol(color, mk, 3.2))


def make_figure(t, w, z, means):
    fig = plt.figure(figsize=(WIDTH*pf.MM, HEIGHT*pf.MM), dpi=150)
    a, b, c, d, e, f, g, h, i, j = layout(fig)
    map_profiles(a, b, c, t, w, z, means)
    amplitude_tracks(d, e, t, means)
    positive_bands(f, g, t, means)
    spectral_summaries(h, i, j, t, w, z)
    fig.canvas.draw()
    for values, ax, dim in [(t, c, 0), (w, b, 1)]:
        xy = np.zeros((len(values), 2))
        xy[:, dim] = values
        np.testing.assert_allclose(a.transData.transform(xy)[:, dim],
                                   ax.transData.transform(xy)[:, dim])
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=BASE / "data" / "spectrum.csv")
    parser.add_argument("--output-dir", type=Path, default=Path("out"))
    args = parser.parse_args()
    with plt.style.context(STYLE):
        fig = make_figure(*load_grid(args.input))
        pf.save(fig, args.output_dir / "spectrum-panel")
        plt.close(fig)


if __name__ == "__main__":
    main()
