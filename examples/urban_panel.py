"""Simulate a cooling city and plot ten views of the same 12 nights.

Run python examples/urban_panel.py --out out. The CSV has one row per
night and 200 m square, with hourly excess over the rural reference.
"""
import argparse
import csv
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Wedge, Circle, Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

STYLE = pf.STYLE
INK, GREY = pf.INK, "#647483"
SITES = ("#008679", "#283665", "#AD3E67")
TIMES = ("#CF8D16", "#C33342", "#402966")
RAMP = ["#F9F5E8", "#F9DF9B", "#FAA655", "#E45D37", "#AE2148", "#54215B"]
CMAP = LinearSegmentedColormap.from_list("excess", RAMP)
STEP, HOT, MAXIMUM = .2, 2., 5.
CLOCK = [f"{h % 24:02}" for h in range(19, 30)]
SNAPS = [1, 5, 9]
NAMES, MARKERS = ["Park", "Core", "East"], ["o", "s", "^"]
COLS = [26, 40, 60]
MID = 24


def simulate():
    """Fixed urban form, varied nightly wind, positive excess with local decay."""
    rng = np.random.default_rng(713)
    x, y = np.meshgrid(np.arange(-40, 41) * STEP, np.arange(-24, 25) * STEP)

    def bump(cx, cy, rx, ry):
        return np.exp(-.5 * (((x-cx)/rx)**2 + ((y-cy)/ry)**2))

    core = bump(0, 0, 2.45, 1.85)
    east = bump(4.25, .38, 1.4, .91)
    west = bump(-4.3, -1.25, 1.2, .85)
    ridge = bump(-.65, 2.9, 1.03, .87) + bump(2.4, -2.65, 1.22, .89)
    green = bump(-2.8, 0, .7, 1.) + bump(.2, -2.36, .9, .52)
    green += .92 * np.exp(-((x-2.2-.58*np.sin(1.4*y+.55))/.38)**2)
    blocks = .5*np.sin(4*x+.5*y) + .4*np.cos(3*y-.6*x) + .3*np.sin(8*x-7*y)
    canopy = np.clip(.4 - .29*core - .15*east + .48*green + .07*blocks
                     + rng.normal(0, .04, x.shape), .025, .93)
    stores = 3.8*core + 2.85*east + 2.15*west + 1.8*ridge + .22*blocks
    base = np.maximum(.14, .83 + stores - 1.79*canopy - .97*green)
    wind = rng.uniform(.45, 3.4, 12)
    rural_drop = rng.normal(4.6, .42, len(wind))
    initial = base[None] * (rng.normal(1., .044, len(wind))[:, None, None]
                            + rng.normal(0, .025, (len(wind), *x.shape)))
    decay = .036 + .077*canopy + .018*wind[:, None, None] + .018*(1-core)
    z = initial[:, None] * np.exp(-decay[:, None] * np.arange(11)[None, :, None, None])
    return x, y, canopy, wind, rural_drop, z


def write_csv(path, x, y, canopy, wind, rural_drop, z):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["night", "east_km", "north_km", "canopy_pct", "wind_m_s",
                         "rural_drop_c"] + [f"excess_{h}_c" for h in CLOCK])
        for k, obs in enumerate(z):
            data = np.column_stack((x.ravel(), y.ravel(), canopy.ravel()*100,
                                    np.full(x.size, wind[k]), np.full(x.size, rural_drop[k]),
                                    obs.reshape(len(CLOCK), -1).T))
            writer.writerows([k+1, *row] for row in data.round(7))


def axes(fig, x, y, w, h):
    return fig.add_axes([x/183, 1-(y+h)/168, w/183, h/168])


def title(fig, x, y, label, **kwargs):
    fig.text(x/183, 1-y/168, label, va="center", **kwargs)


def layout(fig):
    plan = json.loads((ASSETS / "plans/urban.json").read_text())
    titles = ["Midnight excess", "Local excess", "Cooling from 19:00 to 05:00",
              "East–west transect", "Hot area by bearing", "Distance from core",
              "Canopy at 2–4 km", "Hot area (≥2 °C)", "Wind and heat exposure",
              "Choice of threshold"]
    panels = []
    for spec, name in zip(plan["panels"], titles):
        x, y, w, h = spec["box_mm"]
        title(fig, x+1.8, y+3.2, spec["id"], weight="bold", fontsize=10)
        title(fig, x+12.5, y+3.2, name, fontsize=7.1, weight="normal")
        if name == titles[4]:
            panels.append(axes(fig, x+6, y+7, w-10, h-8))
        else:
            x0, y0 = x+12.5, y+7.4
            panels.append(axes(fig, x0, y0, w-16, h-16))
    return panels


def symbol(k, c, size=2.9):
    return dict(marker=MARKERS[k], ms=size, mfc=c,
                mec=c, mew=.35)


def clock(ax):
    ax.set(xticks=range(0, 11, 2), xticklabels=CLOCK[::2], xlim=(0, 10), xlabel="Hour")


