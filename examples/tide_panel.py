"""Simulate coastal currents over repeated 12-hour tides and plot the return lag.

Run python examples/tide_panel.py --out out. Positive u is landward, positive
v is across the channel. Each particle follows a spatially uniform local flow.
"""
import argparse
import csv
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

STYLE = pf.STYLE
INK, GREY, LIGHT = pf.INK, "#637586", "#C9D6DB"
COLORS, ACCENT = ("#164C84", "#008E89", "#90427F"), "#EEA528"
RAMP = ["#22467A", "#52A9BB", "#F9F8F2", "#F19F52", "#AD342C"]
NAMES = ("Mouth", "Shoal", "Inlet")
MARKS = ("o", "^", "s")
STYLES = ("-", "--", "-.")
MINUTES = np.arange(0, 721, 5)
HIGH = 72
WINDOW = slice(HIGH, HIGH+25)


def simulate():
    """18 cycles varying in tidal range, common forcing and local phase delay."""
    rng = np.random.default_rng(1103)
    n = 18
    amplitude = rng.uniform(.7, 1.4, n)
    omega = np.pi / 360
    level = -amplitude[:, None] * np.cos(omega * MINUTES)
    # Current amplitude varies with tidal range, with site-specific scatter.
    strength = amplitude[:, None] * rng.normal(1, .047, (n, 3))
    delay = (np.array([28, 56, 90]) + rng.normal(0, 5.6, (n, 3))
             + rng.normal(0, 5., (n, 1)) + 17*(amplitude[:, None]-1))
    phase = omega * (MINUTES - delay[:, :, None])
    u = (strength * [.78, .59, .43])[:, :, None] * np.sin(phase)
    v = (strength * [.45, .31, .19])[:, :, None] * np.cos(phase)
    return level, u, v


def integrate(velocity):
    """Trapezoidal integral in km, starting at zero at low water."""
    intervals = .5 * (velocity[..., 1:] + velocity[..., :-1]) * np.diff(MINUTES) * .06
    return np.cumsum(np.concatenate((np.zeros_like(velocity[..., :1]), intervals), axis=-1), axis=-1)


def turns(u, v):
    """Interpolate the first post-high-water reversal, integrating the partial step."""
    x, y = integrate(u), integrate(v)
    crossings = (u[..., HIGH:-1] > 0) & (u[..., HIGH+1:] <= 0)
    if not np.all(crossings.sum(-1) == 1):
        raise ValueError("Expected one landward-to-seaward reversal after high water")
    k = HIGH + np.argmax(crossings, axis=-1)
    idx = (*np.indices(k.shape), k)
    after = (*idx[:-1], k+1)
    fraction = u[idx] / (u[idx] - u[after])
    minutes = fraction * (MINUTES[k+1] - MINUTES[k])
    lag = MINUTES[k] - MINUTES[HIGH] + minutes
    xt = x[idx] + .5*u[idx]*minutes*.06
    yt = y[idx] + (v[idx] + .5*fraction*(v[after]-v[idx]))*minutes*.06
    assert np.all((lag > 0) & (lag <= 120)) and np.all(xt > x[..., HIGH])
    return lag, xt, yt


def write_csv(path, level, u, v):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["cycle", "site", "minute", "level_m", "u_landward_m_s", "v_across_m_s"])
        for n, eta in enumerate(level):
            for k, site in enumerate(NAMES):
                writer.writerows((n+1, site, t, h, uu, vv)
                                 for t, h, uu, vv in zip(MINUTES, eta, u[n,k], v[n,k]))


def axes(fig, x, y, w, h):
    return fig.add_axes((x/183, 1-(y+h)/168, w/183, h/168))


def label(fig, x, y, s, **kwargs):
    fig.text(x/183, 1-y/168, s, va="center", **kwargs)


def symbol(k, size=3.):
    return dict(marker=MARKS[k], ms=size, mfc=COLORS[k],
                mec=COLORS[k], mew=.4)


def layout(fig):
    plan = json.loads((ASSETS / "plans/tide.json").read_text())
    titles = ["Mean current", "Water level", "Landward velocity", "Cross-channel velocity",
              "Parcel paths", "Landward velocity by cycle", "Travel from high water",
              "Reversal delay", "Tidal forcing", "Travel before reversal"]
    panels = []
    for spec, name in zip(plan["panels"], titles):
        x, y, w, h = spec["box_mm"]
        label(fig, x+1.8, y+3.3, spec["id"], weight="bold", fontsize=10)
        label(fig, x+12.5, y+3.3, name, fontsize=7.1, weight="normal")
        if name == titles[0]:
            panels.append(axes(fig, 18, 8, 158, 23))
        elif name in titles[5:7]:
            panels.append(axes(fig, x+14, y+7, w-18, h-15.5))
        else:
            panels.append(axes(fig, x+12.5, y+7.5, w-16.5, h-16.5))
    return panels


