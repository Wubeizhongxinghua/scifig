#!/usr/bin/env python3
"""Render a publication-grade UV–Vis chemistry SVG schematic and a 10-panel (a–j) Nature figure.

Uses examples/data/uv-visible-simulated.npz (25 ternary mixtures × 6 replicate spectra).
"""
from __future__ import annotations

import argparse
import sys
import math
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf

DEFAULT_DATA = ROOT / "examples" / "data" / "uv-visible-simulated.npz"

INK = "#1E2830"
MUTED = "#556470"
AXIS = "#303A42"
RULE = "#D6DEE3"
CARD = "#F8FAFB"
GRID = "#E6ECEE"

WATER_COL = "#3B7A9E"
WATER_SOFT = "#D8ECF5"
ETHANOL_COL = "#C67B42"
ETHANOL_SOFT = "#F6E3D2"
GLYCEROL_COL = "#4B8B77"
GLYCEROL_SOFT = "#D6ECE4"
DYE_COL = "#6B4584"
DYE_SOFT = "#EFE8F5"

M_COLORS = ("#2A6A8E", "#754188", "#BD5838")
M_MARKERS = ("s", "o", "D")
M_LINES = ("-", "--", "-.")
IDS = ("M1", "M2", "M3")
VERTICES = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, np.sqrt(3) / 2.0]])
SANS = "Arial, Helvetica, DejaVu Sans, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"


# ---------------------------------------------------------------------------
# Part 1 · Pure editorial SVG schematic (renderer-safe layered translucent primitives)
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


def _arrow(parent, x1, y1, x2, y2, color=MUTED, sw=1.5):
    _el(parent, "line", x1=x1, y1=y1, x2=x2 - 4, y2=y2, stroke=color, stroke_width=sw, stroke_linecap="round")
    _el(parent, "polygon", points=f"{x2-6},{y2-3.6} {x2},{y2} {x2-6},{y2+3.6}", fill=color)


def _interp_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = int(round(r1 + (r2 - r1) * t))
    g = int(round(g1 + (g2 - g1) * t))
    b = int(round(b1 + (b2 - b1) * t))
    return f"#{r:02x}{g:02x}{b:02x}"


