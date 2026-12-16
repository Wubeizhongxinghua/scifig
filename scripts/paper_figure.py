"""Matplotlib helpers for manuscript plates. No global style changes on import."""
from pathlib import Path

import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap, to_rgb
import numpy as np

STYLE = Path(__file__).resolve().parents[1] / "assets" / "scifig-paper.mplstyle"
MM = 1 / 25.4
INK = "#231F20"
SUMMARY = "#49494A"
LINK = "#B2B4B7"
# Two related treatments and two comparators, in that order. Explicitly map labels.
RELATED = ("#5E95B3", "#87B5CC", "#8D8F92", "#DBD5D9")
ROSE = LinearSegmentedColormap.from_list(
    "rose", ["#F5F7FB", "#E4C9CB", "#CB95B5", "#B76687", "#9E4B63"]
)


def cell_ink(face):
    """Pick black or white for an opaque cell using its rendered sRGB luminance."""
    rgb = np.asarray(to_rgb(face))
    lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    return "black" if lin @ [.2126, .7152, .0722] >= .179 else "white"


def _spread(y, pitch, limit):
    """Place circles in display units, preserving y exactly. Use stable input order for ties."""
    dx = np.zeros(len(y))
    placed = []
    for i in np.argsort(y, kind="stable"):
        near = [k for k in placed if y[i] - y[k] < pitch]
        candidates = [0.]
        for k in near:
            side = np.sqrt(max(0., pitch**2 - (y[i] - y[k])**2))
            candidates.extend([dx[k] - side, dx[k] + side])
        for x in sorted(candidates, key=abs):
            if abs(x) <= limit and all(np.hypot(x - dx[k], y[i] - y[k]) >= pitch - 1.e-6
                                        for k in near):
                dx[i] = x
                break
        else:
            raise ValueError("Points would collide. Widen the axes, reduce marker size or split groups.")
        placed = near + [i]
    return dx


def paired(ax, values, labels, colors, *, diameter=3., hollow=False, summary=True):
    """Draw rows of matched units across ordered columns. NaNs break paths.

    Set final axes geometry and y limits first. Default summary is the column
    mean and sample SD of available observations. Returns x positions including NaNs.
    """
    v = np.asarray(values, dtype=float)
    if v.ndim != 2 or not v.size or v.shape[1] != len(labels) or len(colors) != len(labels):
        raise ValueError("Expected a nonempty units x groups matrix, one label and color per column.")
    if np.isinf(v).any() or not np.isfinite(diameter) or diameter <= 0 or ax.get_xscale() != "linear":
        raise ValueError("Use finite values or NaN, a positive diameter and a linear categorical x axis.")
    if ax.get_autoscaley_on():
        raise ValueError("Call ax.set_ylim before paired(), allowing space for the summary.")
    lo, hi = sorted(ax.get_ylim())
    for column in v.T:
        data = column[np.isfinite(column)]
        if not len(data):
            continue
        if data.min() < lo or data.max() > hi:
            raise ValueError("Observation outside the y limits. Expand ax.set_ylim().")
        if summary and len(data) > 1:
            sd = data.std(ddof=1)
            if data.mean() - sd < lo or data.mean() + sd > hi:
                raise ValueError("Sample SD would be clipped. Expand ax.set_ylim() or omit the summary.")
    groups = np.arange(v.shape[1])
    ax.set_xticks(groups, labels)
    ax.set_xlim(-.5, groups[-1] + .5)
    ax.figure.canvas.draw()
    pitch = (diameter + .55) * ax.figure.dpi / 72
    step = ax.bbox.width / len(groups)
    space = (.245 if summary else .44) * step - pitch / 2
    x = np.full_like(v, np.nan)
    for j in groups:
        valid = np.isfinite(v[:, j])
        points = np.column_stack([np.full(valid.sum(), j), v[valid, j]])
        py = ax.transData.transform(points)[:, 1]
        x[valid, j] = j - (.135 if summary else 0) + _spread(py, pitch, space) / step
    ax.plot(x.T, v.T, color=LINK, lw=.55, alpha=.55, zorder=1)
    for j, color in enumerate(colors):
        valid = np.isfinite(v[:, j])
        data = v[valid, j]
        ax.plot(x[valid, j], data, "o", ms=diameter, mfc="white" if hollow else color,
                mec=color if hollow else np.asarray(to_rgb(color)) * .77,
                mew=.55 if hollow else .32, zorder=2, clip_on=False)
        if summary and len(data):
            sd = np.std(data, ddof=1) if len(data) > 1 else None
            marks = ax.errorbar(j + .265, data.mean(), yerr=sd, fmt="o", color=SUMMARY,
                                ms=diameter + .9, lw=.8, capsize=2, mew=.7, zorder=3)
            # Values are range-checked above. Keep complete glyphs at exact limits.
            point, caps, bars = marks.lines
            for artist in (point, *caps, *bars):
                artist.set_clip_on(False)
    return x


def save(fig, stem, *, dpi=350):
    """Write the entire physical page and a PNG preview. No automatic cropping."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"savefig.bbox": None, "pdf.fonttype": 42, "ps.fonttype": 42,
                         "pdf.use14corefonts": False}):
        fig.savefig(str(stem) + ".pdf", dpi=600, metadata={"CreationDate": None})
        fig.savefig(str(stem) + ".png", dpi=dpi)
