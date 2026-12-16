#!/usr/bin/env python3
"""Render a 10-panel (a–j) Nature double-column physics figure from thermal-pulse.npz.

Canvas: 183 × 168 mm (no slide-deck banner title; opens directly at panel a).
Outputs editable PDF (Type 42), SVG, and 300 dpi PNG.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as colors
import matplotlib.patheffects as path_effects
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

DATA = ROOT / "examples" / "data" / "thermal-pulse.npz"

INK = "#1E2830"
MUTED = "#556470"
AXIS = "#303A42"
GRID = "#E6ECEE"
CENTER = "#B84739"
ANNULUS = "#26727D"
OUTER = "#8B7D9B"
SHAM = "#5C7182"
PROFILE_STYLES = [
    ("#A83D32", "-", "o"),
    ("#946E3B", "--", "^"),
    ("#266778", "-.", "s"),
]
MAP_TIMES = (20, 60, 120)
FIGSIZE = (183 / 25.4, 168 / 25.4)


def load_assay(path: Path):
    with np.load(path, allow_pickle=False) as data:
        x, y = data["x_mm"], data["y_mm"]
        times = data["time_min"]
        groups = data["condition"]
        temperature = data["temperature_c"].astype(np.float64)
    baseline = np.flatnonzero(times == 0).item()
    delta = temperature - temperature[:, baseline : baseline + 1]
    return x, y, times, delta[groups == "Pulse"], delta[groups == "Sham"]


def plate_weights(n_pulse: int, n_sham: int, draws: int = 10_000):
    rng = np.random.default_rng(20261211)
    return tuple(rng.multinomial(n, np.full(n, 1 / n), size=draws) / n
                 for n in (n_pulse, n_sham))


def contrast(pulse, sham, weights):
    p_w, s_w = weights
    est = pulse.mean(axis=0) - sham.mean(axis=0)
    res = np.einsum("bp,p...->b...", p_w, pulse) - np.einsum("bp,p...->b...", s_w, sham)
    return est, res


def region_means(plate_data, masks):
    return np.stack([plate_data[..., m].mean(axis=-1) for m in masks], axis=-1)


def half_crossings(x, profile):
    peak = np.argmax(profile)
    level = profile[peak] / 2.0
    left = np.flatnonzero(profile[:peak] < level)[-1]
    right = peak + np.flatnonzero(profile[peak:] < level)[0]
    c_left = np.interp(level, profile[left : left + 2], x[left : left + 2])
    c_right = np.interp(level, profile[right - 1 : right + 1][::-1],
                        x[right - 1 : right + 1][::-1])
    return c_left, c_right


def width_at_half_max(x, profile):
    left, right = half_crossings(x, profile)
    return right - left


def edges(coords):
    mids = (coords[1:] + coords[:-1]) / 2.0
    return np.r_[2 * coords[0] - mids[0], mids, 2 * coords[-1] - mids[-1]]


def axes_mm(fig, left, top, width, height):
    """Place the plotting rectangle in mm from the upper left of the page."""
    return fig.add_axes([left / 183, 1 - (top + height) / 168, width / 183, height / 168])


def heading(fig, letter, title, x, y):
    fig.text(x / 183, 1 - y / 168, letter, fontsize=9, weight="bold", va="baseline")
    fig.text((x + 4.5) / 183, 1 - y / 168, title, fontsize=7, va="baseline")


def make_figure(x, y, times, pulse, sham) -> plt.Figure:
    spatial = pulse.mean(axis=0) - sham.mean(axis=0)
    radius = np.hypot(x[None, :], y[:, None])
    masks = [radius <= 5, (radius >= 10) & (radius <= 16), radius > 16]
    pulse_reg, sham_reg = region_means(pulse, masks), region_means(sham, masks)
    weights = plate_weights(len(pulse), len(sham))
    regional, regional_draws = contrast(pulse_reg, sham_reg, weights)
    reg_ci = np.quantile(regional_draws, [0.025, 0.975], axis=0)
    time_ix = [np.flatnonzero(times == t).item() for t in MAP_TIMES]
    y_ix = np.flatnonzero(y == 0).item()
    end_ix = np.flatnonzero(times == 120).item()
    peak_ix = np.flatnonzero(times == 20).item()

    post = times > 0
    profiles, prof_draws = contrast(pulse[:, post, y_ix, :], sham[:, post, y_ix, :], weights)
    widths = np.array([width_at_half_max(x, p) for p in profiles])
    width_draws = np.array([[width_at_half_max(x, p) for p in draw] for draw in prof_draws])
    width_ci = np.quantile(width_draws, [0.025, 0.975], axis=0)

    fig = plt.figure(figsize=FIGSIZE, facecolor="white")

    heading(fig, "a", "Temperature change from baseline, Pulse − Sham", 2, 5)
    # Temperatures use one physical scale across snapshots and raw plate rows.
    lo, hi = -0.25, 5.0
    grad = [(lo, "#4280A0"), (0, "#FAF9F4"), (.35, "#F7D6B6"),
            (1.3, "#E58C62"), (3, "#BF4549"), (hi, "#592442")]
    cmap = colors.LinearSegmentedColormap.from_list(
        "thermal", [((v - lo) / (hi - lo), hx) for v, hx in grad], N=256)
    norm = colors.Normalize(lo, hi)
    curves = []
    for k, (t, ix, left, style) in enumerate(zip(MAP_TIMES, time_ix, [12, 50, 88], PROFILE_STYLES)):
        col, ls, mk = style
        curves.append(Line2D([], [], color=col, lw=1, ls=ls, marker=mk, ms=3, label=f"{t} min"))
        ax = axes_mm(fig, left, 12, 36, 27.36)
        mesh = ax.pcolormesh(edges(x), edges(y), spatial[ix], cmap=cmap, norm=norm)
        ax.set(aspect="equal", xticks=[-20, 0, 20], yticks=[-15, 0, 15])
        ax.tick_params(labelleft=k == 0, left=k == 0, length=1.8)
        if k == 0:
            ax.set_ylabel("y (mm)")
            halo = [path_effects.Stroke(linewidth=1.25, foreground="white"), path_effects.Normal()]
            for rad, line in [(5, "-"), (10, "--"), (16, "--")]:
                ax.add_patch(Circle((0, 0), rad, fill=False, ec=INK, ls=line,
                                    lw=.55, path_effects=halo))
            ax.axhline(0, ls=":", color=INK, lw=.6, path_effects=halo)
        if k == 1:
            ax.set_xlabel("x (mm)")
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color("#B8BABB")
            sp.set_linewidth(.4)
        # Tie the three time slices to the outlines, cuts and width estimates.
        ax.legend(handles=curves[-1:], loc="lower center", bbox_to_anchor=(.5, 1.03),
                  borderaxespad=0, borderpad=0, handlelength=2.2)
    cb = fig.colorbar(mesh, cax=axes_mm(fig, 126, 12, 1.9, 27.36), ticks=range(6))
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.ax.set_title("°C", size=6, pad=3)
    cb.ax.tick_params(length=1.4)
    cb.outline.set_linewidth(.35)
    fig.text(12/183, 1 - 53/168,
             "Center, r ≤ 5 mm     ·     Annulus, 10–16 mm     ·     Outer, r > 16 mm     ·     Cut, y = 0 mm",
             color=MUTED, fontsize=6)

    heading(fig, "b", "Half-peak contours", 137, 5)
    ax = axes_mm(fig, 148, 10, 31, 31)
    ax.axhline(0, ls=":", color=MUTED, lw=.55)
    for ix, (col, ls, mk) in zip(time_ix, PROFILE_STYLES):
        z = spatial[ix]
        level = .5 * z.max()
        ax.contour(x, y, z, levels=[level], colors=[col], linewidths=1.1, linestyles=[ls])
        # The peak can be off-axis. Intersect the map contour at its own level.
        cut = z[y_ix]
        half_steps = np.flatnonzero(np.diff(cut >= level))
        for j in half_steps:
            xi = x[j] + (x[j+1]-x[j]) * (level-cut[j]) / (cut[j+1]-cut[j])
            ax.plot(xi, 0, mk, ms=3, color=col)
    ax.set(xlim=(-16, 16), ylim=(-16, 16), xticks=[-15, 0, 15], yticks=[-15, 0, 15],
           xlabel="x (mm)", ylabel="y (mm)", aspect="equal")

    heading(fig, "c", "Centerline contrast", 2, 62)
    heading(fig, "d", "Normalized profiles", 47, 62)
    for left, normalize in [(13, False), (58, True)]:
        ax = axes_mm(fig, left, 66, 31.5, 31)
        if normalize:
            ax.axhline(.5, color=MUTED, ls=":", lw=.65)
        for ix, (col, ls, mk) in zip(time_ix, PROFILE_STYLES):
            profile = spatial[ix, y_ix, :]
            scale = profile.max() if normalize else 1.
            ax.plot(x, profile / scale, color=col, lw=1, ls=ls, marker=mk, ms=2, markevery=3)
        ax.set(xlim=(-25, 25), xticks=[-20, 0, 20], xlabel="x (mm)")
        if normalize:
            ax.set(ylim=(-.04, 1.06), yticks=[0, .5, 1], ylabel="Fraction of peak")
        else:
            ax.set(ylim=(-.2, 5), yticks=[0, 1, 2, 3, 4, 5], ylabel="Contrast (°C)")

    heading(fig, "e", "Centerline width", 92, 62)
    ax = axes_mm(fig, 103, 66, 31.5, 31)
    ax.errorbar(times[post], widths, yerr=[widths - width_ci[0], width_ci[1] - widths],
                lw=.9, color=MUTED, elinewidth=.8, capsize=1.8, marker="o", mfc="white", ms=2.6)
    for t, (col, _, mk) in zip(MAP_TIMES, PROFILE_STYLES):
        ax.plot(t, widths[times[post] == t], marker=mk, color=col, ms=3, zorder=4)
    ax.set(xlim=(14, 126), ylim=(10, 28), xticks=[20, 60, 120], yticks=[10, 15, 20, 25],
           xlabel="Time (min)", ylabel="FWHM (mm)")

    heading(fig, "f", "Area above threshold", 137, 62)
    ax = axes_mm(fig, 148, 66, 31.5, 31)
    cell_area = np.outer(np.diff(edges(y)), np.diff(edges(x)))
    for threshold, col, mk in [(.5, "#424967", "o"), (1., "#7B8693", "^")]:
        area = ((spatial >= threshold) * cell_area).sum(axis=(1, 2))
        ax.plot(times, area, color=col, marker=mk, ms=3, lw=1, label=f"≥{threshold:g} °C")
    ax.set(xlim=(-4, 125), ylim=(-18, 535), xticks=[0, 60, 120], yticks=[0, 200, 400],
           xlabel="Time (min)", ylabel="Area (mm²)")
    ax.legend(ncol=2, fontsize=5.5, loc="upper center", borderpad=0, columnspacing=.9)

    heading(fig, "g", "Regional contrasts", 2, 114)
    ax = axes_mm(fig, 13, 119, 31.5, 31)
    ax.axvspan(0, 20, color="#F9EBDF", zorder=0)
    for idx, (lab, col, mk, ls) in enumerate([
        ("Center", CENTER, "o", "-"), ("Annulus", ANNULUS, "s", "--"), ("Outer", OUTER, "^", ":")
    ]):
        ax.fill_between(times, *reg_ci[:, :, idx], color=col, alpha=.25, edgecolor="none")
        ax.plot(times, regional[:, idx], color=col, lw=1, ls=ls, marker=mk, ms=2.8,
                mfc="white", mec=col, mew=.65, label=lab)
    ax.set(xlim=(-4, 125), ylim=(-.25, 4.2), xticks=[0, 60, 120], yticks=[0, 1, 2, 3, 4],
           xlabel="Time (min)", ylabel="Contrast (°C)")
    ax.legend(loc="upper right", borderpad=0, fontsize=5.6, handlelength=1.5)

    heading(fig, "h", "Center ΔT by plate", 47, 114)
    p_mat, s_mat = pulse_reg[:, :, 0], sham_reg[:, :, 0]
    mat = np.vstack([v[np.argsort(-v[:, peak_ix])] for v in (p_mat, s_mat)])
    ax = axes_mm(fig, 56, 119, 22, 31)
    ax.pcolormesh(edges(times), np.arange(len(mat)+1), mat, cmap=cmap, norm=norm)
    ax.axhline(len(p_mat), color="white", lw=1.1)
    ax.set(ylim=(len(mat), 0), xticks=[0, 60, 120], xlabel="Time (min)")
    ax.set_yticks([len(p_mat)/2, len(p_mat)+len(s_mat)/2], ["Pulse", "Sham"])
    ax.tick_params(axis="y", length=0, labelsize=5.5)
    end_ax = axes_mm(fig, 80, 119, 9.5, 31)
    end_ax.spines["left"].set_visible(False)
    end_ax.axvline(0, lw=.5, color=MUTED, ls=":")
    for j, val in enumerate(mat[:, end_ix]):
        c = CENTER if j < len(p_mat) else SHAM
        end_ax.plot([0, val], [j+.5]*2, lw=.5, color=c)
        end_ax.plot(val, j+.5, "o" if j < len(p_mat) else "s", color=c, ms=2.2)
    end_ax.set(xlim=(-.15, 1.06), xticks=[0, 1], yticks=[], ylim=ax.get_ylim(), xlabel="°C")
    end_ax.set_title("120 min", pad=2, fontsize=5.5)

    heading(fig, "i", "Pulse plates", 92, 114)
    ax = axes_mm(fig, 103, 119, 31.5, 31)
    ax.scatter(p_mat[:, peak_ix], p_mat[:, end_ix], s=14, color=CENTER,
               edgecolor="white", linewidth=.5)
    ax.set(xlim=(2.99, 4.21), ylim=(.64, .98), xticks=[3.2, 3.6, 4], yticks=[.7, .8, .9],
           xlabel="20 min ΔT (°C)", ylabel="120 min ΔT (°C)")

    heading(fig, "j", "Center at 120 min", 137, 114)
    ax = axes_mm(fig, 148, 119, 31.5, 31)
    ax.set(xlim=(-.5, 1.5), ylim=(-.12, 1.36), xticks=[0, 1], xticklabels=["Sham", "Pulse"],
           yticks=[0, .5, 1], ylabel="ΔT (°C)")
    ax.axhline(0, ls=":", lw=.55, color=MUTED)
    for j, (values, col, mk) in enumerate([(s_mat[:, end_ix], SHAM, "s"), (p_mat[:, end_ix], CENTER, "o")]):
        ax.scatter(j + np.linspace(-.37, .37, len(values)), values, marker=mk, s=10,
                   facecolor="white", edgecolor=col, lw=.7, zorder=3)
        ax.hlines(values.mean(), j-.32, j+.32, color=col, lw=1.1)
    lo_e, hi_e = reg_ci[:, end_ix, 0]
    ax.text(.5, 1.31, f"{regional[end_ix, 0]:+.2f} °C\n[{lo_e:.2f}, {hi_e:.2f}]",
            ha="center", va="top", fontsize=6, color=INK)
    fig.text(2/183, 3/168,
             "Simulated plates   ·   10 per group   ·   Pulse, 0–20 min   ·   ΔT relative to baseline   ·   95% bootstrap intervals from 10,000 plate resamples",
             fontsize=5.8, color=MUTED)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--figures", action="store_true", help="Also write directly to figures/")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    plt.style.use(pf.STYLE)
    plt.rcParams.update({
        "font.size": 6.5, "axes.labelsize": 6.5, "text.color": INK,
        "axes.labelcolor": INK, "xtick.labelsize": 6, "ytick.labelsize": 6,
        "axes.labelpad": 2, "svg.hashsalt": "scifig-physics-10panel",
    })
    x, y, times, pulse, sham = load_assay(DATA)
    fig = make_figure(x, y, times, pulse, sham)
    meta = {"png": {}, "pdf": {"CreationDate": None, "ModDate": None}, "svg": {"Date": None}}
    for ext, md in meta.items():
        p = args.output_dir / f"physics-panel.{ext}"
        fig.savefig(p, dpi=300, metadata=md)
        print(f"wrote {p}")
    if args.figures:
        fig.savefig(ROOT / "figures" / "physics-panel.pdf", dpi=300, metadata=meta["pdf"])
        fig.savefig(ROOT / "figures" / "demo-spatial.png", dpi=300)
        print("updated figures/physics-panel.pdf and figures/demo-spatial.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
