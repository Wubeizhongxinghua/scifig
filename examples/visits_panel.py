"""How attendance changes an endpoint contrast in a synthetic follow-up study."""
import csv
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from manuscript_plate import BLUE, RED, TEAL, GOLD, GRAY, INK, render

SITES = ("East", "West")
COLORS = (BLUE, RED)
MARKS = ("o", "s")
WEEKS = np.arange(0, 17, 2)
N = 48


def simulate(seed=806):
    """Generate complete trajectories first, then mask selected visits."""
    rng = np.random.default_rng(seed)
    t = WEEKS/16
    latent = rng.normal(size=(2, N))
    baseline = 55 + 6*rng.normal(size=(2, N)) - 3*latent
    slopes = np.array([[11], [9]]) + 7.5*latent
    scores = (baseline[:, :, None] + slopes[:, :, None]*(1.6*t-.6*t*t)
              + rng.normal(0, 1.3, (2, N, len(t))))
    # Site-specific attendance depends on the latent trend, not a fitted estimate.
    risk = latent*np.array([[1], [-1]]) + rng.normal(0, .55, (2, N))
    last = np.where(risk > .52, rng.integers(1, 8, (2, N)), 8)
    ix = np.arange(len(t))
    seen = ((ix < last[:, :, None]) & (rng.random(scores.shape) > .13)) | (ix == last[:, :, None])
    seen[:, :, 0] = True
    return scores, seen


def profile(ax, series, ylim):
    for values, label, color, mk in zip(series, SITES, COLORS, MARKS):
        ax.plot(WEEKS, values, lw=1.15, marker=mk, ms=2.7, mfc="white", mew=.7,
                label=label, color=color)
    ax.set(xticks=WEEKS[::2], xlabel="Week", ylabel="Mean change (points)", ylim=ylim)
    ax.legend(loc="upper left", ncol=2, handlelength=1.5, borderpad=.15, columnspacing=.8)


def dots(ax, data, final, ylabel):
    """One dot per simulated participant, including unobserved endpoint values."""
    rng = np.random.default_rng(126)
    for site, (color, marker) in enumerate(zip(COLORS, MARKS)):
        for missed in (0, 1):
            v = data[site, final[site] != missed]
            center = 3*site + missed
            ax.scatter(center+rng.uniform(-.3, .3, len(v)), v, s=7, lw=.55, marker=marker,
                       edgecolor=color, facecolor="white" if missed else color, alpha=.8)
            ax.hlines(v.mean(), center-.37, center+.37, color=INK, lw=1.05)
    ax.set(xlim=(-.68, 4.68), xticks=[.5, 3.5], xticklabels=SITES, ylabel=ylabel)


