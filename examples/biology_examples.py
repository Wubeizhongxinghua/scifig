#!/usr/bin/env python3
"""Render a publication-grade live-cell tracking SVG schematic and a 10-panel (a–j) Nature figure.

Uses examples/data/cell-transitions-simulated.csv (8 independent wells, 483 matched cells).
"""
from __future__ import annotations

import argparse
import sys
import csv
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as DrawPath
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

DEFAULT_DATA = ROOT / "examples" / "data" / "cell-transitions-simulated.csv"

INK = "#1E2830"
MUTED = "#556470"
AXIS = "#303A42"
RULE = "#D6DEE3"
CARD = "#F8FAFB"
GRID = "#E6ECEE"

QUIET = "#3A7296"
QUIET_SOFT = "#D7E8F2"
QUIET_PALE = "#ECF5FA"
ACTIVE = "#BD573E"
ACTIVE_SOFT = "#F5DFD9"
ACTIVE_PALE = "#FCF0EC"
TEAL = "#3C8882"
AMBER = "#C48A3B"
SANS = "Arial, Helvetica, DejaVu Sans, sans-serif"


# ---------------------------------------------------------------------------
# Part 1 · Pure editorial SVG schematic (renderer-safe translucent vector cells)
# ---------------------------------------------------------------------------
def _el(parent, tag, **attrs):
    return SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None})


def _txt(parent, x, y, content, *, size=14, color=INK, weight=400, anchor="start",
         font=SANS, italic=False, role="body"):
    node = _el(parent, "text", x=x, y=y, fill=color, font_size=size, font_weight=weight,
               text_anchor=anchor, font_family=font,
               font_style="italic" if italic else None, data_scifig_text_role=role)
    node.text = str(content)
    return node


def _approx_width(text: str, size: float, bold: bool = False) -> float:
    w = 0.0
    for ch in text:
        if ch in " iIl1|.,:;!'`":
            w += 0.29
        elif ch in "()[]{}tfjr":
            w += 0.36
        elif ch in "MWm@ΔΩ":
            w += 0.82
        elif ch.isupper() or ch in "πφλ→−":
            w += 0.67
        else:
            w += 0.54
    return w * size * (1.04 if bold else 1.0)


def _txt_sub(parent, x, y, parts, *, size=14, color=INK, weight=400, anchor="start",
             font=SANS, italic=False, role="body"):
    bold = weight >= 600
    sub_size = max(10.0, size * 0.72)
    total_w = sum(_approx_width(seg, sub_size if is_sub else size, bold) for seg, is_sub in parts)
    x_start = x - total_w / 2.0 if anchor == "middle" else (x - total_w if anchor == "end" else x)
    node = _el(parent, "text", x=f"{x_start:.1f}", y=y, fill=color, font_size=size, font_weight=weight,
               text_anchor="start", font_family=font,
               font_style="italic" if italic else None, data_scifig_text_role=role)
    for idx, (seg, is_sub) in enumerate(parts):
        if is_sub:
            sp = _el(node, "tspan", dy="3.2", font_size=f"{sub_size:.1f}")
            sp.text = seg
        else:
            if idx > 0 and parts[idx - 1][1]:
                sp = _el(node, "tspan", dy="-3.2")
                sp.text = seg
            elif idx == 0:
                node.text = seg
            else:
                sp = _el(node, "tspan")
                sp.text = seg
    return node


