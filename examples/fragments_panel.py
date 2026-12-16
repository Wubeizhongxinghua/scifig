"""Descriptive comparison of simulated length histograms in 48 paired libraries."""
import csv

import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

from manuscript_plate import BLUE, TEAL, RED, BERRY, GRAY, INK, DIVERGING, render

BP = np.arange(91, 230, 2)  # Centers of [90,92), ... [228,230).
LIMITS = np.arange(130, 171, 10)


def simulate(seed=1872):
    rng = np.random.default_rng(seed)
    counts = np.empty((48, 2, len(BP)), int)
    for pair in counts:
        shift = rng.normal(0, 2.5)
        mix = rng.uniform(.12, .4)
        change = rng.normal(.105, .085)
        for j in range(2):
            weight = np.clip(mix+j*change, .06, .68)
            location = shift+rng.normal(0, 1.3)
            short = np.exp(-.5*((BP-134-location)/16)**2)/16
            long = np.exp(-.5*((BP-169-location)/12)**2)/12
            density = (weight*short+(1-weight)*long)*(1+.13*np.cos((BP-109)*np.pi/5))
            pair[j] = rng.multinomial(rng.integers(4000, 12501), density/density.sum())
    return counts


def summaries(counts):
    depth = counts.sum(axis=-1)
    p = 100*counts/depth[:, :, None]
    cdf = np.cumsum(p, axis=2)
    quantiles = np.stack([BP[(cdf >= q).argmax(axis=2)] for q in (10, 25, 50, 75, 90)], -1)
    change = p[:, 1]-p[:, 0]
    short = p[:, :, BP < 150].sum(axis=-1)
    gain = short[:, 1]-short[:, 0]
    parts = np.stack([change[:, (BP >= lo) & (BP < hi)].sum(1)
                      for lo, hi in ((90, 120), (120, 150), (150, 180), (180, 230))], axis=1)
    np.testing.assert_allclose(parts[:, :2].sum(1), gain)
    np.testing.assert_allclose(parts.sum(1), 0, atol=1e-10)
    return depth, p, quantiles[:, 1]-quantiles[:, 0], change, short, gain, parts