def tide_clock(ax, u, v, lag):
    """Physical mm in both directions so angles and vector lengths are comparable."""
    ax.set_axis_off()
    ax.set(xlim=(0, 158), ylim=(0, 23))
    x = np.linspace(0, 158, 25)
    for xx in x[::2]:
        ax.plot([xx, xx], [0, 23], color=GREY if xx == 79 else LIGHT,
                lw=.6 if xx == 79 else .34, ls="--" if xx == 79 else "-", zorder=0)
    for k, (y, color) in enumerate(zip([19.5, 12, 4.5], COLORS)):
        turn = 79 + lag[k] * 158/720
        ax.add_patch(Rectangle((79, y-3.1), turn-79, 6.2, ec="none", fc=ACCENT, alpha=.26))
        ax.plot([0, 158], [y, y], lw=.4, color=LIGHT)
        ax.plot([turn, turn], [y+.55, y+3.1], color=INK, lw=.65)
        ax.plot(-3.85, y, **symbol(k, 3.2), clip_on=False)
        ax.text(-5.45, y, NAMES[k], color=INK, ha="right", va="center", fontsize=6.4)
        ax.plot(x, np.full_like(x, y), "o", ms=1.35, mfc=color, mec=color, mew=.2)
        ax.quiver(x, np.full_like(x, y), u[k, ::6], v[k, ::6], color=color,
                  angles="xy", scale_units="xy", scale=1/6.5, width=.0024,
                  headwidth=3.1, headlength=3.9, headaxislength=3.5, clip_on=False)
        ax.text(turn+1, y+1.83, f"{lag[k]:.0f} min", fontsize=5.9, va="center",
                bbox=dict(fc="white", ec="none", pad=.3))
    for hr in range(0, 13):
        ax.text(hr/12*158, -1.1, str(hr), ha="center", va="top", fontsize=6.)
    ax.text(79, -4.2, "Time from low water (h)", ha="center", va="top")
    ax.text(79, 25.2, "High water", ha="center", va="center", fontsize=6.3)
    ax.quiver([123], [27.7], [.5], [0], color=INK, angles="xy", scale_units="xy",
              scale=1/6.5, width=.0024, headwidth=3.1, headlength=3.9,
              headaxislength=3.5, clip_on=False)
    ax.text(128, 27.7, "0.5 m/s", va="center", fontsize=6.2)


def paths(ax, u, v, lag, xt, yt):
    """Highlight just the arc from high water to the landward turning point."""
    x, y = integrate(u), integrate(v)
    assert np.allclose(x[:, -1], 0) and np.allclose(y[:, -1], 0)
    ax.set_aspect("equal", adjustable="box")
    ax.axhline(0, color=LIGHT, lw=.48, zorder=0)
    ax.axvline(0, color=LIGHT, lw=.48, zorder=0)
    for k, color in enumerate(COLORS):
        xx, yy = x[k], y[k]
        sel = (MINUTES >= 360) & (MINUTES < 360 + lag[k])
        ax.plot(xx, yy, color=color, lw=1.05)
        ax.fill(xx, yy, fc=color, alpha=.06)
        ax.plot(np.r_[xx[sel], xt[k]], np.r_[yy[sel], yt[k]], color=ACCENT,
                lw=2.3, solid_capstyle="butt", zorder=3)
        for px, py, marker in [(xx[HIGH], yy[HIGH], "s"), (xt[k], yt[k], "D")]:
            ax.plot(px, py, marker=marker, ms=3.6, mec=color, mew=.8, mfc="white", zorder=4)
        for m in [42, 110]:
            ax.annotate("", xy=(xx[m+3], yy[m+3]), xytext=(xx[m], yy[m]),
                        arrowprops=dict(arrowstyle="-|>", lw=.8, color=color,
                                        shrinkA=0, shrinkB=0, mutation_scale=6.2))
    ax.plot(0, 0, "o", ms=3, mfc=INK, mec="white", mew=.42)
    ax.set(xlabel="Landward (km)", ylabel="Across (km)", xticks=np.arange(0, 12, 2))
    ax.legend(handles=[Line2D([], [], marker=m, ms=3.2, ls="", mec=INK, mfc="white", label=l)
                       for m,l in [("s", "High water"), ("D", "Turn")]],
              loc="center right", bbox_to_anchor=(76/183, 1-76.3/168), ncol=2,
              borderaxespad=0, bbox_transform=ax.figure.transFigure, handletextpad=.12)