def _organic_cell(parent, cx, cy, *, rx=21, ry=13.5, rot=0, state="quiet", dashed=False, label_txt=""):
    """Renderer-safe eukaryotic cell with layered translucent cytoplasm, nuclear envelope & chromatin."""
    col = ACTIVE if state == "active" else QUIET
    outer_fill = ACTIVE_SOFT if state == "active" else QUIET_SOFT
    inner_fill = ACTIVE_PALE if state == "active" else QUIET_PALE
    g = _el(parent, "g", transform=f"translate({cx:.1f},{cy:.1f}) rotate({rot})")
    if state == "active":
        d = (f"M{-rx*1.05:.1f} {ry*0.15:.1f} C{-rx*0.95:.1f} {-ry*0.95:.1f}, {rx*0.35:.1f} {-ry*1.12:.1f}, "
             f"{rx*1.18:.1f} {-ry*0.12:.1f} C{rx*1.05:.1f} {ry*0.88:.1f}, {rx*0.25:.1f} {ry*1.05:.1f}, "
             f"{-rx*0.35:.1f} {ry*0.82:.1f} C{-rx*0.88:.1f} {ry*0.72:.1f}, {-rx*1.12:.1f} {ry*0.52:.1f}, {-rx*1.05:.1f} {ry*0.15:.1f} Z")
    else:
        d = (f"M{-rx:.1f} 0 C{-rx:.1f} {-ry*0.92:.1f}, {rx*0.42:.1f} {-ry*1.02:.1f}, {rx:.1f} 0 "
             f"C{rx:.1f} {ry*0.92:.1f}, {-rx*0.42:.1f} {ry*1.02:.1f}, {-rx:.1f} 0 Z")
    _el(g, "path", d=d, fill=outer_fill, stroke=col, stroke_width=1.45,
        stroke_dasharray="4 3" if dashed else None)
    # Soft inner cytoplasm luminance layer
    _el(g, "ellipse", cx=-rx * 0.08, cy=-ry * 0.06, rx=rx * 0.68, ry=ry * 0.64,
        fill=inner_fill, fill_opacity="0.72")
    # Nuclear envelope + chromatin dots
    _el(g, "ellipse", cx=0, cy=0, rx=rx * 0.37, ry=ry * 0.44, fill="#FFFFFF",
        fill_opacity="0.86", stroke=col, stroke_width=0.95)
    _el(g, "circle", cx=-rx * 0.08, cy=-ry * 0.06, r=2.0, fill=col, fill_opacity="0.85")
    _el(g, "circle", cx=rx * 0.12, cy=ry * 0.10, r=1.4, fill=col, fill_opacity="0.55")
    if label_txt:
        _txt(parent, cx, cy - ry - 7, label_txt, size=12, color=col, weight=700, anchor="middle", role="value")