def contours(ax, x, y, field):
    if field.min() < 0 or field.max() > MAXIMUM:
        raise ValueError("Temperature outside the shared scale")
    levels = np.linspace(0, MAXIMUM, 51)
    filled = ax.contourf(x, y, field, levels=levels, cmap=CMAP, antialiased=False)
    # Bleed adjacent bands slightly to prevent white seams in vector viewers.
    for layer in ([filled] if hasattr(filled, "set_edgecolor") else filled.collections):
        layer.set_edgecolor("face")
        layer.set_linewidth(.18)
        layer.set_joinstyle("round")
    ax.set(xlim=(-8, 8), xticks=range(-8, 9, 2), xlabel="Easting (km)")


def transect(ax, x, field):
    """An hourly profile and the final hot observation at each grid centre."""
    contours(ax, x, np.r_[-.5, np.arange(11), 10.5], np.pad(field, ((1, 1), (0, 0)), mode="edge"))
    last = np.where(field >= HOT, np.arange(11)[:, None], -1).max(axis=0)
    for mask, marker in [(last == 10, "o"), ((last >= 0) & (last < 10), "_")]:
        ax.plot(x[mask], last[mask], ls="none", marker=marker, mfc="white", mec=INK,
                ms=2.2, mew=.72, clip_on=False, zorder=3)
    ax.set(yticks=[0, 5, 10], yticklabels=CLOCK[::5], ylim=(10.5, -.5), ylabel="Hour")
    return last


def bearings(ax, x, y, mean):
    """Equal-angle sector area, in km². Split the origin evenly between sectors."""
    n = 16
    theta = (np.arctan2(y, x) / (2*np.pi) * n + .5) % n
    sectors = np.floor(theta).astype(int)
    origin = (x == 0) & (y == 0)
    area = []
    for field in mean[SNAPS]:
        hot = field >= HOT
        bins = np.bincount(sectors[hot & ~origin], minlength=n)
        area.append((bins + (hot & origin).sum()/n) * STEP**2)
    area = np.asarray(area)
    assert np.allclose(area.sum(1), (mean[SNAPS] >= HOT).sum((1, 2))*STEP**2)
    assert (np.diff(area, axis=0) <= 0).all()
    ax.set_aspect("equal")
    ax.set_axis_off()
    upper = np.ceil(area.max())
    for values, color in zip(area, TIMES):
        for j, val in enumerate(values):
            angle = j*360/n
            ax.add_patch(Wedge((0, 0), np.sqrt(val/upper), angle-180/n, angle+180/n,
                               fc=color, ec="white", lw=.45))
    for value in [1, 3, upper]:
        r = np.sqrt(value/upper)
        ax.add_patch(Circle((0, 0), r, fill=False, ec=INK, alpha=.6, lw=.4, ls=(0,(2,2))))
        ax.text(-.707*r, .707*r, f"{value:g}", ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=.4), fontsize=5.8)
    for name, dx, dy in [("W",-1,0),("N",0,1),("E",1,0),("S",0,-1)]:
        ax.text(dx*1.103, dy*1.103, name, ha="center", va="center", weight="bold", fontsize=6.2)
    ax.set(xlim=(-1.24, 1.24), ylim=(-1.2, 1.2))
    return area