def flow_map(fig, ax, u, level):
    """Order the same cycles by range within each site block."""
    n = len(level)
    ordered = u[level.argsort(), :, WINDOW].transpose(1, 0, 2).reshape(3*n, -1)
    bound = np.ceil(np.abs(ordered).max()*10)/10
    cmap = LinearSegmentedColormap.from_list("current", RAMP, N=513)
    mesh = ax.pcolormesh(np.r_[0, np.arange(2.5, 120, 5), 120], np.arange(3*n+1), ordered,
                         cmap=cmap, vmin=-bound, vmax=bound, lw=.18, edgecolors="face",
                         antialiased=False)
    ax.set(ylim=(3*n, 0), yticks=(np.arange(3)+.5)*n, yticklabels=NAMES)
    ax.tick_params(axis="y", length=0)
    for y in [n, 2*n]:
        ax.axhline(y, lw=.65, color="white")
    cax = axes(fig, 147, 75.1, 25.5, 1.9)
    cb = fig.colorbar(mesh, cax=cax, orientation="horizontal", ticks=[])
    cb.outline.set_visible(False)
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    label(fig, 145.5, 76.2, f"−{bound:g}", ha="right", fontsize=5.9)
    label(fig, 173.5, 76.2, f"{bound:g} m/s", fontsize=5.9)


def draw(out):
    level, u, v = simulate()
    write_csv(out/"tide.csv", level, u, v)
    um, vm = u.mean(0), v.mean(0)
    lag, xt, yt = turns(um, vm)
    delays, inland, _ = turns(u, v)
    extra = inland - integrate(u)[:, :, HIGH]
    fig = plt.figure(figsize=(183*pf.MM, 168*pf.MM))
    a, b, c, d, e, f, g, h, i, j = layout(fig)
    tide_clock(a, um, vm, lag)
    label(fig, 41, 3.3, "Right = inland     Up = across", fontsize=6.2)
    label(fig, 174, 3.3, "30 min steps", fontsize=6.2, ha="right")
    for ax, name in zip((b, c, d), ("Height (m)", "Velocity (m/s)", "Velocity (m/s)")):
        ax.axhline(0, color=LIGHT, lw=.5)
        ax.axvline(6, color=GREY, lw=.52, ls="--")
        ax.set(xlim=(0, 12), xticks=np.arange(0, 13, 3), xlabel="Time from low water (h)",
               ylabel=name)
    b.plot(MINUTES/60, level.T, lw=.48, color=GREY, alpha=.48)
    b.plot(MINUTES/60, level.mean(0), color=INK, lw=1.15)
    for k, color in enumerate(COLORS):
        for ax, series in [(c, um), (d, vm)]:
            ax.plot(MINUTES/60, series[k], color=color, lw=1., ls=STYLES[k],
                    markevery=(6,24), **symbol(k, 2.5))
    paths(e, um, vm, lag, xt, yt)
    flow_map(fig, f, u, np.ptp(level, axis=1))
    for ax in [f, g]:
        ax.set(xlim=(0, 120), xticks=np.arange(0, 121, 20), xlabel="Time after high water (min)")
    g.axhline(0, color=LIGHT, lw=.6)
    g.set(ylabel="Inland (m)", yticks=[-2000, -1000, 0, 1000])
    x = integrate(u)
    for k, color in enumerate(COLORS):
        travel = (x[:, k, WINDOW] - x[:, k, HIGH, None])*1000
        g.plot(MINUTES[WINDOW]-360, travel.T, lw=.38, color=color, alpha=.23)
        g.plot(MINUTES[WINDOW]-360, travel.mean(axis=0), color=color, ls=STYLES[k], lw=1.)
        g.plot(lag[k], (xt[k]-integrate(um)[k, HIGH])*1000, marker="D", mfc="white",
               ms=3.4, mec=color, mew=.7)
    h.set(ylim=(0, 120), yticks=np.arange(0, 121, 30), ylabel="Delay (min)")
    pf.paired(h, delays, NAMES, COLORS, diameter=2.3, hollow=False, summary=False)
    for k, color in enumerate(COLORS):
        i.plot(np.ptp(level, axis=1), u[:, k].max(axis=-1), ls="", **symbol(k))
        j.plot(delays[:, k], extra[:, k]*1000, ls="", **symbol(k))
    i.set(xlabel="Tidal range (m)", ylabel="Peak inflow (m/s)")
    j.set(xlabel="Delay (min)", ylabel="Extra travel (m)", xlim=(0, 120), xticks=np.arange(0,121,30))
    print("Reversal of mean velocity (min):", lag.round(3))
    print("Inland travel of mean flow after high water (m):",
          ((xt-integrate(um)[:, HIGH])*1000).round(3))
    print("Paired delays by cycle (min):", delays.mean(0).round(3), "range:", delays.min(), delays.max())
    print("Mean of individual travel distances (m):", (extra.mean(0)*1000).round(3))
    pf.save(fig, out/"tide-panel")
    plt.close(fig)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path("out"))
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with plt.style.context(STYLE):
        draw(args.out)