def build_biology_svg() -> bytes:
    W, H = 1080, 470
    root = Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": str(W), "height": str(H), "viewBox": f"0 0 {W} {H}",
        "lang": "en", "role": "img", "aria-labelledby": "title desc",
    })
    _el(root, "title", id="title").text = "Longitudinal single-cell identity tracking, intracellular activation, and QC gating"
    _el(root, "desc", id="desc").text = (
        "Three-panel biology schematic: (a) registered dual-timepoint live-cell fields of view separating "
        "matched state switches from ambiguous and lost tracks; (b) zoomed intracellular signaling cartoon "
        "converting quiet cells to polarized active cells; (c) identity-gating funnel into transition counts."
    )

    _el(root, "rect", x=0, y=0, width=W, height=H, fill="#FFFFFF")

    _el(root, "rect", x=18, y=42, width=540, height=386, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)
    _el(root, "rect", x=574, y=42, width=258, height=386, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)
    _el(root, "rect", x=848, y=42, width=214, height=386, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)

    _txt(root, 20, 30, "a", size=17, weight=700)
    _txt_sub(root, 40, 30, [("Registered live-cell identity tracking (t", False), ("0", True), (" → t", False), ("1", True), (")", False)],
             size=14.5, weight=650)
    _txt(root, 576, 30, "b", size=17, weight=700)
    _txt(root, 596, 30, "State switching (zoom)", size=14.5, weight=650)
    _txt(root, 850, 30, "c", size=17, weight=700)
    _txt(root, 870, 30, "Track QC funnel", size=14.5, weight=650)

    # =========================================================================
    # PANEL a: Registered dual-timepoint FOVs + curved fate trajectories
    # =========================================================================
    for fx, parts_f in [
        (36, [("Start (t", False), ("0", True), (")", False)]),
        (368, [("Follow-up (t", False), ("1", True), (")", False)]),
    ]:
        _txt_sub(root, fx + 86, 67, parts_f, size=14, color=INK, weight=650, anchor="middle")
        _el(root, "rect", x=fx, y=78, width=172, height=296, rx=5, fill="#FFFFFF", stroke="#BFCAD1", stroke_width=1.0)
        for gx in (fx + 43, fx + 86, fx + 129):
            _el(root, "line", x1=gx, y1=78, x2=gx, y2=374, stroke="#EEF2F4", stroke_width=0.7)
        for gy in (137, 196, 255, 314):
            _el(root, "line", x1=fx, y1=gy, x2=fx + 172, y2=gy, stroke="#EEF2F4", stroke_width=0.7)
        _el(root, "path", d=f"M{fx+10} 96 V87 H{fx+19}", fill="none", stroke=MUTED, stroke_width=1.2)

    _el(root, "line", x1=48, y1=360, x2=82, y2=360, stroke=INK, stroke_width=1.8)
    _txt(root, 65, 353, "20 µm", size=12, color=MUTED, anchor="middle", role="note")

    _organic_cell(root, 126, 120, rx=20, ry=13, rot=-8, state="quiet", label_txt="A")
    _organic_cell(root, 86, 182, rx=21, ry=13, rot=6, state="active", label_txt="B")
    _organic_cell(root, 134, 240, rx=19, ry=12, rot=-5, state="quiet", label_txt="C")
    _organic_cell(root, 96, 294, rx=20, ry=12, rot=10, state="active", label_txt="D")
    _organic_cell(root, 138, 342, rx=18, ry=12, rot=-12, state="quiet", label_txt="E")

    # Dashed ROI highlight around cell A (t1) with clean clearance above label A
    _el(root, "rect", x=416, y=88, width=60, height=56, rx=5, fill=ACTIVE_PALE, fill_opacity="0.45",
        stroke=ACTIVE, stroke_width=1.0, stroke_dasharray="3 2.5")
    _organic_cell(root, 446, 124, rx=21, ry=13, rot=5, state="active", label_txt="A")
    _organic_cell(root, 492, 186, rx=21, ry=13, rot=-6, state="active", label_txt="B")
    _organic_cell(root, 434, 244, rx=19, ry=12, rot=4, state="quiet", label_txt="C")
    _organic_cell(root, 448, 294, rx=19, ry=12, rot=8, state="active", dashed=True, label_txt="D?")
    _organic_cell(root, 502, 336, rx=18, ry=12, rot=-10, state="quiet", dashed=True, label_txt="D?")

    def track_curve(d_str, col, *, dash=None, arrow_end=None):
        _el(root, "path", d=d_str, fill="none", stroke=col, stroke_width=1.75,
            stroke_dasharray=dash, stroke_linecap="round")
        if arrow_end:
            ax, ay = arrow_end
            _el(root, "polygon", points=f"{ax-6},{ay-3.6} {ax},{ay} {ax-6},{ay+3.6}", fill=col)

    track_curve("M148 120 C236 108, 320 114, 420 124", ACTIVE, arrow_end=(422, 124))
    _txt(root, 288, 106, "Quiet → Active", size=12, color=ACTIVE, weight=650, anchor="middle", role="note")

    track_curve("M110 182 C225 178, 345 182, 466 186", MUTED, arrow_end=(468, 186))
    _txt(root, 288, 173, "Stable active", size=12, color=MUTED, anchor="middle", role="note")

    track_curve("M156 240 C240 246, 328 248, 410 244", QUIET, arrow_end=(412, 244))
    _txt(root, 288, 236, "Stable quiet", size=12, color=QUIET, anchor="middle", role="note")

    _el(root, "path", d="M118 294 H288", fill="none", stroke=AMBER, stroke_width=1.55, stroke_dasharray="4 3")
    _el(root, "circle", cx=288, cy=294, r=3.5, fill="#FFFFFF", stroke=AMBER, stroke_width=1.5)
    track_curve("M291 294 C340 292, 378 293, 424 294", AMBER, dash="4 3", arrow_end=(426, 294))
    track_curve("M291 294 C348 306, 410 324, 478 335", AMBER, dash="4 3", arrow_end=(480, 335))
    _txt(root, 288, 284, "Ambiguous split", size=12, color=AMBER, weight=650, anchor="middle", role="note")

    _el(root, "path", d="M160 342 H296", fill="none", stroke=MUTED, stroke_width=1.45, stroke_dasharray="4 3")
    _el(root, "path", d="M292 338 L300 346 M300 338 L292 346", stroke=MUTED, stroke_width=1.7, stroke_linecap="round")
    _txt(root, 250, 333, "Lost / exited FOV", size=12, color=MUTED, anchor="middle", role="note")

    # Clean bottom legend inside panel a
    _el(root, "circle", cx=48, cy=402, r=5.4, fill=QUIET_SOFT, stroke=QUIET, stroke_width=1.35)
    _txt(root, 60, 406, "Quiet state", size=12, color=INK, role="note")
    _el(root, "circle", cx=164, cy=402, r=5.4, fill=ACTIVE_SOFT, stroke=ACTIVE, stroke_width=1.35)
    _txt(root, 176, 406, "Active state", size=12, color=INK, role="note")
    _el(root, "circle", cx=288, cy=402, r=5.4, fill="#FFFFFF", stroke=AMBER, stroke_width=1.35, stroke_dasharray="2.5 2")
    _txt(root, 300, 406, "Excluded track", size=12, color=MUTED, role="note")

    # =========================================================================
    # PANEL b: Zoomed intracellular activation mechanism (luminous layered cells!)
    # =========================================================================
    _txt(root, 703, 70, "Quiet state (baseline)", size=13, color=QUIET, weight=650, anchor="middle", role="note")
    _el(root, "ellipse", cx=703, cy=132, rx=94, ry=46, fill=QUIET_SOFT, stroke=QUIET, stroke_width=1.55)
    _el(root, "ellipse", cx=698, cy=128, rx=72, ry=34, fill=QUIET_PALE, fill_opacity="0.72")
    _el(root, "rect", x=698, y=79, width=10, height=16, rx=3, fill="#FFFFFF", stroke=QUIET, stroke_width=1.25)
    _el(root, "ellipse", cx=703, cy=135, rx=38, ry=22, fill="#FFFFFF", fill_opacity="0.88", stroke=QUIET, stroke_width=1.15, stroke_dasharray="3 2")
    _txt(root, 703, 139, "Nucleus", size=12, color=QUIET, weight=600, anchor="middle", role="note")
    _el(root, "circle", cx=639, cy=132, r=11, fill="#FFFFFF", stroke=QUIET, stroke_width=1.2)
    _txt(root, 639, 136, "TF", size=12, color=QUIET, weight=700, anchor="middle", role="value")

    # Transition arrow + cue badge
    _el(root, "line", x1=703, y1=186, x2=703, y2=232, stroke=ACTIVE, stroke_width=2.1)
    _el(root, "polygon", points="698,228 703,238 708,228", fill=ACTIVE)
    _el(root, "rect", x=716, y=197, width=106, height=26, rx=4, fill=ACTIVE_SOFT, stroke=ACTIVE, stroke_width=0.9)
    _txt(root, 769, 214, "Cue + P-relay", size=12, color=ACTIVE, weight=650, anchor="middle", role="value")

    # Active polarized cell
    _txt(root, 703, 258, "Active state (polarized)", size=13, color=ACTIVE, weight=650, anchor="middle", role="note")
    _el(root, "path",
        d="M602 324 C606 278, 708 270, 798 304 C814 318, 806 352, 766 366 C704 384, 608 368, 602 324 Z",
        fill=ACTIVE_SOFT, stroke=ACTIVE, stroke_width=1.65)
    _el(root, "ellipse", cx=690, cy=324, rx=70, ry=34, fill=ACTIVE_PALE, fill_opacity="0.72")
    _el(root, "circle", cx=703, cy=270, r=5.4, fill=AMBER)
    _el(root, "rect", x=698, y=274, width=10, height=16, rx=3, fill=ACTIVE, stroke="#FFFFFF", stroke_width=0.9)
    for dy in (-10, 0, 10):
        _el(root, "path", d=f"M746 {324+dy} Q772 {318+dy} 792 {320+dy*0.5}",
            fill="none", stroke=ACTIVE, stroke_width=1.1, stroke_opacity="0.70")
    _el(root, "ellipse", cx=682, cy=328, rx=40, ry=23, fill="#FFFFFF", fill_opacity="0.88", stroke=ACTIVE, stroke_width=1.2)
    _el(root, "circle", cx=666, cy=328, r=11, fill=ACTIVE)
    _txt(root, 666, 332, "TF", size=12, color="#FFFFFF", weight=700, anchor="middle", role="value")
    _el(root, "path", d="M684 334 H708 M695 334 V320 H708", fill="none", stroke=INK, stroke_width=1.3)
    _el(root, "polygon", points="706,317 713,320 706,323", fill=INK)
    _el(root, "path", d="M703 292 Q702 306 686 316", fill="none", stroke=ACTIVE, stroke_width=1.35, stroke_dasharray="3 2")
    _txt(root, 703, 404, "Nuclear TF + remodeling", size=12, color=MUTED, anchor="middle", role="note")

    # =========================================================================
    # PANEL c: Analytical QC & identity-gating funnel
    # =========================================================================
    stages = [
        ("Segmented cells", "All objects", 82, 180, "#EEF3F6", "#8B9CA8", INK),
        ("FOV registration", "Fiducial align", 160, 160, "#E4EEF4", QUIET, QUIET),
        ("Matched tracks", "Included (483)", 238, 144, "#E0F0EC", TEAL, TEAL),
        ("Markov counts", "2×2 matrix", 318, 144, ACTIVE_SOFT, ACTIVE, ACTIVE),
    ]
    for title_s, sub_s, y0, bw, fill_s, edge_s, tcol in stages:
        bx = 955 - bw / 2
        _el(root, "rect", x=bx, y=y0, width=bw, height=52, rx=5, fill=fill_s, stroke=edge_s, stroke_width=1.25)
        _txt(root, 955, y0 + 23, title_s, size=13, color=tcol, weight=650, anchor="middle", role="note")
        _txt(root, 955, y0 + 42, sub_s, size=12, color=MUTED, anchor="middle", role="note")
    for y_top in (134, 212, 290):
        _el(root, "line", x1=955, y1=y_top, x2=955, y2=y_top + 22, stroke=MUTED, stroke_width=1.35)
        _el(root, "polygon", points=f"951,{y_top+19} 955,{y_top+26} 959,{y_top+19}", fill=MUTED)
    _txt(root, 955, 404, "Ambiguous / lost dropped", size=12, color=AMBER, weight=650, anchor="middle", role="note")

    _txt(root, 20, 454,
         "Live-cell tracking schematic (not to scale) · Only high-confidence matched identities enter well-level transition estimates",
         size=12.5, color=MUTED, role="note")
    return tostring(root, encoding="utf-8", xml_declaration=True)


