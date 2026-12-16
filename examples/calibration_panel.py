"""Calibrate simulated next-day rain forecasts and audit a 70% alert rule.

Methods for the example caption
-------------------------------
Each simulated day is independent. Fit a scalar temperature on 6,000 calibration
days, then freeze it and evaluate the same 12,000 test days for both forecasts.
The histogram uses 5 percentage point bins (raw left, calibrated right). Each
reliability point compares mean probability with the rain fraction and its
pointwise Wilson 95% CI in a 10 percentage point bin. Gap is observed minus
forecast in percentage points. Brier reduction is the mean paired difference
in squared errors (raw minus calibrated) with normal 95% CIs conditional on
the calibration fit. The alert rule uses probability at least 70%. The matched
scales show the half of the probability range from 50% to 100%. Ribbon widths
encode probability ranges, while adjacent bars count days with original alerts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

PRINT_STYLE = pf.STYLE
RAW, CAL = "#B25048", "#315979"

SEED, ALERT = 20261216, .70
INK, RULE = "#252933", "#696E78"
DASH = (0, (3, 2.5))
PLAN = json.loads((ROOT / "assets/plans/calibration.json").read_text(encoding="utf-8"))
W, H = PLAN["page_mm"]


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def simulate():
    """Independent forecast days. The supplied model inflates log odds by 2.2."""
    rng = np.random.default_rng(SEED)

    def draw(n):
        signal = rng.normal(-.55, 1.30, n)
        return 2.2 * signal, rng.binomial(1, sigmoid(signal))

    return (*draw(6000), *draw(12000))


def fit_temperature(z, y):
    """Bisect the derivative of convex log loss in inverse temperature."""
    low, high = .1, 2.
    for _ in range(60):
        inv = (low + high) / 2
        if np.mean(z * (sigmoid(z * inv) - y)) < 0:
            low = inv
        else:
            high = inv
    return 1 / inv


def tint(color, fraction):
    return 1 - (1 - np.asarray(to_rgb(color))) * fraction


def text(fig, x, y, label, **kw):
    fig.text(x/W, 1-y/H, label, va="center", **kw)


def axes(fig, x, y, width, height, **kw):
    return fig.add_axes([x/W, 1-(y+height)/H, width/W, height/H], **kw)


def marker(i):
    color = (RAW, CAL)[i]
    return dict(marker="os"[i], ms=3.3, mec=color, mew=.8,
                mfc=color)


def reliability(fig, forecasts, y):
    """Bin each forecast separately. Gaps subtract the mean forecast in each bin."""
    top = axes(fig, 13, 7, 61, 9.5)
    main = axes(fig, 13, 20, 61, 61, sharex=top)
    gap = axes(fig, 13, 83.5, 61, 17.5, sharex=top)
    ticks = np.arange(0, 101, 20)
    top.set(ylim=(0, 30), yticks=[0, 15, 30], ylabel="Days (%)")
    main.set(xlim=(0, 100), ylim=(0, 100), xticks=ticks, yticks=ticks,
             ylabel="Observed rain frequency (%)", aspect="equal")
    gap.set(ylim=(-22, 22), yticks=[-20, 0, 20], ylabel="Gap (pp)",
            xlabel="Forecast probability of rain (%)")
    for ax in (top, main):
        ax.tick_params(axis="x", bottom=False, labelbottom=False)
    main.plot([0, 100], [0, 100], color=RULE, lw=.7, ls=DASH)
    gap.axhline(0, color=RULE, lw=.65, ls=DASH)

    for i, (p, color) in enumerate(zip(forecasts, (RAW, CAL))):
        hist, edges = np.histogram(100*p, bins=np.arange(0, 101, 5))
        top.bar(edges[:-1]+1.35+2.3*i, 100*hist/len(y), width=2.1,
                facecolor=tint(color, .26 if i == 0 else .83), edgecolor=color,
                lw=.45 if i == 0 else 0)
        bins = (p*10).astype(int)
        n = np.bincount(bins)
        predicted = np.bincount(bins, weights=p) / n
        observed = np.bincount(bins, weights=y) / n
        z = 1.96
        mid = (observed + z*z/(2*n)) / (1 + z*z/n)
        radius = z*np.sqrt(observed*(1-observed)/n + z*z/(4*n*n)) / (1 + z*z/n)
        ci = np.vstack((observed-mid+radius, mid+radius-observed))
        main.errorbar(predicted*100, observed*100, yerr=ci*100, color=color, lw=1.05,
                      elinewidth=.7, capsize=1.65, **marker(i))
        gap.plot(predicted*100, (observed-predicted)*100, lw=1, color=color, **marker(i))
    top.legend(loc="upper center", labels=["Raw", "Calibrated"], ncol=2,
               borderaxespad=0, borderpad=.15, fontsize=6, handlelength=1)
    main.text(.055, .93, f"{len(y):,} test days", transform=main.transAxes, weight="bold")
    main.text(.055, .865, f"Rain on {y.sum():,} days ({y.mean():.1%})", transform=main.transAxes)
    handles = [Line2D([], [], color=c, **marker(i)) for i, c in enumerate((RAW, CAL))]
    handles.append(Line2D([], [], ls=DASH, color=RULE, lw=.7))
    scores = [np.mean((p-y)**2) for p in forecasts]
    main.legend(handles, [f"Raw (Brier {scores[0]:.4f})", f"Calibrated (Brier {scores[1]:.4f})",
                          "Perfect calibration"],
                loc="lower right", borderaxespad=.8, handlelength=2)
    return top, main, gap


def temperature_profile(fig, z, y, temperature):
    ax = axes(fig, 92, 8, 35, 33)
    ax.set(xlim=(.90, 4), ylim=(.54, .72), xticks=[1, 2, 3, 4],
           yticks=[.54, .58, .62, .66, .70], xlabel="Temperature", ylabel="Mean log loss")

    def loss(t):
        return np.mean(np.logaddexp(0, z/t) - y*z/t)

    grid = np.linspace(.90, 4, 240)
    profile = np.array([loss(t) for t in grid])
    minimum = loss(temperature)
    assert minimum <= profile.min() and loss(1) > minimum
    ax.plot(grid, profile, lw=1.05, color=INK)
    for i, (t, c, label) in enumerate([(1., RAW, "Raw"), (temperature, CAL, f"T = {temperature:.2f}")]):
        score = loss(t)
        ax.vlines(t, .54, score, lw=.6, color=c, ls=DASH)
        ax.plot(t, score, color=c, **marker(i))
        ax.annotate(label, (t, score), xytext=(5, 0 if i == 0 else 14),
                    textcoords="offset points", color=c, va="center", weight="bold")


def brier_gain(fig, forecasts, y):
    """Paired day-level gain with normal 95% CIs conditional on the fitted model."""
    raw, cal = forecasts
    delta = (raw-y)**2 - (cal-y)**2
    groups = [delta[(raw*5).astype(int) == j] for j in range(5)] + [delta]
    means = np.array([g.mean() for g in groups])
    half = np.array([1.96*g.std(ddof=1)/np.sqrt(len(g)) for g in groups])
    labels = [f"{j}–{j+20}%" for j in range(0, 100, 20)] + ["All"]
    ax = axes(fig, 147, 8, 32, 33)
    ax.set(xlim=(-.005, .030), ylim=(5.55, -.55), yticks=np.arange(6), yticklabels=labels,
           xticks=[0, .01, .02, .03], xlabel="Brier reduction (95% CI)")
    ax.axhspan(4.5, 5.55, color=tint(CAL, .10), lw=0)
    ax.axvline(0, ls=DASH, lw=.65, color=RULE)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.spines["left"].set_visible(False)
    ax.errorbar(means, np.arange(6), xerr=half, color=CAL, ls="none",
                lw=.85, capsize=1.7, **marker(1))
    ax.get_yticklabels()[-1].set_weight("bold")
    print(f"Brier reduction {means[-1]:.5f} (95% CI {means[-1]-half[-1]:.5f}–"
          f"{means[-1]+half[-1]:.5f})")


def threshold_sweep(fig, forecasts):
    ax = axes(fig, 92, 59, 87, 42)
    ticks = np.arange(0, 101, 20)
    ax.set(xlim=(0, 100), ylim=(0, 100), xticks=ticks, yticks=ticks,
           xlabel="Rain alert threshold (%)", ylabel="Days with an alert (%)")
    ax.axvline(ALERT*100, color=RULE, lw=.75, ls=DASH)
    ax.text(ALERT*100+1.6, 91, f"{ALERT:.0%} threshold", color=INK)
    for i, (p, color, name) in enumerate(zip(forecasts, (RAW, CAL), ("Raw", "Calibrated"))):
        probability = np.r_[0, np.sort(p), 1]
        rates = np.r_[1, np.arange(len(p), 0, -1)/len(p), 0]
        rate = (p >= ALERT).mean()
        ax.step(probability*100, rates*100, where="pre", color=color, lw=1.1,
                ls="-" if i == 0 else (0, (4, 1.8)))
        ax.plot(ALERT*100, rate*100, color=color, **marker(i))
        ax.annotate(f"{name}  {rate:.1%}", (ALERT*100, rate*100),
                    xytext=(6 if i == 0 else -6, 9 if i == 0 else -7),
                    textcoords="offset points", ha="left" if i == 0 else "right",
                    color=color, weight="bold")


def decisions(fig, forecasts, y, t):
    """Ribbons encode probability spans, bars count outcomes of the original alerts."""
    raw, cal = forecasts
    removed = (raw >= ALERT) & (cal < ALERT)
    kept = cal >= ALERT
    cutoff = sigmoid(t*np.log(ALERT/(1-ALERT)))
    assert np.array_equal(kept, raw >= cutoff)
    assert np.array_equal(kept | removed, raw >= ALERT)
    ruler = axes(fig, 22, 121.5, 71, 18)
    ruler.set(xlim=(50, 100), ylim=(0, 1))
    ruler.axis("off")
    # Both rulers start at 50%, the fixed point of the temperature transform.
    upper = np.array([.5, ALERT, cutoff, 1.])
    lower = np.array([.5, sigmoid(np.log(ALERT/(1-ALERT))/t), ALERT, 1.])
    v = np.linspace(0, 1, 100)
    s = v*v*(3-2*v)
    xx = 100*(lower[:, None]*(1-s) + upper[:, None]*s)
    for i, c in enumerate([RULE, RAW, CAL]):
        ruler.fill_betweenx(v, xx[i], xx[i+1], color=tint(c, .13 if not i else .28), lw=0)
        ruler.hlines(.99, *upper[i:i+2]*100, color=c, lw=1.2, clip_on=False)
        ruler.hlines(.01, *lower[i:i+2]*100, color=c, lw=1.2, clip_on=False)
    for i, c in [(1, RAW), (2, CAL)]:
        ruler.plot(xx[i], v, color=c, lw=.9)
    ruler.vlines([100*ALERT]*2, [0, .625], [.375, 1], color=INK, ls=DASH, lw=.7)
    for j, (vals, name, c) in enumerate([(upper, "Raw", RAW), (lower, "Calibrated", CAL)]):
        text(fig, 20, 121.5 if j == 0 else 139.5, name, ha="right", color=c, weight="bold")
        for value in vals:
            label = f"{value:.0%}" if value in (.5, ALERT, 1.) else f"{value:.1%}"
            text(fig, 22+(2*value-1)*71, 119 if j == 0 else 142.3, label, ha="center")
    for x, label in zip([.17,.445,.82], ["No alert","Withdrawn","Retained"]):
        ruler.text(x, .50, label, transform=ruler.transAxes, ha="center", va="center",
                   fontsize=6.3, weight="bold")

    counts = axes(fig, 122, 121.5, 57, 18)
    counts.set(xlim=(0, 1600), ylim=(-.5, 1.5), yticks=[0, 1], yticklabels=["Retained", "Withdrawn"],
               xticks=[0, 400, 800, 1200, 1600], xlabel="Original alerts (days)")
    counts.tick_params(axis="y", length=0, pad=4)
    for j, mask, color in [(1, removed, RAW), (0, kept, CAL)]:
        wet = int(y[mask].sum())
        dry = int(mask.sum())-wet
        counts.barh(j, wet, height=.61, color=color, lw=0)
        counts.barh(j, dry, left=wet, height=.61, color=tint(color, .25), lw=0)
        counts.text(wet/2, j, f"Rain {wet:,}", color="white", ha="center", va="center", weight="bold")
        counts.text(wet+dry/2, j, f"Dry {dry:,}", ha="center", va="center", fontsize=6)
        print(f"{'Withdrawn' if j else 'Retained'}: {wet} wet + {dry} dry = {mask.sum()} days")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("out"))
    args = parser.parse_args()
    z_fit, y_fit, z, y = simulate()
    temperature = fit_temperature(z_fit, y_fit)
    forecasts = sigmoid(z), sigmoid(z/temperature)
    scores = [np.mean((p-y)**2) for p in forecasts]
    print(f"T = {temperature:.6f}, Brier scores = {scores[0]:.6f}, {scores[1]:.6f}")
    plt.style.use(PRINT_STYLE)
    fig = plt.figure(figsize=(W/25.4, H/25.4), dpi=150)
    titles = ["Simulated rain forecasts", f"Temperature fit (n = {len(y_fit):,})",
              "Gain by raw probability", "Test days above the alert threshold",
              f"Outcomes of the {(forecasts[0] >= ALERT).sum():,} original alerts at a {ALERT:.0%} threshold"]
    for panel, title in zip(PLAN["panels"], titles):
        x, top = panel["box_mm"][:2]
        text(fig, x+1.2, top+3, panel["id"], fontsize=10, weight="bold")
        text(fig, x+7, top+3, title, fontsize=7, weight="bold")
    hist, rel, gap = reliability(fig, forecasts, y)
    temperature_profile(fig, z_fit, y_fit, temperature)
    brier_gain(fig, forecasts, y)
    threshold_sweep(fig, forecasts)
    decisions(fig, forecasts, y, temperature)
    fig.canvas.draw()
    a, b, c = [ax.transData.transform([[0, 0], [100, 100]]) for ax in (hist, rel, gap)]
    assert np.allclose(a[:, 0], b[:, 0]) and np.allclose(a[:, 0], c[:, 0])
    assert np.isclose(*(b[1]-b[0]))
    pf.save(fig, args.output_dir / "calibration-panel")
    plt.close(fig)


if __name__ == "__main__":
    main()