def draw(page, csv_path):
    counts = simulate()
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("pair", "bin_start_bp", "bin_end_exclusive_bp", "reference_n", "repeat_n"))
        for i, pair in enumerate(counts, 1):
            writer.writerows((i, b-1, b+1, *row) for b, row in zip(BP, pair.T))
    depth, p, dq, delta, short, gain, parts = summaries(counts)
    order = np.argsort(gain)[::-1]
    rows = np.arange(len(gain))
    length = dict(xlim=(90, 230), xticks=np.arange(90, 231, 20), xlabel="Fragment length (bp)")
    a = page.panel("A", "Length distribution", left=13)
    for j, (label, color) in enumerate(zip(("Reference", "Repeat"), (BLUE, RED))):
        mu, sd = p[:, j].mean(0), p[:, j].std(0, ddof=1)
        a.fill_between(BP, np.maximum(0, mu-sd), mu+sd, color=color, alpha=.17, lw=0)
        a.plot(BP, mu, lw=1, color=color, ls="--" if j == 0 else "-", label=label)
    a.axvline(150, lw=.55, ls=":", color=INK)
    a.set(**length, ylabel="Fragments per bin (%)", ylim=(0, None))
    a.legend(loc="upper left", handlelength=2.3)
    b = page.panel("B", "Short fraction", left=11)
    b.plot([0, 1], short.T, color=GRAY, alpha=.32, lw=.48)
    for j, color in enumerate((BLUE, RED)):
        b.scatter(np.full(len(short), j), short[:, j], s=6, edgecolors=color,
                  facecolors="white", lw=.5, zorder=3)
        b.hlines(np.median(short[:, j]), j-.19, j+.19, colors=INK, lw=1.3, zorder=4)
    b.set(xticks=[0, 1], xticklabels=["Ref.", "Repeat"], xlim=(-.43, 1.43), ylabel="Below 150 bp (%)")
    c = page.panel("C", "Median shift", left=12)
    c.axvline(0, lw=.5, color=GRAY)
    c.axhline(0, lw=.5, color=GRAY)
    c.scatter(gain, dq[:, 2], s=11, facecolors="none", edgecolors=BERRY, lw=.75)
    c.set(xlabel="Δ short fraction (pp)", ylabel="Δ median (bp)")

    d = page.panel("D", "Paired change by length", left=13, top=10)
    lim = np.ceil(np.abs(delta).max()*2)/2
    im = d.imshow(delta[order], cmap=DIVERGING, interpolation="nearest", aspect="auto",
                  extent=(90, 230, 47.5, -.5), vmin=-lim, vmax=lim)
    d.axvline(150, lw=.55, ls=":", color=INK)
    labels = rows[::5]
    d.set(**length, yticks=labels, yticklabels=[f"P{k+1:02}" for k in order[labels]],
          ylabel="Pair, sorted by Δ short fraction")
    cb = page.fig.colorbar(im, cax=page.axes(58, 48.7, 34, 1.8), orientation="horizontal",
                           ticks=[-lim, 0, lim])
    cb.ax.tick_params(length=1.5, pad=1, labelsize=5.6)
    cb.outline.set_visible(False)
    page.label(54, 49.8, "Δ (pp)", ha="right")
    e = page.panel("E", "Short-bin balance", left=5, top=10)
    v, w = parts[order, :2].T
    e.barh(rows, v, height=.8, color=TEAL, lw=0)
    e.barh(rows, w, left=np.where(v*w > 0, v, 0), height=.8, color=RED, lw=0)
    e.vlines(gain[order], rows-.43, rows+.43, colors=INK, lw=.72)
    e.axvline(0, lw=.4, color=INK)
    e.set(xlabel="Change (pp)", ylim=(47.5, -.5), yticks=[])
    e.spines["left"].set_visible(False)
    e.legend(handles=[Patch(color=TEAL, label="90–119"), Patch(color=RED, label="120–149"),
                      Line2D([], [], marker="|", color=INK, ls="", mew=1.0, label="Net")],
             loc="lower center", bbox_to_anchor=(.5, 1.012), ncol=3, fontsize=5.5,
             handlelength=.9, columnspacing=.65, borderaxespad=0, borderpad=0)
    f = page.panel("F", "Library depth", left=5, top=10)
    refs, reps = depth[order].T / 1000
    f.hlines(rows, refs, reps, lw=.6, colors=GRAY, alpha=.6)
    for x, color, marker, name in zip((refs, reps), (BLUE, RED), ("o", "s"), ("Ref.", "Repeat")):
        f.plot(x, rows, marker=marker, color=color, mfc="white" if marker == "o" else color,
               ls="", ms=2.4, label=name)
    f.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=2, borderaxespad=0, borderpad=0)
    f.set(ylim=(47.5, -.5), xlabel="Fragments (thousands)", xticks=[4, 6, 8, 10, 12], yticks=[])
    f.spines["left"].set_visible(False)

    g = page.panel("G", "Length quantiles")
    g.axhline(0, color=GRAY, lw=.6, ls=":")
    g.errorbar(range(5), dq.mean(0), yerr=dq.std(0, ddof=1), color=BERRY,
               fmt="o-", mfc="white", capsize=2, lw=.9)
    g.set(xticks=range(5), xticklabels=["10", "25", "50", "75", "90"], xlim=(-.4, 4.4),
          xlabel="Percentile", ylabel="Δ length (bp)")
    h = page.panel("H", "Length limit")
    cumulative = delta.cumsum(1)
    mu = cumulative.mean(0)
    lower, upper = np.percentile(cumulative, [25, 75], axis=0)
    h.fill_between(BP+1, lower, upper, color=TEAL, lw=0, alpha=.22)
    h.axhline(0, lw=.5, color=GRAY)
    h.plot(BP+1, mu, color=TEAL, lw=1.15)
    h.axvline(150, ls=":", lw=.65, color=INK)
    h.plot(150, gain.mean(), "o", color=INK)
    h.set(xlabel="Upper limit (bp)", ylabel="Δ below limit (pp)", xticks=[100, 150, 200])
    i = page.panel("I", "Direction", left=10)
    positive = (cumulative[:, np.isin(BP+1, LIMITS)] > 0).sum(0)
    i.bar(range(5), positive, color=TEAL, lw=0, width=.66)
    i.set(ylim=(0, 48), yticks=[0, 12, 24, 36, 48], xticks=range(5), xticklabels=LIMITS,
          xlabel="Upper limit (bp)", ylabel="Pairs with gain")
    j = page.panel("J", "Mass balance", left=11, right=4)
    step = parts.mean(0)
    edges = np.r_[0., np.cumsum(step)]
    j.axhline(0, color=GRAY, lw=.5)
    j.bar(range(4), step, bottom=edges[:-1], color=[TEAL, RED, BLUE, BERRY], width=.72, lw=0)
    for k, value in enumerate(step):
        y = edges[k+1]
        if k < 3:
            j.plot([k+.36, k+.64], [y, y], lw=.6, color=INK)
        j.text(k, max(y, edges[k])+.35, f"{value:+.1f}", ha="center", va="bottom", fontsize=5.7)
    j.set(xticks=range(4), xticklabels=["90", "120", "150", "180"], xlabel="Bin start (bp)",
          ylabel="Cumulative Δ (pp)", ylim=(min(edges)-.7, max(edges)+2.5))
    print("Mean short fractions (%)", short.mean(0), "components (pp)", step,
          "increases at 130:10:170 bp", positive, "max gain pair", int(order[0]+1))


if __name__ == "__main__":
    render("fragments", draw)