# ---------------------------------------------------------------------------
# Part 2 · 10-panel (a–j) Nature double-column figure (183 × 168 mm)
# ---------------------------------------------------------------------------
def load_wells(path: Path):
    rows = []
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rows.append({
                "well": row["well"],
                "qq": int(row["quiet_to_quiet"]),
                "qa": int(row["quiet_to_active"]),
                "aq": int(row["active_to_quiet"]),
                "aa": int(row["active_to_active"]),
            })
    return rows


def axes_mm(fig, left, top, width, height):
    """Place the plotting rectangle in mm from the upper left of the page."""
    return fig.add_axes([left / 183, 1 - (top + height) / 168, width / 183, height / 168])


def heading(fig, letter, title, x, y):
    fig.text(x / 183, 1 - y / 168, letter, fontsize=9, weight="bold", va="baseline")
    fig.text((x + 4.5) / 183, 1 - y / 168, title, fontsize=7, va="baseline")


def draw_ribbon(ax, y0_lo, y0_hi, y1_lo, y1_hi, color, alpha=0.58):
    verts = [
        (0.0, y0_lo), (0.42, y0_lo), (0.58, y1_lo), (1.0, y1_lo),
        (1.0, y1_hi), (0.58, y1_hi), (0.42, y0_hi), (0.0, y0_hi),
        (0.0, y0_lo),
    ]
    codes = [
        DrawPath.MOVETO, DrawPath.CURVE4, DrawPath.CURVE4, DrawPath.CURVE4,
        DrawPath.LINETO, DrawPath.CURVE4, DrawPath.CURVE4, DrawPath.CURVE4,
        DrawPath.CLOSEPOLY,
    ]
    ax.add_patch(PathPatch(DrawPath(verts, codes), facecolor=color, edgecolor="none", alpha=alpha))


