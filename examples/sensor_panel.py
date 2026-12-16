"""Compare concentration estimates in two independent simulated validation cohorts."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import paper_figure as pf

STYLE = pf.STYLE
COLORS = ("#45668D", "#B35778")

COHORTS = ("Internal", "External")
MARKERS = ("o", "s")
DASH = (0, (3.3, 2.4))
INK, RULE = "#202124", "#686D72"
WIDTH, HEIGHT = 183, 170  # mm, origin at top left
TICKS = np.arange(0, 101, 20)
MARGINS = np.arange(0, 101, 5)
BIN_LABELS = [f"{a}–{b}" for a, b in zip(TICKS, TICKS[1:])]
SEED, B, RADIUS = 20261212, 5000, 20
LIMIT = 5.0  # illustrative absolute error limit in mg/L


def load_csv(path):
    groups = {name: [] for name in COHORTS}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            key, cohort = row["sample"].strip(), row["cohort"]
            if not key or key in seen or cohort not in groups:
                raise ValueError("Expected distinct sample IDs and Internal or External cohorts.")
            seen.add(key)
            x, y = (float(row[k]) for k in ("reference_mg_L", "estimated_mg_L"))
            if not (0 <= x <= 100 and 0 <= y <= 100 and -16 < y - x < 11):
                raise ValueError("Missing or out-of-range data. Review the figure limits.")
            groups[cohort].append((key, x, y))
    if any(len(rows) < 10 for rows in groups.values()):
        raise ValueError("The example needs at least ten samples in each cohort.")
    return groups


def summaries(rows, rng):
    """Resample whole observations within a cohort and fit local linear signed error."""
    keys, x, y = map(np.asarray, zip(*rows))
    n, e = len(x), y - x
    grid = np.linspace(*np.quantile(x, [.02, .98]), 161)
    d = x[:, None] - grid
    weights = (1 - np.minimum(1., np.abs(d) / RADIUS)**3)**3
    counts = rng.multinomial(n, np.full(n, 1 / n), size=B)
    counts = np.vstack((np.ones(n), counts))
    w1 = weights * d
    a, b, c, u, v = np.split(counts @ np.hstack(
        (weights, w1, w1 * d, weights * e[:, None], w1 * e[:, None])), 5, axis=1)
    det = a * c - b * b
    if np.min(det) <= 0:
        raise ValueError("Not enough distinct reference values to fit each local window.")
    trend = (c * u - b * v) / det
    low, high = np.quantile(trend[1:], [.025, .975], axis=0)
    if low.min() <= -16 or high.max() >= 11:
        raise ValueError("A confidence band would be cropped. Review signed error limits.")
    # Rows are the original data, then B resamples. Columns are bias, MAE and RMSE.
    metrics = counts @ np.column_stack((e, np.abs(e), e**2)) / n
    metrics[:, 2] = np.sqrt(metrics[:, 2])
    idx = np.searchsorted(TICKS[1:-1], x, side="right")
    bins = [e[idx == i] for i in range(len(BIN_LABELS))]
    if any(not len(z) for z in bins) or not e.any():
        raise ValueError("The example needs data in all five bins and nonzero total error.")
    sse = np.array([z @ z for z in bins])
    shares = np.array([[len(z) / n for z in bins], sse / (e @ e)]) * 100
    assert np.allclose(shares.sum(axis=1), 100)
    print(f"n={n}, bias, MAE, RMSE={metrics[0]}, n by bin={[len(z) for z in bins]}, "
          f"shares at ≥60 mg/L (%)={shares[:, 3:].sum(axis=1)}")
    return dict(keys=keys, x=x, y=y, e=e, grid=grid, fit=trend[0], low=low, high=high,
                metrics=metrics, bins=bins, shares=shares)


def axis(fig, x, y, w, h, **kwargs):
    ax = fig.add_axes([x/WIDTH, 1-(y+h)/HEIGHT, w/WIDTH, h/HEIGHT], **kwargs)
    ax.tick_params(labelsize=6, length=2.3, pad=1.8)
    return ax


def label(fig, x, y, text, **kwargs):
    fig.text(x/WIDTH, 1-y/HEIGHT, text, va="center", **kwargs)


def tint(color, strength):
    return 1 - (1 - np.array(to_rgb(color))) * strength


def marker(i):
    return dict(marker=MARKERS[i], markersize=3.1, markeredgecolor=COLORS[i],
                markerfacecolor=COLORS[i], markeredgewidth=.65)


def agreement(fig, s, i):
    """Marginal frequencies and individual errors share the agreement axes."""
    x, y = s["x"], s["y"]
    color, left, side = COLORS[i], 11.4 + 61*i, 41
    main = axis(fig, left, 14.5, side, side)
    top = axis(fig, left, 6.5, side, 7, sharex=main)
    right = axis(fig, left+side+1, 14.5, 6.7, side, sharey=main)
    residual = axis(fig, left, 58.3, side, 19.5, sharex=main)
    label(fig, left+side/2, 3.3, f"{COHORTS[i]} validation (n = {len(x)})",
          ha="center", fontsize=7.4, weight="bold")
    main.set(xlim=(0, 100), ylim=(0, 100), xticks=TICKS, yticks=TICKS,
             ylabel="Estimated concentration (mg/L)")
    main.set_aspect("equal", adjustable="box")
    main.tick_params(axis="x", bottom=False, labelbottom=False)
    main.plot([0, 100], [0, 100], color=RULE, lw=.8, ls=DASH, zorder=1)
    points = dict(s=4.3, marker=MARKERS[i], facecolor=color,
                  edgecolor="none", linewidths=0,
                  alpha=.60, zorder=2)
    main.scatter(x, y, **points)
    bias, _, rmse = s["metrics"][0]
    main.text(.055, .93, f"RMSE  {rmse:.2f} mg/L\nBias  {bias:+.2f} mg/L".replace("-", "−"),
              transform=main.transAxes, va="top", fontsize=6.4, linespacing=1.35)
    for ax, data, horizontal in ((top, x, False), (right, y, True)):
        pct = 100 * np.histogram(data, MARGINS)[0] / len(data)
        if not np.isclose(pct.sum(), 100) or pct.max() > 13:
            raise ValueError("Review the marginal histogram scale.")
        ax.spines["bottom" if horizontal else "left"].set_visible(False)
        ax.spines["left" if horizontal else "bottom"].set(color="#9AA3AA", linewidth=.4)
        ax.tick_params(labelsize=5.5, pad=1.5, length=0, labelcolor=RULE)
        bars = dict(color=tint(color, .60), edgecolor="none", linewidth=0)
        if horizontal:
            ax.barh(MARGINS[:-1]+2.5, pct, height=4.65, **bars)
            ax.set_xlim(0, 13)
            ax.set_xticks([10], ["10%"])
            ax.tick_params(labelleft=False)
            ax.axvline(10, color=RULE, lw=.5, ls=":")
        else:
            ax.bar(MARGINS[:-1]+2.5, pct, width=4.65, **bars)
            ax.set_ylim(0, 13)
            ax.set_yticks([10], ["10%"])
            ax.tick_params(labelbottom=False)
            ax.axhline(10, color=RULE, lw=.5, ls=":")
    residual.set(ylim=(-16, 11), yticks=[-15, -10, -5, 0, 5, 10], xticks=TICKS,
                 xlabel="Reference concentration (mg/L)", ylabel="Error (mg/L)")
    residual.axhline(0, color=RULE, lw=.75, ls=DASH, zorder=1)
    residual.scatter(x, s["e"], **points)
    residual.fill_between(s["grid"], s["low"], s["high"], color=INK,
                          linewidth=0, alpha=.24, zorder=3)
    residual.plot(s["grid"], s["fit"], color=INK, lw=1, zorder=4)
    return main, top, right, residual


def distributions(fig, results):
    hist = axis(fig, 134.5, 3.5, 45.5, 17.5)
    cdf = axis(fig, 134.5, 32.5, 45.5, 17.5)
    gap = axis(fig, 134.5, 61.5, 37, 16.3)
    hist.axvline(0, color=RULE, lw=.6, ls=DASH)
    cdf.axvline(LIMIT, color=RULE, lw=.65, ls=":")
    for i, s in enumerate(results):
        e, col = s["e"], COLORS[i]
        edges = np.arange(-16, 13, 2)
        pct = 100 * np.histogram(e, edges)[0] / len(e)
        hist.stairs(pct, edges, color=col, fill=True, alpha=.21, lw=0)
        hist.stairs(pct, edges, color=col, lw=1, ls="-" if not i else DASH)
        vals = np.r_[0, np.sort(np.abs(e)), 16]
        coverage = np.r_[np.arange(len(e)+1) / len(e), 1] * 100
        cdf.step(vals, coverage, where="post", color=col, lw=1, ls="-" if not i else DASH)
        cdf.plot(LIMIT, 100*np.mean(np.abs(e) <= LIMIT), **marker(i))
    handles = [Line2D([], [], ls="none", **marker(i)) for i in range(2)]
    rates = [f'{100*np.mean(np.abs(s["e"]) <= LIMIT):.1f}%' for s in results]
    cdf.legend(handles, rates, title=f"At {LIMIT:g} mg/L", loc="lower right",
               fontsize=6.1, title_fontsize=6.1, handlelength=1, borderaxespad=.5)
    hist.set(xlim=(-16, 12), xticks=[-15, -10, -5, 0, 5, 10], xlabel="Signed error (mg/L)",
             ylabel="Samples (%)", ylim=(0, max(35, hist.get_ylim()[1])))
    cdf.set(xlim=(0, 16), xticks=[0, 5, 10, 15], ylim=(0, 106), yticks=[0, 50, 100],
            ylabel="Within limit (%)", xlabel="Absolute error limit (mg/L)")
    delta = results[1]["metrics"] - results[0]["metrics"]
    lo, hi = np.quantile(delta[1:], [.025, .975], axis=0)
    print("External minus internal, bias, MAE, RMSE and 95% CIs", delta[0], lo, hi)
    gap.axvline(0, color=RULE, lw=.6, ls=DASH)
    gap.errorbar(delta[0], [2, 1, 0], xerr=[delta[0]-lo, hi-delta[0]], fmt="o",
                 color=INK, ms=3, lw=.85, capsize=2)
    gap.set(ylim=(-.52, 2.52), xlim=(min(-.6, lo.min()-.1), max(2.6, hi.max()+.1)),
            xlabel="External − internal (mg/L)")
    gap.set_yticks([2, 1, 0], ["Bias", "MAE", "RMSE"])
    for j, value in enumerate(delta[0]):
        gap.text(1.19, 2-j, f"{value:+.2f}".replace("-", "−"),
                 transform=gap.get_yaxis_transform(), va="center", ha="right", fontsize=6.2)


def wilson(values):
    """Percent and two-sided Wilson 95% interval for each set of binary outcomes."""
    z = 1.959963984540054
    n = np.array([len(v) for v in values])
    p = np.array([v.mean() for v in values])
    center = (p + z*z/(2*n)) / (1 + z*z/n)
    radius = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return 100*p, 100*np.array([p-center+radius, center+radius-p]).clip(min=0)


def stratified(fig, results):
    under, over, mse = [axis(fig, 11.4 + 61*j, 96.5, 47.9, 22.8) for j in range(3)]
    for ax in (under, over, mse):
        ax.set(xlim=(-.5, 4.5), xlabel="Reference concentration (mg/L)")
        ax.set_xticks(range(5), BIN_LABELS, fontsize=5.8)
    under.set_ylabel("Underestimates (%)")
    over.set_ylabel("|Error| > 5 mg/L (%)")
    under.axhline(50, lw=.6, color="#9AA3AA", ls=":")
    for ax in (under, over):
        ax.set(ylim=(-4, 104), yticks=[0, 25, 50, 75, 100])
    mse.set_ylabel("MSE (mg²/L²)")
    for i, s in enumerate(results):
        color, bins = COLORS[i], s["bins"]
        x = np.arange(5) + (i-.5)*.33
        for ax, values in ((under, [z < 0 for z in bins]),
                           (over, [np.abs(z) > LIMIT for z in bins])):
            pct, errors = wilson(values)
            ax.errorbar(x, pct, yerr=errors, color=color, capsize=1.7, lw=.8,
                        linestyle="none", **marker(i))
        variance = np.array([z.var() for z in bins])
        bias2 = np.square([z.mean() for z in bins])
        assert np.allclose(variance + bias2, [(z @ z)/len(z) for z in bins])
        mse.bar(x, variance, width=.30, color=tint(color, .43), edgecolor="none")
        mse.bar(x, bias2, bottom=variance, width=.30, color=color, edgecolor="none")
    mse.set_ylim(0, max(90, mse.get_ylim()[1]))
    mse.legend([Patch(fc=tint(INK, .30)), Patch(fc=INK)], ["Variance", "Bias²"],
               loc="upper left", handlelength=1.2, ncol=2, columnspacing=1, fontsize=6.1)


def shares(fig, results):
    """Join the same reference range across two complete, separately normalized strips."""
    left, w = 18.5, 62
    ax = axis(fig, left, 135, w, 26.7)
    ax.set(xlim=(0, 100), ylim=(26.7, 0), xlabel="Share (%)", xticks=TICKS)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=3)
    ax.set_yticks([2, 10, 15.5, 23.5], ["Samples", "SSE"] * 2, fontsize=6.1)
    label(fig, 88, 132, "≥60 mg/L", ha="center", fontsize=6.2, weight="bold")
    label(fig, 13.8, 132, "mg/L", ha="right", fontsize=6.2)
    for i, s in enumerate(results):
        y, color = 13.5*i, COLORS[i]
        label(fig, 3.5, 141+y, COHORTS[i], rotation=90, ha="center", fontsize=6.1)
        fractions = s["shares"]
        start = np.c_[np.zeros(2), np.cumsum(fractions, axis=1)]
        for j, name in enumerate(BIN_LABELS):
            shade = tint(color, .17+.2075*j)
            # Split each key vertically to identify the same range in both cohorts.
            xc = left+w*j/5
            fig.add_artist(mpl.patches.Rectangle((xc/WIDTH, 1-(132+i*1.35)/HEIGHT),
                           2.5/WIDTH, 1.35/HEIGHT, fc=shade, ec="none", transform=fig.transFigure))
            if not i:
                label(fig, xc+3.2, 132, name, fontsize=5.8)
            a, b = start[:, j:j+2]
            ax.fill([*a, *b[::-1]], [y+4, y+4, y+8, y+8],
                    color=tint(shade, .39), lw=0)
            for row, edge in enumerate((a, b)):
                ax.barh(y+2+8*row, np.diff(edge), left=edge[0], height=4,
                        color=shade, edgecolor="white", lw=.45)
        ax.plot(start[:, 3], [y+4, y+8], color=INK, lw=.65)
        for k, pct in enumerate(fractions[:, 3:].sum(axis=1)):
            label(fig, 88, 137+y+8*k, f"{pct:.1f}%", ha="center", fontsize=6.5)


def largest(fig, external):
    """Bind original measurement pairs and shares of external squared error to IDs."""
    x, y, e = (external[k] for k in ("x", "y", "e"))
    order = np.argsort(-np.abs(e), kind="stable")[:10]
    idx = order[np.argsort(x[order], kind="stable")]
    ids = external["keys"][idx]
    pct = 100 * e[idx]**2 / (e @ e)
    print("Top ten external:", ids, "share (%)", pct.sum())
    axis_top = axis(fig, 109.5, 135.5, 71, 14.8)
    axis_base = axis(fig, 109.5, 152, 71, 9.7, sharex=axis_top)
    t = np.arange(len(idx))
    axis_top.vlines(t, x[idx], y[idx], lw=1, color=tint(COLORS[1], .75))
    axis_top.plot(t, x[idx], "o", color=INK, ms=3.1, mec=INK, label="Reference")
    axis_top.plot(t, y[idx], "s", markerfacecolor="white", mec=COLORS[1],
                  mew=.8, ms=3.1, label="Estimate")
    axis_top.set(ylabel="Conc. (mg/L)", xlim=(-.5, 9.5))
    axis_top.margins(y=.12)
    axis_top.spines["bottom"].set_visible(False)
    axis_top.tick_params(bottom=False, labelbottom=False)
    axis_base.bar(t, pct, width=.63, color=COLORS[1], edgecolor="none")
    axis_base.set(ylim=(0, max(4, pct.max()*1.05)), ylabel="SSE (%)",
                  xlabel="External sample ID")
    axis_base.set_xticks(t, ids, fontsize=5.7)
    axis_base.tick_params(axis="x", length=2.3)
    label(fig, 109.5, 132, "Ten largest absolute errors", fontsize=6.8, weight="bold")
    axis_top.legend(loc="center right", bbox_to_anchor=(1.02, 1+3.5/14.8), ncol=2,
                    handlelength=.9, columnspacing=1.1, fontsize=6.1)


def check_axes(fig, panels):
    fig.canvas.draw()
    for axes in panels:
        test = np.array([[0, 0], [50, 50], [100, 100]])
        m, t, r, u = [ax.transData.transform(test) for ax in axes]
        assert np.allclose(m[:, 0], t[:, 0]) and np.allclose(m[:, 0], u[:, 0])
        assert np.allclose(m[:, 1], r[:, 1])
        assert np.allclose(np.diff(m[:, 0]), np.diff(m[:, 1]))
    for a, b in zip(*panels):
        assert np.allclose(a.get_position().bounds[1:], b.get_position().bounds[1:])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=HERE / "data" / "sensor.csv")
    p.add_argument("--output-dir", type=Path, default=Path("out"))
    args = p.parse_args()
    plt.style.use(STYLE)
    groups = load_csv(args.input)
    rng = np.random.default_rng(SEED)
    results = [summaries(groups[name], rng) for name in COHORTS]
    fig = plt.figure(figsize=(WIDTH/25.4, HEIGHT/25.4), dpi=150)
    panels = [agreement(fig, s, i) for i, s in enumerate(results)]
    distributions(fig, results)
    stratified(fig, results)
    shares(fig, results)
    largest(fig, results[1])
    positions = [(1.1, 3.3), (62.1, 3.3), (123.1, 3.3), (123.1, 32.3),
                 (123.1, 61.3), (1.1, 95.8), (62.1, 95.8), (123.1, 95.8),
                 (1.1, 131.6), (97.1, 131.6)]
    for letter, (x, y) in zip("ABCDEFGHIJ", positions):
        label(fig, x, y, letter, weight="bold", fontsize=10)
    handles = [Line2D([], [], color=COLORS[i], ls="-" if i == 0 else DASH, lw=1,
                      **marker(i)) for i in range(2)]
    handles += [Line2D([], [], color=RULE, lw=.75, ls=DASH),
                (Patch(fc=tint(INK, .24), ec="none"), Line2D([], [], color=INK, lw=1))]
    fig.legend(handles, [*COHORTS, "Exact agreement or zero error", "Local mean error and 95% CI"],
               loc="center", bbox_to_anchor=(.5, 1-89.5/HEIGHT), ncol=4,
               fontsize=6.5, handlelength=2.2, handletextpad=.6, columnspacing=2.4)
    check_axes(fig, panels)
    pf.save(fig, args.output_dir / "sensor-panel")
    plt.close(fig)


if __name__ == "__main__":
    main()