def draw(page, csv_path):
    scores, seen = simulate()
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("site", "person", "week", "simulated_score", "observed_score"))
        for k, site in enumerate(SITES):
            for i in range(N):
                for t, week in enumerate(WEEKS):
                    y = scores[k, i, t]
                    writer.writerow((site, i+1, week, y, y if seen[k, i, t] else ""))
    change = scores-scores[:, :, :1]
    full = change.mean(axis=1)
    available = np.nanmean(np.where(seen, change, np.nan), axis=1)
    last = np.where(seen, WEEKS, 0).max(axis=2)
    final = seen[:, :, -1]
    order = np.lexsort((seen.sum(axis=2), last), axis=1)
    x = np.arange(2*N)
    def rank(v):
        return np.take_along_axis(v, order, axis=1).ravel()

    states = np.where(seen, np.arange(2)[:, None, None],
                      np.where(WEEKS < last[:, :, None], 2, 3))
    state_map = np.stack([rank(s) for s in states.transpose(2, 0, 1)])
    neutral = "#E3E7EB"
    a = page.panel("A", "Visit histories", top=9, left=12, bottom=8)
    a.pcolormesh(np.arange(2*N+1)-.5, np.arange(-1, 18, 2), state_map, vmin=0, vmax=3,
                 cmap=ListedColormap([*COLORS, GOLD, neutral]), edgecolors="white", lw=.25)
    a.hlines(rank(last)+.76, x-.48, x+.48, color=INK, lw=.85)
    a.axvline(N-.5, color="white", lw=1.4)
    a.set(ylim=(17, -1), yticks=WEEKS, ylabel="Week", xticks=[(N-1)/2, (3*N-1)/2],
          xticklabels=[f"{lab}   (n = {N})" for lab in SITES])
    a.tick_params(axis="x", length=0, pad=4)
    a.spines["bottom"].set_visible(False)
    a.legend(handles=[Patch(color=GOLD, label="Gap before return"),
                      Patch(color=neutral, label="No later visit"),
                      Line2D([], [], color=INK, label="Last visit")],
             loc="lower right", bbox_to_anchor=(1, 1.075), ncol=3, columnspacing=1.1,
             handlelength=1.2, borderpad=0, borderaxespad=0, fontsize=5.8)
    b = page.panel("B", "Attendance", top=9, left=10, bottom=8)
    for k, (color, marker) in enumerate(zip(COLORS, MARKS)):
        b.plot(seen[k].sum(axis=0), WEEKS, color=color, marker=marker, lw=1,
               ms=3, mfc="white", mew=.75, label=SITES[k])
    b.set(ylim=(17, -1), yticks=WEEKS, ylabel="Week", xlabel="Participants seen",
          xticks=[20, 28, 36, 44, 48], xlim=(min(18, seen.sum(axis=1).min()-2), N+2))
    b.legend(loc="upper left", borderpad=.2, handlelength=1.6)

    c = page.panel("C", "Week 16 change", left=12, top=7, bottom=6)
    c.axhline(0, color=GRAY, lw=.55)
    for site, color in enumerate(COLORS):
        for observed in (True, False):
            mask = (x//N == site) & (rank(final) == observed)
            y = rank(change[:, :, -1])[mask]
            c.vlines(x[mask], 0, y, color=color, lw=.55, alpha=.48)
            c.scatter(x[mask], y, edgecolors=color, lw=.6, s=7,
                      facecolors=color if observed else "white", zorder=3)
    c.axvline(N-.5, color=GRAY, lw=.6, ls=":")
    c.set(xlim=(-.5, 2*N-.5), ylabel="Points", xticks=[])
    c.spines["bottom"].set_visible(False)
    page.label(61, 85.5, "Participants in the same order as above", ha="center")
    c.legend(handles=[Line2D([], [], color=INK, ls="", marker="o", mfc=face, label=label)
                      for face, label in [(INK, "Seen"), ("white", "Absent")]],
             loc="lower right", bbox_to_anchor=(1, 1.07), ncol=2, borderaxespad=0,
             borderpad=0, handlelength=.9)
    d = page.panel("D", "Last visit", top=7, left=10, bottom=9)
    for site, color in enumerate(COLORS):
        d.bar(WEEKS[1:]+(site-.5)*.8, (last[site, :, None] == WEEKS[1:]).sum(0),
              width=.77, color=color, lw=0)
    d.set(xticks=WEEKS[1:], xlabel="Week", ylabel="Participants")

    both = np.stack((full, available))
    ylim = (np.floor(both.min())-1, np.ceil(both.max())+1)
    profile(page.panel("E", "Full simulation"), full, ylim)
    profile(page.panel("F", "Available visits"), available, ylim)
    g = page.panel("G", "West minus East", left=13)
    g.axhline(0, color=GRAY, lw=.6, ls=":")
    for values, label, color, ls in [(full, "Full", INK, "--"), (available, "Available", TEAL, "-")]:
        g.plot(WEEKS, values[1]-values[0], color=color, ls=ls, lw=1.15, label=label)
    g.set(xticks=WEEKS[::2], xlabel="Week", ylabel="Contrast (points)")
    g.legend(loc="upper left", handlelength=2, borderpad=.15)

    dots(page.panel("H", "Baseline score"), scores[:, :, 0], final, "Points")
    dots(page.panel("I", "Week 16 change by attendance"), change[:, :, -1], final, "Change (points)")
    page.label(54, 164, "Filled = seen at week 16      Open = absent      Bar = mean", ha="center")
    j = page.panel("J", "How attendance shifts the contrast", left=22, right=6)
    contrast = np.array([full[1, -1]-full[0, -1], available[1, -1]-full[0, -1],
                         available[1, -1]-available[0, -1]])
    j.axvline(0, color=GRAY, ls=":", lw=.55)
    for k, color in enumerate((RED, BLUE)):
        start, end = contrast[k:k+2]
        j.plot([start, start], [k, k+1], color=GRAY, lw=.65, ls="--")
        j.annotate("", (end, k+1), (start, k+1), arrowprops=dict(
            arrowstyle="-|>", lw=1.25, color=color, shrinkA=0, shrinkB=2, mutation_scale=6))
        j.text((start+end)/2, k+.77, f"{end-start:+.2f}", ha="center", va="bottom",
               fontsize=6.1, color=color)
    j.scatter(contrast, [0, 1, 2], s=10, color=INK, lw=0, zorder=3)
    j.set(ylim=(2.42, -.38), yticks=[0, 1, 2], yticklabels=["Full", "West only", "Both sites"],
          xlabel="West minus East (points)", xlim=(contrast.min()-1, contrast.max()+1))
    j.tick_params(axis="y", length=0)
    j.spines["left"].set_visible(False)
    print("Seen at week 16", final.sum(1), "means (full, available)", full[:, -1], available[:, -1],
          "contrasts", contrast, "participants with temporary gaps", (states == 2).any(-1).sum())
    for axis in (b, *page.fig.axes[4:7]):
        for line in axis.lines:
            if line.get_transform() == axis.transData:
                xdata, ydata = line.get_data()
                for values, limits in ((xdata, axis.get_xlim()), (ydata, axis.get_ylim())):
                    if min(values) < min(limits) or max(values) > max(limits):
                        raise ValueError(f"Clipped observations in {axis.get_ylabel()}")


if __name__ == "__main__":
    render("visits", draw)