def build_chemistry_svg() -> bytes:
    W, H = 1080, 468
    root = Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": str(W), "height": str(H), "viewBox": f"0 0 {W} {H}",
        "lang": "en", "role": "img", "aria-labelledby": "title desc",
    })
    _el(root, "title", id="title").text = "Ternary solvent micro-mixing, solvatochromic shell stabilization, and dual-beam UV-Vis readout"
    _el(root, "desc", id="desc").text = (
        "Three-panel chemistry schematic: (a) water, ethanol, and glycerol inlets feed a microfluidic serpentine mixer; "
        "(b) zoomed solvation shell showing polar hydrogen-bonding stabilizing the excited dye chromophore; "
        "(c) dual-beam matched blank and dye quartz cuvettes yielding a blank-corrected UV-Vis absorbance spectrum."
    )

    _el(root, "rect", x=0, y=0, width=W, height=H, fill="#FFFFFF")

    _el(root, "rect", x=18, y=42, width=326, height=384, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)
    _el(root, "rect", x=360, y=42, width=332, height=384, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)
    _el(root, "rect", x=708, y=42, width=354, height=384, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)

    _txt(root, 20, 30, "a", size=17, weight=700)
    _txt(root, 40, 30, "Ternary solvent micro-formulation", size=14.5, weight=650)
    _txt(root, 362, 30, "b", size=17, weight=700)
    _txt(root, 382, 30, "Solvatochromic shell (zoom)", size=14.5, weight=650)
    _txt(root, 710, 30, "c", size=17, weight=700)
    _txt(root, 730, 30, "Dual-beam UV–Vis readout", size=14.5, weight=650)

    # =========================================================================
    # PANEL a: Translucent glass vials + microfluidic serpentine chip
    # =========================================================================
    vials = [
        ("Water", "ε = 80.1", 110, WATER_COL, WATER_SOFT),
        ("Ethanol", "ε = 24.5", 218, ETHANOL_COL, ETHANOL_SOFT),
        ("Glycerol", "ε = 42.5", 326, GLYCEROL_COL, GLYCEROL_SOFT),
    ]
    for name, eps, cy, col, soft in vials:
        _el(root, "rect", x=54, y=cy - 35, width=18, height=7, rx=2, fill=col)
        _el(root, "rect", x=56, y=cy - 28, width=14, height=8, fill="#FFFFFF", stroke=col, stroke_width=1.0)
        _el(root, "rect", x=42, y=cy - 20, width=42, height=50, rx=6, fill="#FFFFFF", stroke=col, stroke_width=1.2)
        # Layered meniscus liquid (renderer-safe depth!)
        _el(root, "rect", x=44, y=cy - 3, width=38, height=31, rx=4, fill=soft)
        _el(root, "rect", x=44, y=cy + 12, width=38, height=16, rx=3, fill=col, fill_opacity="0.34")
        _el(root, "path", d=f"M44 {cy-3} Q63 {cy+2.5} 82 {cy-3}", fill="none", stroke=col, stroke_width=0.95)
        _el(root, "line", x1=49, y1=cy - 14, x2=49, y2=cy + 23, stroke="#FFFFFF", stroke_width=2.2, stroke_opacity="0.80", stroke_linecap="round")
        _txt(root, 94, cy - 2, name, size=14, color=INK, weight=600)
        _txt(root, 94, cy + 16, eps, size=12, color=MUTED, role="note")
        _el(root, "path", d=f"M162 {cy} H180 V218 H196", fill="none", stroke=col, stroke_width=1.6, stroke_linecap="round")

    _arrow(root, 186, 218, 208, 218, color=INK, sw=1.5)

    # Translucent PDMS microfluidic mixer chip (layered glass sheen)
    _el(root, "rect", x=210, y=132, width=118, height=172, rx=9, fill="#EAF2F5", stroke="#8BA4B0", stroke_width=1.1)
    _el(root, "rect", x=214, y=136, width=110, height=28, rx=6, fill="#FFFFFF", fill_opacity="0.52")
    serp = "M220 218 H234 V156 H252 V280 H270 V156 H288 V280 H306 V218 H320"
    _el(root, "path", d=serp, fill="none", stroke="#FFFFFF", stroke_width=6.6, stroke_linecap="round", stroke_linejoin="round")
    _el(root, "path", d=serp, fill="none", stroke="#387B87", stroke_width=3.2, stroke_linecap="round", stroke_linejoin="round")
    _el(root, "circle", cx=288, cy=190, r=16, fill=DYE_SOFT, fill_opacity="0.35", stroke=DYE_COL, stroke_width=1.2, stroke_dasharray="3 2.5")

    _txt(root, 269, 118, "Microfluidic mixer", size=14, weight=600, anchor="middle")
    _txt(root, 269, 326, "25 ternary mixtures", size=12.5, color=MUTED, anchor="middle", role="note")
    _txt_sub(root, 269, 346,
             [("f", False), ("W", True), (" + f", False), ("E", True), (" + f", False), ("G", True), (" = 1", False)],
             size=13, color=INK, anchor="middle", font=SERIF, italic=True, role="value")

    _el(root, "line", x1=304, y1=184, x2=364, y2=118, stroke=DYE_COL, stroke_width=0.95, stroke_dasharray="4 3")
    _el(root, "line", x1=304, y1=196, x2=364, y2=308, stroke=DYE_COL, stroke_width=0.95, stroke_dasharray="4 3")

    # =========================================================================
    # PANEL b: Zoomed solvation-shell molecular stabilization cartoon
    # =========================================================================
    cx, cy = 526, 202
    # Concentric translucent halo rings (pure vector depth, zero black fallback!)
    _el(root, "circle", cx=cx, cy=cy, r=112, fill="#EDF4F8", fill_opacity="0.72")
    _el(root, "circle", cx=cx, cy=cy, r=86, fill="#ECE7F4", fill_opacity="0.65")
    _el(root, "circle", cx=cx, cy=cy, r=60, fill="#F5F0FA", fill_opacity="0.80")
    _el(root, "circle", cx=cx, cy=cy, r=92, fill="none", stroke="#C4D4DC", stroke_width=0.9, stroke_dasharray="5 4")

    def hex_pts(hx, hy, r=22):
        return " ".join(f"{hx + r * math.cos(math.radians(a)):.1f},{hy + r * math.sin(math.radians(a)):.1f}"
                        for a in range(30, 390, 60))

    _el(root, "polygon", points=hex_pts(cx - 24, cy, 22), fill="#FFFFFF", stroke=DYE_COL, stroke_width=1.7)
    _el(root, "polygon", points=hex_pts(cx + 24, cy, 22), fill="#FFFFFF", stroke=DYE_COL, stroke_width=1.7)
    _el(root, "line", x1=cx - 5, y1=cy - 3, x2=cx + 5, y2=cy - 3, stroke=DYE_COL, stroke_width=1.8)
    _el(root, "line", x1=cx - 5, y1=cy + 3, x2=cx + 5, y2=cy + 3, stroke=DYE_COL, stroke_width=1.8)
    _el(root, "circle", cx=cx - 24, cy=cy, r=9.5, fill="none", stroke=DYE_COL, stroke_width=1.0, stroke_dasharray="3 2")
    _el(root, "circle", cx=cx + 24, cy=cy, r=9.5, fill="none", stroke=DYE_COL, stroke_width=1.0, stroke_dasharray="3 2")

    _el(root, "circle", cx=cx - 56, cy=cy, r=11.5, fill=WATER_COL, stroke="#FFFFFF", stroke_width=1.3)
    _txt(root, cx - 56, cy + 4.5, "D", size=12, color="#FFFFFF", weight=700, anchor="middle", role="value")
    _el(root, "circle", cx=cx + 56, cy=cy, r=11.5, fill=ETHANOL_COL, stroke="#FFFFFF", stroke_width=1.3)
    _txt(root, cx + 56, cy + 4.5, "A", size=12, color="#FFFFFF", weight=700, anchor="middle", role="value")

    _arrow(root, cx - 32, cy - 33, cx + 34, cy - 33, color=DYE_COL, sw=1.45)
    _txt_sub(root, cx, cy - 44, [("ICT (S", False), ("0", True), (" → S", False), ("1", True), (")", False)],
             size=12, color=DYE_COL, weight=650, anchor="middle", role="note")

    solv_nodes = [
        (cx - 94, cy - 68, WATER_COL, [("H", False), ("2", True), ("O", False)]),
        (cx + 94, cy - 68, ETHANOL_COL, [("EtOH", False)]),
        (cx - 92, cy + 60, GLYCEROL_COL, [("Gly", False)]),
        (cx + 92, cy + 60, ETHANOL_COL, [("EtOH", False)]),
        (cx, cy + 92, WATER_COL, [("H", False), ("2", True), ("O", False)]),
    ]
    for sx, sy, scol, sparts in solv_nodes:
        tx = cx - 44 if sx < cx - 20 else (cx + 44 if sx > cx + 20 else cx)
        ty = cy + (-12 if sy < cy else 14)
        _el(root, "line", x1=sx, y1=sy, x2=tx, y2=ty, stroke=scol, stroke_width=1.05, stroke_dasharray="3 3", stroke_opacity="0.78")
        _el(root, "circle", cx=sx, cy=sy, r=18.5, fill="#FFFFFF", stroke=scol, stroke_width=1.4)
        _txt_sub(root, sx, sy + 4.2, sparts, size=12, color=scol, weight=700, anchor="middle", role="value")

    # Bottom explanation pill inside panel b
    _el(root, "rect", x=374, y=334, width=304, height=76, rx=5, fill="#FFFFFF", stroke="#E1E8EC", stroke_width=0.8)
    _txt_sub(root, 526, 356, [("Ethanol enrichment redshifts λ", False), ("max", True)],
             size=12.5, color=INK, weight=650, anchor="middle", role="note")
    _txt_sub(root, 526, 376, [("Solvation cage tunes ΔE(S", False), ("1", True), (" − S", False), ("0", True), (")", False)],
             size=12, color=MUTED, anchor="middle", role="note")
    _txt(root, 526, 396, "520 nm (M1) → 558 nm (M3)", size=12.5, color=DYE_COL, weight=650, anchor="middle", role="value")

    # =========================================================================
    # PANEL c: Dual-beam quartz cuvettes + visible spectrum strip + curves
    # =========================================================================
    _el(root, "rect", x=724, y=118, width=34, height=68, rx=5, fill="#354654", stroke="#1E2B34", stroke_width=0.95)
    _el(root, "rect", x=726, y=120, width=30, height=12, rx=3, fill="#566B7C", fill_opacity="0.6")
    _el(root, "circle", cx=741, cy=152, r=7.0, fill="#F3C669")
    _txt(root, 741, 204, "Lamp", size=12, color=MUTED, anchor="middle", role="note")

    _el(root, "path", d="M758 152 H782 V106 H816", fill="none", stroke="#C68937", stroke_width=2.1)
    _el(root, "path", d="M782 152 V196 H816", fill="none", stroke="#C68937", stroke_width=2.1)

    # Matched blank quartz cuvette (translucent layered glass)
    _el(root, "rect", x=818, y=70, width=44, height=64, rx=3, fill="#F2F9FB", stroke="#6B8796", stroke_width=1.1)
    _el(root, "rect", x=821, y=88, width=38, height=43, rx=2, fill="#D5ECEA", fill_opacity="0.82")
    _el(root, "line", x1=825, y1=76, x2=825, y2=126, stroke="#FFFFFF", stroke_width=2.0, stroke_opacity="0.80", stroke_linecap="round")
    _el(root, "line", x1=818, y1=106, x2=862, y2=106, stroke="#D4943A", stroke_width=2.0, stroke_opacity="0.68")
    _txt(root, 874, 96, "Matched blank", size=14, weight=650)
    _txt_sub(root, 874, 115, [("Solvent only (I", False), ("0", True), (")", False)], size=12, color=MUTED, role="note")

    # Dye sample quartz cuvette
    _el(root, "rect", x=818, y=160, width=44, height=64, rx=3, fill="#F2F9FB", stroke="#6B8796", stroke_width=1.1)
    _el(root, "rect", x=821, y=178, width=38, height=43, rx=2, fill="#DECBE9", fill_opacity="0.88")
    _el(root, "rect", x=821, y=198, width=38, height=23, rx=2, fill=DYE_COL, fill_opacity="0.30")
    _el(root, "line", x1=825, y1=166, x2=825, y2=216, stroke="#FFFFFF", stroke_width=2.0, stroke_opacity="0.80", stroke_linecap="round")
    _el(root, "line", x1=818, y1=196, x2=862, y2=196, stroke=DYE_COL, stroke_width=2.0, stroke_opacity="0.72")
    _txt(root, 874, 186, "Dye sample", size=14, color=DYE_COL, weight=650)
    _txt(root, 874, 205, "Solvent + dye (I)", size=12, color=MUTED, role="note")

    # Spectrum readout box (bottom half of panel c)
    sx0, sy0, sw, sh = 748, 256, 290, 96
    _el(root, "rect", x=722, y=242, width=326, height=168, rx=5, fill="#FFFFFF", stroke="#E1E8EC", stroke_width=0.8)

    # 40-slice muted visible spectrum bar (450–650 nm, universal renderer safe!)
    stops = ["#4B6DA6", "#3E949E", "#7AA86E", "#D9A44E", "#BE5A47"]
    n_sp = 40
    sp_w = sw / n_sp
    for i in range(n_sp):
        u = i / (n_sp - 1) * (len(stops) - 1)
        k = min(int(u), len(stops) - 2)
        hx = _interp_hex(stops[k], stops[k + 1], u - k)
        _el(root, "rect", x=f"{sx0 + i * sp_w:.2f}", y=sy0 + sh + 5, width=f"{sp_w + 0.4:.2f}", height=8,
            fill=hx, fill_opacity="0.85", stroke="none")
    _el(root, "rect", x=sx0, y=sy0 + sh + 5, width=sw, height=8, rx=1.5, fill="none", stroke="#C6D0D6", stroke_width=0.6)

    _el(root, "line", x1=sx0, y1=sy0 + 8, x2=sx0, y2=sy0 + sh, stroke=AXIS, stroke_width=1.0)
    _el(root, "line", x1=sx0, y1=sy0 + sh, x2=sx0 + sw, y2=sy0 + sh, stroke=AXIS, stroke_width=1.0)

    for mu_u, amp, col, dash, tag in [
        (0.30, 0.70, M_COLORS[0], None, "M1"),
        (0.49, 0.80, M_COLORS[1], "5 3", "M2"),
        (0.68, 0.88, M_COLORS[2], "7 2 2 2", "M3"),
    ]:
        pts = []
        for i in range(85):
            u = i / 84.0
            val = amp * math.exp(-0.5 * ((u - mu_u) / 0.115) ** 2)
            pts.append(f"{sx0 + u * sw:.1f},{sy0 + sh - val * (sh - 20):.1f}")
        _el(root, "polyline", points=" ".join(pts), fill="none", stroke=col,
            stroke_width=2.0, stroke_dasharray=dash, stroke_linecap="round")
        pk_x = sx0 + mu_u * sw
        pk_y = sy0 + sh - amp * (sh - 20)
        _el(root, "circle", cx=pk_x, cy=pk_y, r=3.0, fill=col)
        _txt(root, pk_x, pk_y - 8, tag, size=12, color=col, weight=700, anchor="middle", role="value")

    _txt(root, sx0 + sw / 2, sy0 + sh + 34, "Wavelength λ (450–650 nm)", size=12.5, color=INK, anchor="middle", role="note")
    _txt(root, 736, sy0 + sh / 2, "A", size=13, color=MUTED, anchor="middle", font=SERIF, italic=True, role="value")
    _txt_sub(root, 1036, 260, [("A(λ) = −log", False), ("10", True), ("(I / I", False), ("0", True), (")", False)],
             size=12, color=DYE_COL, anchor="end", font=SERIF, italic=True, role="value")

    _txt(root, 20, 452,
         "Conceptual workflow & solvatochromic model (not to scale) · Blank matched to each ternary solvent composition",
         size=12.5, color=MUTED, role="note")
    return tostring(root, encoding="utf-8", xml_declaration=True)