def draw(out):
    x, y, canopy, wind, rural, z = simulate()
    write_csv(out/"urban.csv", x, y, canopy, wind, rural, z)
    mean = z.mean(axis=0)
    station = z[:, :, MID, COLS]
    fig = plt.figure(figsize=(183*pf.MM, 168*pf.MM))
    a, b, c, d, e, f, g, h, i, j = layout(fig)

    # The same interpolated temperature scale and x coordinates link the two fields.
    contours(a, x, y, mean[5])
    a.set_aspect("equal")
    a.contour(x, y, mean[5], levels=[HOT], colors=INK, linewidths=.58)
    a.axhline(0, color=INK, lw=.65, ls=(0, (3, 3)))
    a.set(yticks=range(-4, 5, 2), ylabel="Northing (km)")
    title(fig, 44, 3.2, "Excess (°C)", fontsize=6.2)
    scale = axes(fig, 60.2, 2.15, 43, 1.65)
    bar = fig.colorbar(mpl.cm.ScalarMappable(Normalize(0, MAXIMUM), CMAP), cax=scale,
                       orientation="horizontal", ticks=range(6))
    bar.outline.set_visible(False)
    bar.solids.set_rasterized(False)
    bar.solids.set_edgecolor("face")
    scale.tick_params(length=1, pad=.5, labelsize=5.5)
    for k, col in enumerate(COLS):
        xx = x[MID, col]
        a.plot(xx, 0, marker=MARKERS[k], ms=4.8, mfc=SITES[k], mec="white", mew=.7)
        a.annotate(NAMES[k], (xx, 0), xytext=(0, 5), textcoords="offset points", ha="center",
                   fontsize=6.3, color=INK, bbox=dict(fc="white", ec="none", pad=.7))
        b.plot(station[:, :, k].mean(axis=0), lw=1., color=SITES[k], label=NAMES[k],
               **symbol(k, SITES[k]), clip_on=False)
    b.axhline(HOT, color=GREY, lw=.55, ls="--", zorder=0)
    b.set(ylabel="Excess (°C)", ylim=(0, 5))
    clock(b)
    b.legend(ncol=3, loc="center right", bbox_to_anchor=(.984, 1-3.2/168),
             bbox_transform=fig.transFigure, fontsize=6., columnspacing=.85, handlelength=1.25)
    drops = rural[:, None] + station[:, 0] - station[:, -1]
    c.set(ylim=(3, 9), ylabel="Fall (°C)")
    pf.paired(c, np.column_stack((drops, rural)), NAMES+["Rural"], (*SITES, GREY),
              hollow=False, diameter=2.3, summary=False)
    # Match the actual data rectangle after the map aspect adjustment.
    a.apply_aspect()
    map_box, cut = a.get_position(), d.get_position()
    d.set_position([map_box.x0, cut.y0, map_box.width, cut.height])
    last = transect(d, x[MID], mean[:, MID])
    d.legend(handles=[Line2D([], [], color=INK, ls="", marker=m, ms=3., mfc="white", label=l)
                      for m, l in [("_", "Last ≥2 °C"), ("o", "Still hot at 05:00")]],
             ncol=2, loc="center right", bbox_to_anchor=(108.5/183, 1-75.2/168),
             bbox_transform=fig.transFigure)
    sector = bearings(e, x, y, mean)
    title(fig, 179.5, 75.2, "km² per sector", ha="right", fontsize=6.3)
    e.legend(handles=[Patch(fc=c0, label=CLOCK[t]+":00") for c0,t in zip(TIMES, SNAPS)],
             loc="lower right", bbox_to_anchor=(181/183, 1-129/168),
             bbox_transform=fig.transFigure, handlelength=1., labelspacing=.6)
    r = np.hypot(x, y)
    levels = np.arange(0, 9, .5)
    thresholds = np.linspace(.5, 4.5, 41)
    for k, t in enumerate(SNAPS):
        radial = [mean[t][(r >= q) & (r < q+.5)].mean() for q in levels]
        f.plot(levels+.25, radial, color=TIMES[k], lw=1., ls=["-", "--", ":"][k])
        area = [(mean[t] >= limit).sum()*STEP**2 for limit in thresholds]
        j.plot(thresholds, area, color=TIMES[k], lw=1., ls=["-", "--", ":"][k],
               label=CLOCK[t]+":00")
    f.set(xticks=[0, 2, 4, 6, 8], xlim=(0, 9), ylim=(0, 5), xlabel="Radius (km)", ylabel="Excess (°C)")
    j.axvline(HOT, color=GREY, ls="--", lw=.55, zorder=0)
    j.set(xlabel="Threshold (°C)", ylabel="Area (km²)", ylim=(0, 92), xlim=(.5, 4.5))
    j.legend(loc="upper right", fontsize=6.1, borderaxespad=.1)
    ring = (r >= 2) & (r < 4)
    g.scatter(canopy[ring]*100, mean[5][ring], s=1.4, color=SITES[0], lw=0, alpha=.42)
    cover_bin = np.floor(canopy*10)
    bins = np.unique(cover_bin[ring])
    med = [np.median(mean[5][ring & (cover_bin == b)]) for b in bins]
    g.plot(bins*10+5, med, color=INK, lw=.76, marker="o", ms=1.8)
    g.set(xlabel="Canopy cover (%)", ylabel="Excess (°C)", xlim=(0, 100), ylim=(0, 3.2))
    areas = (z >= HOT).sum((2, 3)) * STEP**2
    hot = (mean >= HOT).sum((1, 2)) * STEP**2
    h.plot(areas.T, lw=.48, color=GREY, alpha=.48)
    h.plot(hot, color=TIMES[1], marker="o", ms=2.8, lw=1.25, clip_on=False)
    h.set(ylabel="Area (km²)", ylim=(0, np.ceil(areas.max()/10)*10))
    clock(h)
    exposure = .5*(areas[:, 1:] + areas[:, :-1]).sum(axis=1)
    i.scatter(wind, exposure, s=14, ec=SITES[1], fc=SITES[1], lw=.7)
    i.set(xlabel="Wind speed (m/s)", ylabel="Area × time (km² h)")
    print("Sector areas at 20:00, 00:00 and 04:00:", sector.round(3))
    print("Urban area (km²) by hour:", hot.round(3))
    print("19:00–05:00 mean cooling (°C):", drops.mean(0).round(3), rural.mean().round(3))
    print("Last hot hour indices:", last[COLS], "peak sector:", sector.max(),
          "annulus range:", np.ptp(mean[5][ring]), mean[5][ring].max())
    pf.save(fig, out/"urban-panel")
    plt.close(fig)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path("out"))
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with plt.style.context(STYLE):
        draw(args.out)