def signed_rank_p(differences):
    """Exact two-sided signed-rank test for this small, matched design."""
    d = np.asarray(differences, dtype=float)
    if d.ndim != 1 or not np.all(np.isfinite(d)):
        raise ValueError("Expected a finite vector of paired differences.")
    d = d[d != 0]
    if len(d) > 20:
        raise ValueError("The exhaustive example is intended for at most 20 nonzero pairs.")
    # Use midranks for tied magnitudes. Doubled ranks keep all sums integral.
    magnitudes = np.sort(np.abs(d))
    ranks = (1 + magnitudes.searchsorted(np.abs(d), "left")
             + magnitudes.searchsorted(np.abs(d), "right"))
    sums = np.array([0])
    for rank in ranks:
        sums = np.concatenate((sums-rank, sums+rank))
    observed = abs(np.dot(ranks, np.sign(d)))
    return np.mean(np.abs(sums) >= observed)


def make_biology_panel(data_path: Path) -> plt.Figure:
    rows = load_wells(data_path)
    wells = [r["well"] for r in rows]
    qq = np.array([r["qq"] for r in rows], float)
    qa = np.array([r["qa"] for r in rows], float)
    aq = np.array([r["aq"] for r in rows], float)
    aa = np.array([r["aa"] for r in rows], float)
    n_well = qq + qa + aq + aa
    start_q = qq + qa
    start_a = aq + aa
    end_q = qq + aq
    end_a = qa + aa

    act_start = 100.0 * start_a / n_well
    act_end = 100.0 * end_a / n_well
    delta_pp = act_end - act_start
    p_qa = 100.0 * qa / start_q
    p_aq = 100.0 * aq / start_a
    asym_pp = p_qa - p_aq

    rng = np.random.default_rng(20261211)
    boot_idx = rng.integers(0, len(rows), size=(10_000, len(rows)))
    boot_delta = delta_pp[boot_idx].mean(axis=1)
    ci_lo, ci_hi = np.quantile(boot_delta, [0.025, 0.975])

    fig = plt.figure(figsize=(183 / 25.4, 168 / 25.4), facecolor="white")

    heading(fig, "a", "Matched cell states", 2, 5)
    ax = axes_mm(fig, 12, 12, 43, 33)
    # Unit flow thickness is one matched cell. Stack stable states at the
    # outside edges, leaving the two opposing transitions to cross in the middle.
    pooled = np.array([[qq.sum(), qa.sum()], [aq.sum(), aa.sum()]], int)
    stay_q, gain, loss, stay_a = pooled.ravel()
    gap = .07 * pooled.sum()
    left, right = start_a.sum(), end_a.sum()
    top = pooled.sum() + gap
    draw_ribbon(ax, top-stay_q, top, top-stay_q, top, QUIET_SOFT, alpha=1)
    draw_ribbon(ax, 0, stay_a, 0, stay_a, ACTIVE_SOFT, alpha=1)
    draw_ribbon(ax, left+gap, top-stay_q, stay_a, right, ACTIVE, alpha=.73)
    draw_ribbon(ax, stay_a, left, right+gap, top-stay_q, QUIET, alpha=.78)
    for side, split in [(0, left), (1, right)]:
        x = 1 if side else -.045
        for lo, hi, col, lab in [(0, split, ACTIVE, "Active"), (split+gap, top, QUIET, "Quiet")]:
            ax.add_patch(Rectangle((x, lo), .045, hi-lo, facecolor=col, ec="none"))
            ax.text(1.075 if side else -.075, (lo+hi)/2, f"{lab}\n{hi-lo:.0f}",
                    ha="left" if side else "right", va="center", fontsize=6, color=col, weight="bold")
    for y, count in [(top-stay_q/2, stay_q), (stay_a/2, stay_a)]:
        ax.text(.5, y, f"{count} stayed", ha="center", va="center", fontsize=6.3)
    ax.text(0, top*1.055, "Start", ha="center", fontsize=6.2)
    ax.text(1, top*1.055, "Follow-up", ha="center", fontsize=6.2)
    ax.set(xlim=(-.06, 1.06), ylim=(0, top))
    ax.set_axis_off()

    heading(fig, "b", "Transitions by origin", 66, 5)
    ax = axes_mm(fig, 79, 12, 28, 33)
    pct = 100 * pooled / pooled.sum(axis=1, keepdims=True)
    for r in range(2):
        for c, shade in enumerate([QUIET_SOFT, ACTIVE_SOFT]):
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=shade, ec="white", lw=1.2))
            ax.text(c+.5, r+.37, f"{pct[r, c]:.1f}%", ha="center", va="center",
                    fontsize=6.8, weight="bold")
            ax.text(c+.5, r+.65, f"n = {pooled[r, c]}", ha="center", va="center", fontsize=5.7)
    ax.set(xlim=(0, 2), ylim=(2, 0), xlabel="Follow-up", ylabel="Start",
           xticks=[.5, 1.5], xticklabels=["Quiet", "Active"], yticks=[.5, 1.5], yticklabels=["Quiet", "Active"])
    ax.tick_params(length=0, pad=2)
    ax.spines[:].set_visible(False)

    heading(fig, "c", "Switches by well", 110, 5)
    ax = axes_mm(fig, 118, 12, 62, 33)
    idx = np.arange(len(rows))
    # Each dot is one switching cell, with a fixed well order for both directions.
    span_l, span_r = int(aq.max()), int(qa.max())
    xpos_n, xpos_delta = span_r+4.2, span_r+10
    for x, text, col in [(-span_l/2-.3, "A → Q", QUIET), (span_r/2+.3, "Q → A", ACTIVE),
                         (xpos_n, "All", MUTED), (xpos_delta, "Net", INK)]:
        ax.text(x, -1.05, text, ha="center", va="bottom", color=col, fontsize=6, weight="bold")
    for j in idx:
        for count, sign, col, marker in [(aq[j], -1, QUIET, "s"), (qa[j], 1, ACTIVE, "o")]:
            ax.scatter(sign*np.arange(1, count+1), np.full(int(count), j), c=col, s=8,
                       marker=marker, lw=0)
        ax.text(xpos_n, j, f"{n_well[j]:.0f}", color=MUTED, ha="center", va="center", fontsize=6)
        ax.text(xpos_delta, j, f"{qa[j]-aq[j]:+.0f}", ha="center", va="center", fontsize=6)
    ax.axvline(0, color=MUTED, lw=.5)
    ax.set(xlim=(-span_l-1, xpos_delta+2), ylim=(len(rows)-.5, -.5), xticks=[],
           yticks=idx, yticklabels=wells)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=1.8)
    fig.text(114/183, 1-51/168, "One mark per switch   ·   Net = gains − losses", fontsize=5.8, color=MUTED)

    heading(fig, "d", "Active fraction", 2, 61)
    heading(fig, "e", "Switching rates", 54, 61)
    p_val = signed_rank_p(np.round(act_end-act_start, 12))
    for start, vals, labels, hues, lim, ticks, label in [
        (13, [act_start, act_end], ["Start", "Follow-up"], [ACTIVE, ACTIVE],
         (24, 72), [30, 40, 50, 60, 70], "Active cells (%)"),
        (65, [p_qa, p_aq], ["Q → A", "A → Q"], [ACTIVE, QUIET],
         (5, 55), [10, 20, 30, 40, 50], "Of starting state (%)")
    ]:
        ax = axes_mm(fig, start, 66, 35, 30)
        ax.set(ylim=lim, yticks=ticks, ylabel=label)
        pf.paired(ax, np.column_stack(vals), labels, hues, diameter=3, summary=True)
        if start == 13:
            ax.text(.5, 68, f"Wilcoxon P = {p_val:.3f}", ha="center", fontsize=5.8)
    fig.text(17/183, 1-105.5/168, "Lines pair wells   ·   Black points and bars show mean ± SD", color=MUTED, fontsize=5.8)

    heading(fig, "f", "Fraction switching in either direction", 106, 61)
    ax = axes_mm(fig, 117, 66, 62.5, 30)
    rate = 100 * (qa+aq) / n_well
    bars = ax.bar(idx, rate, width=.68, color="#9FC6C3", edgecolor="#3C7774", lw=.55)
    ax.bar_label(bars, labels=[f"{v:.1f}" for v in rate], fontsize=5.6, padding=2)
    ax.set(xlim=(-.65, len(rows)-.35), ylim=(0, 45), yticks=[0, 10, 20, 30, 40],
           xticks=idx, xticklabels=wells, ylabel="Matched cells (%)")
    ax.tick_params(axis="x", labelsize=5.8)

    heading(fig, "g", "Baseline and change", 2, 113)
    heading(fig, "h", "Rate difference", 47, 113)
    for x, obs, values, hue in [(13, act_start, delta_pp, ACTIVE), (58, n_well, asym_pp, TEAL)]:
        ax = axes_mm(fig, x, 118, 31.5, 32)
        ax.axhline(0, color=MUTED, ls=":", lw=.6)
        ax.scatter(obs, values, s=13, color=hue, edgecolor="white", lw=.45)
        if x == 13:
            ax.set(xlim=(30, 48), ylim=(-6, 26), xticks=[30, 35, 40, 45], yticks=[0, 10, 20],
                   xlabel="Start active (%)", ylabel="Active change (pp)")
        else:
            ax.set(xlim=(56, 66), ylim=(-18, 35), xticks=[56, 60, 64], yticks=[-15, 0, 15, 30],
                   xlabel="Cells per well", ylabel="Q → A − A → Q (pp)")

    heading(fig, "i", "Change by well", 92, 113)
    ax = axes_mm(fig, 102, 118, 32.5, 32)
    ax.axvline(0, color=MUTED, ls=":", lw=.6)
    ax.hlines(idx, 0, delta_pp, color="#BCD1D4", lw=.9)
    ax.scatter(delta_pp, idx, color=np.where(delta_pp >= 0, ACTIVE, QUIET), s=10, zorder=3)
    mu_d = delta_pp.mean()
    ax.errorbar(mu_d, len(idx), xerr=[[mu_d-ci_lo], [ci_hi-mu_d]], fmt="D", color=INK,
                ms=3.7, capsize=2, lw=1)
    ax.set(xlim=(-6, 26), ylim=(len(idx)+.65, -.5), yticks=np.arange(len(idx)+1),
           yticklabels=wells+["Mean"], xticks=[0, 10, 20], xlabel="Active change (pp)")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=5.5)

    heading(fig, "j", "Mean change", 137, 113)
    ax = axes_mm(fig, 148, 118, 31.5, 32)
    counts, bins = np.histogram(boot_delta, bins=30, density=True)
    ax.bar(bins[:-1], counts, align="edge", width=np.diff(bins)*.95, color="#DC927D", lw=0)
    for boundary in [ci_lo, ci_hi]:
        ax.axvline(boundary, ls="--", color=MUTED, lw=.6, ymax=.74)
    ax.axvline(mu_d, color=INK, lw=.9, ymax=.74)
    ax.text(.5, .97, f"{mu_d:+.1f} pp\n95% CI [{ci_lo:.1f}, {ci_hi:.1f}]", ha="center",
            va="top", transform=ax.transAxes, fontsize=5.8)
    ax.set(xlim=(-4, 24), ylim=(0, counts.max()*1.45), xticks=[0, 10, 20],
           yticks=[0, .05, .1, .15], xlabel="Resampled mean (pp)", ylabel="Density")
    fig.text(2/183, 3/168,
             f"Simulated transitions   ·   {len(rows)} wells, {int(n_well.sum())} matched cells   ·   Q, quiet   ·   A, active   ·   pp, percentage points   ·   95% CI from 10,000 well resamples",
             fontsize=5.7, color=MUTED)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--figures", action="store_true", help="Also write directly to figures/")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    svg_bytes = build_biology_svg()
    svg_path = args.output_dir / "biology-schematic.svg"
    svg_path.write_bytes(svg_bytes)
    print(f"wrote {svg_path}")
    import fitz
    with fitz.open(stream=svg_bytes, filetype="svg") as doc:
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
        pix.save(args.output_dir / "biology-schematic.png")
        print(f"wrote {args.output_dir / 'biology-schematic.png'}")
        if args.figures:
            (ROOT / "figures" / "biology-schematic.svg").write_bytes(svg_bytes)
            pix.save(ROOT / "figures" / "biology-schematic.png")
            print("updated figures/biology-schematic.{svg,png}")

    plt.style.use(pf.STYLE)
    plt.rcParams.update({
        "font.size": 6.5, "axes.labelsize": 6.5, "text.color": INK,
        "axes.labelcolor": INK, "xtick.labelsize": 6, "ytick.labelsize": 6,
        "axes.labelpad": 2, "svg.hashsalt": "scifig-biology-10panel",
    })
    fig = make_biology_panel(args.data)
    meta = {"png": {}, "pdf": {"CreationDate": None, "ModDate": None}, "svg": {"Date": None}}
    for ext, md in meta.items():
        p = args.output_dir / f"biology-panel.{ext}"
        fig.savefig(p, dpi=300, metadata=md)
        print(f"wrote {p}")
    if args.figures:
        fig.savefig(ROOT / "figures" / "biology-panel.pdf", dpi=300, metadata=meta["pdf"])
        fig.savefig(ROOT / "figures" / "biology-panel.png", dpi=300)
        print("updated figures/biology-panel.{pdf,png}")
    plt.close(fig)


if __name__ == "__main__":
    main()