# ---------------------------------------------------------------------------
# Part 2 · 10-panel (a–j) Nature double-column figure (183 × 168 mm)
# ---------------------------------------------------------------------------
def load_spectra(path: Path):
    with np.load(path, allow_pickle=False) as data:
        fractions = data["fractions"]
        wavelengths = data["wavelengths_nm"]
        spectra = data["absorbance"]
    peaks = wavelengths[spectra.argmax(axis=2)]
    amax = spectra.max(axis=2)
    return fractions, wavelengths, spectra, peaks, amax


def compute_fwhm(wavelengths: np.ndarray, spec: np.ndarray) -> float:
    idx_max = int(np.argmax(spec))
    half = spec[idx_max] / 2.0
    left_arr = np.flatnonzero(spec[:idx_max] <= half)
    right_arr = np.flatnonzero(spec[idx_max:] <= half)
    if len(left_arr) == 0 or len(right_arr) == 0:
        return np.nan
    l_i = left_arr[-1]
    r_i = idx_max + right_arr[0]
    w_l = np.interp(half, [spec[l_i], spec[l_i + 1]], [wavelengths[l_i], wavelengths[l_i + 1]])
    w_r = np.interp(half, [spec[r_i], spec[r_i - 1]], [wavelengths[r_i], wavelengths[r_i - 1]])
    return float(w_r - w_l)


def axes_mm(fig, left, top, width, height):
    """Place the plotting rectangle in mm from the upper left of the page."""
    return fig.add_axes([left / 183, 1 - (top + height) / 168, width / 183, height / 168])


def heading(fig, letter, title, x, y):
    fig.text(x / 183, 1 - y / 168, letter, fontsize=9, weight="bold", va="baseline")
    fig.text((x + 4.5) / 183, 1 - y / 168, title, fontsize=7, va="baseline")


def make_chemistry_panel(data_path: Path) -> plt.Figure:
    fractions, wavelengths, spectra, peaks, amax = load_spectra(data_path)
    mean_peaks = peaks.mean(axis=1)
    sd_peaks = peaks.std(axis=1, ddof=1)
    mean_amax = amax.mean(axis=1)
    sd_amax = amax.std(axis=1, ddof=1)
    mean_spec = spectra.mean(axis=1)
    sd_spec = spectra.std(axis=1, ddof=1)
    fwhm_mean = np.array([np.mean([compute_fwhm(wavelengths, s) for s in spectra[i]]) for i in range(len(fractions))])

    transect = np.flatnonzero(np.isclose(fractions[:, 2], 0.20))
    transect = transect[np.argsort(fractions[transect, 1])]
    sel_eth = (0.10, 0.40, 0.70)
    selections = [int(transect[np.argmin(np.abs(fractions[transect, 1] - e))]) for e in sel_eth]

    beta, *_ = np.linalg.lstsq(fractions, mean_peaks, rcond=None)
    pred_peaks = fractions @ beta
    resid = mean_peaks - pred_peaks
    r2 = 1.0 - np.sum(resid**2) / np.sum((mean_peaks - mean_peaks.mean())**2)
    rmse = float(np.sqrt(np.mean(resid**2)))

    fig = plt.figure(figsize=(183 / 25.4, 168 / 25.4), facecolor="white")
    heading(fig, "a", "Solvent volume fractions", 2, 5)
    ax = axes_mm(fig, 2, 8.5, 54, 41)
    tri_pts = fractions @ VERTICES
    triangle = np.vstack([VERTICES, VERTICES[0]])
    ax.fill(*triangle.T, facecolor="#F8FAFC", edgecolor=AXIS, lw=.55)
    for i in range(3):
        for frac in (.2, .4, .6, .8):
            ends = frac * VERTICES[i] + (1-frac) * np.delete(VERTICES, i, axis=0)
            ax.plot(*ends.T, color="#CFDADF", lw=.45)
            if i == 2:
                ax.text(ends[0, 0]-.035, ends[0, 1], f"{frac:.1f}", color=MUTED,
                        ha="right", va="center", fontsize=5.5)
    ax.plot(*tri_pts[transect].T, color=INK, lw=.9, ls="--")
    peak_cmap = LinearSegmentedColormap.from_list("peak", ["#C8E5F0", "#6794C1", "#293C6B"])
    sc = ax.scatter(*tri_pts.T, c=mean_peaks, s=18, cmap=peak_cmap, norm=Normalize(515, 565),
                    edgecolors="#253D5A", linewidths=.4, zorder=3)
    for row, tag, mk, col in zip(selections, IDS, M_MARKERS, M_COLORS):
        px, py = tri_pts[row]
        ax.scatter(px, py, s=37, marker=mk, color=col, edgecolors="white", lw=.6, zorder=4)
        ax.plot([px, px], [0, py-.028], color=col, lw=.5, ls=":")
        ax.text(px, -.035, tag, ha="center", va="top", fontsize=5.6, weight="bold", color=col)
    solvent_colors = ["#295586", "#EFB961", "#488979"]
    for (px, py), name, col in zip(VERTICES, ["Water", "Ethanol", "Glycerol"],
                                    [WATER_COL, ETHANOL_COL, GLYCEROL_COL]):
        ax.text(px, py+(.045 if py else -.055), name, color=col, weight="bold", fontsize=6.2,
                ha="center", va="bottom" if py else "top")
    ax.set(xlim=(-.15, 1.15), ylim=(-.13, 1), aspect="equal")
    ax.set_axis_off()
    cb = fig.colorbar(sc, cax=axes_mm(fig, 4, 52, 24, 1.8), orientation="horizontal",
                      ticks=[515, 540, 565])
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.outline.set_linewidth(.4)
    cb.ax.tick_params(length=1.3, labelsize=5.4, pad=1.2)
    fig.text(31/183, 1-54/168, "Mean peak (nm)", fontsize=6)

    heading(fig, "b", "Absorption spectra", 58, 5)
    ax = axes_mm(fig, 69, 11, 39, 38)
    for row, tag, col, mk, ls in zip(selections, IDS, M_COLORS, M_MARKERS, M_LINES):
        mu, sd = mean_spec[row], sd_spec[row]
        ax.fill_between(wavelengths, mu-sd, mu+sd, color=col, alpha=.24, edgecolor="none")
        ax.plot(wavelengths, mu, color=col, lw=1.05, ls=ls, label=tag)
        ax.plot(wavelengths[mu.argmax()], mu.max(), mk, ms=3.8, color=col, mec="white")
    ax.set(xlim=(450, 650), ylim=(0, 1.05), xticks=[450, 500, 550, 600, 650],
           yticks=[0, .2, .4, .6, .8, 1], xlabel="Wavelength (nm)", ylabel="Absorbance")
    ax.legend(loc="upper right", borderpad=0, fontsize=6)

    heading(fig, "c", "Mixtures ordered by mean peak wavelength", 111, 5)
    order = np.argsort(mean_peaks, kind="stable")
    rows = np.arange(len(order))
    mix = axes_mm(fig, 119, 11, 15.5, 38)
    atlas = axes_mm(fig, 136, 11, 36.5, 38)
    for axis in (mix, atlas):
        axis.set(ylim=(len(order)-.5, -.5), yticks=[])
        axis.spines["left"].set_visible(False)
        axis.tick_params(length=1.6, labelsize=5.5)
    # Exact volume fractions align with one spectrum per row. The same permutation
    # also maps the three named compositions onto their absorbance bands.
    for i, col in enumerate(solvent_colors):
        mix.text((i+.5)/3, 1.025, "WEG"[i], transform=mix.transAxes,
                 color=[WATER_COL, ETHANOL_COL, GLYCEROL_COL][i], ha="center",
                 va="bottom", fontsize=5.7, weight="bold")
        mix.barh(rows, fractions[order, i], left=fractions[order, :i].sum(axis=1), height=.93,
                 color=col, edgecolor="white", lw=.2)
    mix.set(xlim=(0, 1), xticks=[0, .5, 1], xlabel="Fraction")
    for row, tag, col in zip(selections, IDS, M_COLORS):
        pos = int(np.flatnonzero(order == row)[0])
        mix.text(-.11, pos, tag, color=col, weight="bold", va="center", ha="right", fontsize=5.7)
        atlas.plot(453, pos, marker=">", color=col, ms=3.5, clip_on=False)
    # Plot the native, equally spaced wavelength bins with a common linear scale.
    keep = (wavelengths >= 450) & (wavelengths <= 650)
    dw = (wavelengths[1] - wavelengths[0]) / 2
    im = atlas.imshow(mean_spec[order][:, keep], aspect="auto", cmap=pf.ROSE, vmin=0, vmax=1,
                      interpolation="nearest", extent=(wavelengths[keep][0]-dw,
                      wavelengths[keep][-1]+dw, len(order)-.5, -.5))
    atlas.set(xticks=[475, 525, 575, 625], xlabel="Wavelength (nm)")
    atlas.plot(mean_peaks[order], rows, ".", ms=1.9, color="white", mew=0)
    cb = fig.colorbar(im, cax=axes_mm(fig, 174.5, 11, 1.8, 38), ticks=[0, .5, 1])
    cb.ax.set_title("A", pad=2.5, fontsize=6)
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.outline.set_linewidth(.4)
    cb.ax.tick_params(length=1.5, labelsize=5.4)

    heading(fig, "d", "Normalized spectra", 2, 66)
    ax = axes_mm(fig, 13, 70, 31.5, 29)
    ax.axhline(.5, color=MUTED, ls=":", lw=.6)
    for row, col, ls in zip(selections, M_COLORS, M_LINES):
        mu = mean_spec[row]
        ax.plot(wavelengths, mu/mu.max(), color=col, lw=1, ls=ls)
    ax.set(xlim=(450, 650), ylim=(0, 1.06), xticks=[450, 550, 650], yticks=[0, .5, 1],
           xlabel="Wavelength (nm)", ylabel="Fraction of peak")

    heading(fig, "e", "Replicate peaks", 47, 66)
    ax = axes_mm(fig, 58, 70, 31.5, 29)
    for i, (row, col, mk) in enumerate(zip(selections, M_COLORS, M_MARKERS)):
        # Offset along the mixture axis only, preserving the measured wavelengths.
        ax.scatter(i+np.linspace(-.32, .32, peaks.shape[1]), peaks[row], s=7,
                   marker=mk, facecolor=col, edgecolor="white", lw=.3, zorder=3)
        ax.text(i, mean_peaks[row]+5, f"{mean_peaks[row]:.1f}", fontsize=5.5,
                color=col, ha="center", va="bottom")
    ax.set(xlim=(-.5, 2.5), ylim=(512, 571), xticks=[0, 1, 2], xticklabels=IDS,
           yticks=[520, 540, 560], ylabel="Peak (nm)")

    heading(fig, "f", "Peak position", 92, 66)
    heading(fig, "g", "Peak absorbance", 137, 66)
    eth_t = fractions[transect, 1]
    slope, _ = np.polyfit(eth_t, mean_peaks[transect], 1)
    for left, mu, sd in [(103, mean_peaks, sd_peaks), (148, mean_amax, sd_amax)]:
        ax = axes_mm(fig, left, 70, 31.5, 29)
        ax.errorbar(eth_t, mu[transect], yerr=sd[transect], fmt="-o", color=MUTED, mfc="white",
                    ms=2.7, lw=.8, elinewidth=.65, capsize=1.8)
        for row, col, mk in zip(selections, M_COLORS, M_MARKERS):
            ax.plot(fractions[row, 1], mu[row], mk, ms=3.2, mfc="white", color=col, mew=.8, zorder=4)
        ax.set(xlim=(.04, .76), xticks=[.1, .3, .5, .7], xlabel="Ethanol fraction")
        if left == 103:
            ax.set(ylim=(512, 566), yticks=[520, 540, 560], ylabel="Mean peak (nm)")
            ax.text(.08, 560, f"+{slope/10:.2f} nm per 0.1", fontsize=5.6, color=MUTED)
        else:
            ax.set(ylim=(.69, .94), yticks=[.7, .8, .9], ylabel="Absorbance")
    fig.text(141/183, 1-109/168, "Glycerol volume fraction = 0.20", fontsize=6, ha="center", color=MUTED)

    heading(fig, "h", "Bandwidth across mixtures", 2, 116)
    ax = axes_mm(fig, 13, 120, 38.5, 30)
    points = ax.scatter(mean_peaks, fwhm_mean, c=fractions[:, 2], s=15, cmap="BuGn",
                        vmin=0, vmax=.85, edgecolor="#49635F", linewidth=.45)
    ax.set(xlim=(514, 564), xticks=[520, 540, 560], ylim=(49, 61), yticks=[50, 55, 60],
           xlabel="Mean peak (nm)", ylabel="FWHM (nm)")
    cb = fig.colorbar(points, cax=axes_mm(fig, 53, 120, 1.8, 30), ticks=[.1, .4, .8])
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.outline.set_linewidth(.4)
    cb.ax.tick_params(length=1.4, labelsize=5.5)
    cb.set_label("Glycerol fraction", fontsize=6, labelpad=1.8)

    heading(fig, "i", "Linear mixture fit", 66, 116)
    ax = axes_mm(fig, 82, 120, 30, 30)
    lim = (514, 565)
    ax.plot(lim, lim, color=MUTED, ls="--", lw=.65)
    ax.scatter(pred_peaks, mean_peaks, s=10, facecolor="white", edgecolor=WATER_COL, lw=.7, zorder=3)
    for row, col, mk in zip(selections, M_COLORS, M_MARKERS):
        ax.plot(pred_peaks[row], mean_peaks[row], mk, color=col, ms=3.5, zorder=5)
    ax.text(.05, .96, f"R² = {r2:.3f}\nRMSE = {rmse:.2f} nm", transform=ax.transAxes,
            fontsize=5.5, va="top")
    ax.set(xlim=lim, ylim=lim, aspect="equal", xticks=[520, 540, 560], yticks=[520, 540, 560],
           xlabel="Fitted peak (nm)", ylabel="Observed peak (nm)")

    heading(fig, "j", "Residuals across mixtures", 119, 116)
    ax = axes_mm(fig, 131, 120, 48.5, 30)
    ax.axhline(0, color=MUTED, ls="--", lw=.65)
    ax.scatter(fractions[:, 2], resid, s=13, facecolor="white", edgecolor=GLYCEROL_COL, lw=.75)
    ax.set(xlim=(.04, .86), ylim=(-1.65, 1.65), xticks=[.1, .2, .3, .4, .5, .6, .7, .8],
           yticks=[-1, 0, 1], xlabel="Glycerol fraction", ylabel="Observed − fitted (nm)")
    fig.text(2/183, 3/168,
             "Simulated UV–Vis spectra   ·   25 mixtures × 6 spectra   ·   Bands and error bars show ±1 SD   ·   A, mean absorbance   ·   White dots, mean peak wavelength",
             fontsize=5.7, color=MUTED)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--figures", action="store_true", help="Also write directly to figures/")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    svg_bytes = build_chemistry_svg()
    svg_path = args.output_dir / "chemistry-schematic.svg"
    svg_path.write_bytes(svg_bytes)
    print(f"wrote {svg_path}")
    import fitz
    with fitz.open(stream=svg_bytes, filetype="svg") as doc:
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
        pix.save(args.output_dir / "chemistry-schematic.png")
        print(f"wrote {args.output_dir / 'chemistry-schematic.png'}")
        if args.figures:
            (ROOT / "figures" / "chemistry-schematic.svg").write_bytes(svg_bytes)
            pix.save(ROOT / "figures" / "chemistry-schematic.png")
            print("updated figures/chemistry-schematic.{svg,png}")

    plt.style.use(pf.STYLE)
    plt.rcParams.update({
        "font.size": 6.5, "axes.labelsize": 6.5, "text.color": INK,
        "axes.labelcolor": INK, "xtick.labelsize": 6, "ytick.labelsize": 6,
        "axes.labelpad": 2, "svg.hashsalt": "scifig-chemistry-10panel",
    })
    fig = make_chemistry_panel(args.data)
    meta = {"png": {}, "pdf": {"CreationDate": None, "ModDate": None}, "svg": {"Date": None}}
    for ext, md in meta.items():
        p = args.output_dir / f"chemistry-panel.{ext}"
        fig.savefig(p, dpi=300, metadata=md)
        print(f"wrote {p}")
    if args.figures:
        fig.savefig(ROOT / "figures" / "chemistry-panel.pdf", dpi=300, metadata=meta["pdf"])
        fig.savefig(ROOT / "figures" / "chemistry-panel.png", dpi=300)
        print("updated figures/chemistry-panel.{pdf,png}")
    plt.close(fig)


if __name__ == "__main__":
    main()
