#!/usr/bin/env python3
"""Render a publication-grade multi-part Michelson interferometer SVG schematic.

Three linked editorial panels without slide-deck banner titles:
  a  Optical bench layout with layered translucent optics, glow beams, and micro-dot leaders
  b  Zoomed wavefront superposition inset (constructive vs destructive phase)
  c  Detector interferogram paired with a 48-slice continuous interference fringe strip

Uses direct layered translucent vector primitives (zero url(#gradient) dependencies) so
the SVG renders identically in browsers, Illustrator, Inkscape, and PyMuPDF.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1080, 468

INK = "#1D2832"
MUTED = "#556470"
RULE = "#D6DEE3"
CARD = "#F8FAFB"
TEAL = "#257582"
RUST = "#C05640"
RUST_SOFT = "#F9E7E2"
PLUM = "#664C82"
PLUM_SOFT = "#EFEAF5"
GOLD = "#D9A44E"
SLATE = "#364654"
SANS = "Arial, Helvetica, DejaVu Sans, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"


def el(parent, tag, **attrs):
    clean = {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None}
    return SubElement(parent, tag, clean)


def txt(parent, x, y, content, *, size=14, color=INK, weight=400, anchor="start",
        font=SANS, italic=False, role="body"):
    node = el(parent, "text", x=x, y=y, fill=color, font_size=size, font_weight=weight,
              text_anchor=anchor, font_family=font,
              font_style="italic" if italic else None,
              data_scifig_text_role=role)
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


def txt_sub(parent, x, y, parts, *, size=14, color=INK, weight=400, anchor="start",
            font=SANS, italic=False, role="body"):
    """Render text with crisp <tspan> subscripts using start-anchor for cross-renderer safety."""
    bold = weight >= 600
    sub_size = max(10.0, size * 0.74)
    total_w = sum(_approx_width(seg, sub_size if is_sub else size, bold) for seg, is_sub in parts)
    x_start = x - total_w / 2.0 if anchor == "middle" else (x - total_w if anchor == "end" else x)
    node = el(parent, "text", x=f"{x_start:.1f}", y=y, fill=color, font_size=size, font_weight=weight,
              text_anchor="start", font_family=font,
              font_style="italic" if italic else None,
              data_scifig_text_role=role)
    for idx, (seg, is_sub) in enumerate(parts):
        if is_sub:
            sp = el(node, "tspan", dy="3.2", font_size=f"{sub_size:.1f}")
            sp.text = seg
        else:
            if idx > 0 and parts[idx - 1][1]:
                sp = el(node, "tspan", dy="-3.2")
                sp.text = seg
            elif idx == 0:
                node.text = seg
            else:
                sp = el(node, "tspan")
                sp.text = seg
    return node


def leader(parent, pts, *, color=MUTED, dot_r=2.3):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    el(parent, "path", d=d, fill="none", stroke=color, stroke_width=0.95,
       stroke_linecap="round", stroke_linejoin="round")
    x0, y0 = pts[0]
    el(parent, "circle", cx=x0, cy=y0, r=dot_r, fill=color)


def beam(parent, x1, y1, x2, y2, color, *, glow_w=7.5, core_w=2.0, dash=None):
    el(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
       stroke_width=glow_w, stroke_opacity=0.18, stroke_linecap="round")
    el(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
       stroke_width=core_w, stroke_linecap="round", stroke_dasharray=dash)


def arrow_head(parent, x, y, direction, color, *, filled=True, size=6.2):
    if direction == "right":
        pts = f"{x-size},{y-size*0.62} {x},{y} {x-size},{y+size*0.62}"
    elif direction == "left":
        pts = f"{x+size},{y-size*0.62} {x},{y} {x+size},{y+size*0.62}"
    elif direction == "up":
        pts = f"{x-size*0.62},{y+size} {x},{y} {x+size*0.62},{y+size}"
    else:
        pts = f"{x-size*0.62},{y-size} {x},{y} {x+size*0.62},{y-size}"
    if filled:
        el(parent, "polygon", points=pts, fill=color)
    else:
        el(parent, "polyline", points=pts, fill="none", stroke=color,
           stroke_width=1.6, stroke_linecap="round", stroke_linejoin="round")


def build_svg() -> bytes:
    root = Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": str(WIDTH), "height": str(HEIGHT),
        "viewBox": f"0 0 {WIDTH} {HEIGHT}",
        "lang": "en", "role": "img", "aria-labelledby": "title desc",
    })
    el(root, "title", id="title").text = "Michelson interferometer optical layout, wavefront superposition, and detector response"
    el(root, "desc", id="desc").text = (
        "Three-panel publication schematic: (a) orthogonal optical arms sharing a 50:50 beamsplitter cube "
        "with fixed mirror My and piezo-scanned mirror Mx; (b) zoomed constructive and destructive wave "
        "superposition; (c) cosine-squared detector power with continuous interference fringe strip."
    )

    el(root, "rect", x=0, y=0, width=WIDTH, height=HEIGHT, fill="#FFFFFF")

    # Three crisp editorial cards
    el(root, "rect", x=18, y=42, width=612, height=384, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)
    el(root, "rect", x=648, y=42, width=414, height=176, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)
    el(root, "rect", x=648, y=244, width=414, height=182, rx=7, fill=CARD, stroke=RULE, stroke_width=0.9)

    txt(root, 20, 30, "a", size=17, weight=700)
    txt(root, 40, 30, "Michelson interferometer optical bench", size=15, weight=650)
    txt(root, 650, 30, "b", size=17, weight=700)
    txt(root, 670, 30, "Wavefront superposition (zoom)", size=15, weight=650)
    txt(root, 650, 236, "c", size=17, weight=700)
    txt(root, 670, 236, "Detector interferogram & fringe strip", size=15, weight=650)

    # =========================================================================
    # PANEL a: Optical bench schematic (layered translucent optics)
    # =========================================================================
    for gx in range(44, 616, 28):
        for gy in range(66, 410, 28):
            el(root, "circle", cx=gx, cy=gy, r=0.85, fill="#D6DFE4")

    bs_x, bs_y = 282, 230
    bs_half = 31

    # Beams beneath optics
    beam(root, 146, bs_y, bs_x, bs_y, SLATE, glow_w=7.5, core_w=2.1)
    arrow_head(root, 208, bs_y, "right", SLATE, filled=True)

    beam(root, bs_x - 3.5, bs_y, bs_x - 3.5, 102, TEAL, glow_w=7.0, core_w=1.85)
    beam(root, bs_x + 3.5, 102, bs_x + 3.5, bs_y, TEAL, glow_w=4.5, core_w=1.45, dash="5 3")
    arrow_head(root, bs_x - 3.5, 152, "up", TEAL, filled=True, size=5.5)
    arrow_head(root, bs_x + 3.5, 174, "down", TEAL, filled=False, size=5.5)

    beam(root, bs_x, bs_y - 3.5, 514, bs_y - 3.5, RUST, glow_w=7.0, core_w=1.85)
    beam(root, 514, bs_y + 3.5, bs_x, bs_y + 3.5, RUST, glow_w=4.5, core_w=1.45, dash="5 3")
    arrow_head(root, 408, bs_y - 3.5, "right", RUST, filled=True, size=5.5)
    arrow_head(root, 440, bs_y + 3.5, "left", RUST, filled=False, size=5.5)

    beam(root, bs_x, bs_y, bs_x, 354, PLUM, glow_w=9.0, core_w=2.3)
    arrow_head(root, bs_x, 294, "down", PLUM, filled=True, size=5.8)

    # Sleek cylindrical laser housing (layered metallic bands — crisp in all renderers!)
    el(root, "rect", x=38, y=bs_y - 21, width=98, height=42, rx=6, fill="#354654", stroke="#1E2B34", stroke_width=1.0)
    el(root, "rect", x=40, y=bs_y - 19, width=94, height=11, rx=4, fill="#566B7C", fill_opacity="0.65")
    el(root, "rect", x=40, y=bs_y + 10, width=94, height=9, rx=3, fill="#222E38", fill_opacity="0.72")
    el(root, "rect", x=136, y=bs_y - 10, width=12, height=20, rx=2, fill="#7D8F9E", stroke="#2C3B47", stroke_width=0.9)
    el(root, "line", x1=64, y1=bs_y - 21, x2=64, y2=bs_y + 21, stroke="#6C7F8E", stroke_width=1.0)
    el(root, "circle", cx=51, cy=bs_y, r=3.5, fill=GOLD)
    txt(root, 88, bs_y + 42, "CW laser (λ)", size=14, weight=600, anchor="middle")

    # 50:50 Glass beamsplitter cube (layered translucent prism halves + specular diagonal)
    el(root, "polygon",
       points=f"{bs_x-bs_half},{bs_y-bs_half} {bs_x+bs_half},{bs_y-bs_half} {bs_x-bs_half},{bs_y+bs_half}",
       fill="#DFF0F5", fill_opacity="0.82")
    el(root, "polygon",
       points=f"{bs_x+bs_half},{bs_y-bs_half} {bs_x+bs_half},{bs_y+bs_half} {bs_x-bs_half},{bs_y+bs_half}",
       fill="#C5E0EA", fill_opacity="0.76")
    el(root, "rect", x=bs_x - bs_half, y=bs_y - bs_half, width=bs_half * 2, height=bs_half * 2,
       rx=2, fill="none", stroke="#5D8294", stroke_width=1.2)
    el(root, "line", x1=bs_x - bs_half + 2, y1=bs_y + bs_half - 2,
       x2=bs_x + bs_half - 2, y2=bs_y - bs_half + 2, stroke="#245C73", stroke_width=2.1)
    # Specular glass sheen highlight
    el(root, "line", x1=bs_x - bs_half + 6, y1=bs_y - bs_half + 6,
       x2=bs_x + 4, y2=bs_y - bs_half + 6, stroke="#FFFFFF", stroke_width=2.0, stroke_opacity="0.85", stroke_linecap="round")

    # Compensating optical plate
    el(root, "polygon",
       points=f"{bs_x+42},{bs_y+19} {bs_x+52},{bs_y+19} {bs_x+68},{bs_y-19} {bs_x+58},{bs_y-19}",
       fill="#D8ECF2", fill_opacity="0.82", stroke="#6F90A0", stroke_width=0.9)

    # Dashed zoom ROI around beamsplitter
    el(root, "rect", x=bs_x - 37, y=bs_y - 37, width=74, height=74, rx=5,
       fill="none", stroke=PLUM, stroke_width=1.05, stroke_dasharray="4 3")

    # Fixed mirror My (top) with brushed-silver backing & reflective coating
    el(root, "rect", x=bs_x - 44, y=84, width=88, height=14, rx=2, fill="#DCE3E8", stroke="#5E707D", stroke_width=0.95)
    el(root, "rect", x=bs_x - 44, y=98, width=88, height=4.5, fill="#355563")
    for hx in range(bs_x - 36, bs_x + 40, 10):
        el(root, "line", x1=hx, y1=85, x2=hx + 5, y2=97, stroke="#8E9FA9", stroke_width=0.8)
    txt_sub(root, bs_x, 74, [("Fixed mirror M", False), ("y", True)], size=14, weight=600, anchor="middle")

    # Piezo-scanned mirror Mx (right)
    el(root, "rect", x=514, y=bs_y - 44, width=4.5, height=88, fill="#355563")
    el(root, "rect", x=518.5, y=bs_y - 44, width=14, height=88, rx=2, fill="#DCE3E8", stroke="#5E707D", stroke_width=0.95)
    for hy in range(bs_y - 36, bs_y + 40, 10):
        el(root, "line", x1=520, y1=hy, x2=531, y2=hy + 5, stroke="#8E9FA9", stroke_width=0.8)
    el(root, "rect", x=535, y=bs_y - 17, width=26, height=34, rx=4, fill=RUST_SOFT, stroke=RUST, stroke_width=1.1)
    txt(root, 548, bs_y + 5, "PZ", size=12, color=RUST, weight=700, anchor="middle", role="value")
    el(root, "line", x1=526, y1=bs_y + 58, x2=568, y2=bs_y + 58, stroke=RUST, stroke_width=1.4)
    arrow_head(root, 524, bs_y + 58, "left", RUST, filled=True, size=5.0)
    arrow_head(root, 570, bs_y + 58, "right", RUST, filled=True, size=5.0)
    txt(root, 547, bs_y + 78, "Δx scan", size=12.5, color=RUST, weight=650, anchor="middle", role="value")
    txt_sub(root, 544, bs_y - 54, [("Mirror M", False), ("x", True)], size=14, weight=600, anchor="middle")

    # Focusing biconvex glass lens + Photodetector
    el(root, "ellipse", cx=bs_x, cy=322, rx=26, ry=6.5, fill="#D5EBF2", fill_opacity="0.88", stroke="#578394", stroke_width=1.0)
    el(root, "line", x1=bs_x - 14, y1=320, x2=bs_x + 14, y2=320, stroke="#FFFFFF", stroke_width=1.5, stroke_opacity="0.85", stroke_linecap="round")

    el(root, "rect", x=bs_x - 30, y=354, width=60, height=30, rx=6, fill="#354654", stroke="#1E2B34", stroke_width=1.0)
    el(root, "rect", x=bs_x - 28, y=356, width=56, height=8, rx=3, fill="#586D7E", fill_opacity="0.62")
    el(root, "rect", x=bs_x - 16, y=349, width=32, height=6, rx=2, fill=PLUM)
    el(root, "circle", cx=bs_x, cy=369, r=4.5, fill="#DFD1EE")
    txt(root, bs_x + 42, 366, "Photodetector", size=14, weight=600)
    txt(root, bs_x + 42, 384, "Recombined beam", size=12.5, color=MUTED, role="note")

    # Hairline micro-dot callouts
    leader(root, [(bs_x - 24, bs_y - 24), (212, 148), (176, 148)])
    txt(root, 170, 144, "50:50 beamsplitter", size=13, weight=600, anchor="end", role="note")
    txt(root, 170, 162, "dielectric cube", size=12, color=MUTED, anchor="end", role="note")

    leader(root, [(bs_x + 60, bs_y - 14), (368, 168), (390, 168)])
    txt(root, 396, 172, "Compensator plate", size=12.5, color=MUTED, role="note")

    txt_sub(root, bs_x + 16, 136, [("Reference arm L", False), ("y", True)], size=13, color=TEAL, weight=650, role="note")
    txt_sub(root, 422, bs_y - 18, [("Scanning arm L", False), ("x", True)], size=13, color=RUST, weight=650, anchor="middle", role="note")

    # Compact beam key (bottom-left)
    el(root, "line", x1=42, y1=368, x2=74, y2=368, stroke=SLATE, stroke_width=2.0)
    arrow_head(root, 74, 368, "right", SLATE, filled=True, size=5.0)
    txt(root, 84, 372, "Outbound wave", size=12.5, color=MUTED, role="note")
    el(root, "line", x1=42, y1=392, x2=74, y2=392, stroke=SLATE, stroke_width=1.5, stroke_dasharray="4 3")
    arrow_head(root, 44, 392, "left", SLATE, filled=False, size=5.0)
    txt(root, 84, 396, "Returning wave", size=12.5, color=MUTED, role="note")

    # =========================================================================
    # PANEL b: Wavefront superposition inset
    # =========================================================================
    def draw_wave(x0, y0, w, amp, phase, color, *, sw=1.6, dash=None):
        pts = []
        for i in range(65):
            u = i / 64.0
            xx = x0 + u * w
            yy = y0 - amp * math.sin(2 * math.pi * 2.0 * u + phase)
            pts.append(f"{xx:.1f},{yy:.1f}")
        el(root, "polyline", points=" ".join(pts), fill="none", stroke=color,
           stroke_width=sw, stroke_linecap="round", stroke_dasharray=dash)

    el(root, "rect", x=664, y=58, width=186, height=144, rx=5, fill="#FFFFFF", stroke="#E1E8EC", stroke_width=0.8)
    txt(root, 757, 78, "Constructive (Δφ = 0)", size=13, color=PLUM, weight=650, anchor="middle", role="note")
    el(root, "line", x1=678, y1=114, x2=836, y2=114, stroke="#E5EBEE", stroke_width=0.7)
    draw_wave(678, 114, 158, 12.5, 0.0, TEAL, sw=1.5)
    draw_wave(678, 114, 158, 12.5, 0.14, RUST, sw=1.4, dash="4 2")
    el(root, "line", x1=678, y1=160, x2=836, y2=160, stroke="#E5EBEE", stroke_width=0.7)
    draw_wave(678, 160, 158, 21, 0.07, PLUM, sw=2.2)
    txt_sub(root, 757, 194, [("Bright fringe (I = I", False), ("0", True), (")", False)],
            size=12, color=MUTED, anchor="middle", role="note")

    el(root, "rect", x=862, y=58, width=186, height=144, rx=5, fill="#FFFFFF", stroke="#E1E8EC", stroke_width=0.8)
    txt(root, 955, 78, "Destructive (Δφ = π)", size=13, color=SLATE, weight=650, anchor="middle", role="note")
    el(root, "line", x1=876, y1=114, x2=1034, y2=114, stroke="#E5EBEE", stroke_width=0.7)
    draw_wave(876, 114, 158, 12.5, 0.0, TEAL, sw=1.5)
    draw_wave(876, 114, 158, 12.5, math.pi, RUST, sw=1.4, dash="4 2")
    el(root, "line", x1=876, y1=160, x2=1034, y2=160, stroke=PLUM, stroke_width=2.2)
    txt(root, 955, 194, "Dark fringe (I = 0)", size=12, color=MUTED, anchor="middle", role="note")

    # =========================================================================
    # PANEL c: Detector interferogram + 48-slice smooth vector fringe strip
    # =========================================================================
    gx0, gy0, gw, gh = 714, 282, 320, 88
    # 48 crisp discrete slices for universal-renderer interference fringe strip!
    n_sl = 48
    sl_w = gw / n_sl
    for i in range(n_sl):
        u = (i + 0.5) / n_sl
        val = math.cos(math.pi * u) ** 2
        r = int(38 + val * (244 - 38))
        g = int(46 + val * (238 - 46))
        b = int(58 + val * (250 - 58))
        el(root, "rect", x=f"{gx0 + i * sl_w:.2f}", y=258, width=f"{sl_w + 0.4:.2f}", height=15,
           fill=f"#{r:02x}{g:02x}{b:02x}", stroke="none")
    el(root, "rect", x=gx0, y=258, width=gw, height=15, rx=2, fill="none", stroke="#B6C2CA", stroke_width=0.75)
    txt(root, gx0 - 8, 270, "Fringe", size=12, color=MUTED, anchor="end", role="note")

    el(root, "line", x1=gx0, y1=gy0 + 6, x2=gx0, y2=gy0 + gh, stroke=SLATE, stroke_width=1.0)
    el(root, "line", x1=gx0, y1=gy0 + gh, x2=gx0 + gw, y2=gy0 + gh, stroke=SLATE, stroke_width=1.0)
    el(root, "line", x1=gx0 + gw / 2, y1=gy0 + 6, x2=gx0 + gw / 2, y2=gy0 + gh,
       stroke="#DCE4E8", stroke_width=0.8, stroke_dasharray="3 3")

    curve_pts = []
    for i in range(97):
        u = i / 96.0
        px = gx0 + u * gw
        py = (gy0 + gh) - (gh - 12) * (math.cos(math.pi * u) ** 2)
        curve_pts.append(f"{px:.1f},{py:.1f}")
    poly_pts = f"{gx0},{gy0+gh} " + " ".join(curve_pts) + f" {gx0+gw},{gy0+gh}"
    el(root, "polygon", points=poly_pts, fill=PLUM_SOFT, fill_opacity="0.72")
    el(root, "polyline", points=" ".join(curve_pts), fill="none", stroke=PLUM,
       stroke_width=2.2, stroke_linecap="round")

    txt(root, gx0 - 8, gy0 + 14, "1.0", size=12, color=MUTED, anchor="end", role="value")
    txt(root, gx0 - 8, gy0 + gh + 3, "0.0", size=12, color=MUTED, anchor="end", role="value")
    txt(root, gx0, gy0 + gh + 16, "0", size=12, color=MUTED, anchor="middle", role="value")
    txt(root, gx0 + gw / 2, gy0 + gh + 16, "π", size=12.5, color=MUTED, anchor="middle", role="value")
    txt(root, gx0 + gw, gy0 + gh + 16, "2π", size=12, color=MUTED, anchor="middle", role="value")
    txt_sub(root, gx0 + gw / 2, gy0 + gh + 38,
            [("Phase shift, Δφ = 4πΔL / λ + φ", False), ("0", True)],
            size=12.5, color=INK, weight=550, anchor="middle", role="note")
    txt_sub(root, gx0 + gw / 2, gy0 + 32,
            [("I / I", False), ("0", True), (" = cos²(Δφ / 2)", False)],
            size=13, color=PLUM, weight=600, anchor="middle", font=SERIF, italic=True, role="value")

    txt_sub(root, 20, 452,
            [("Optical schematic (not to scale) · ΔL = L", False), ("y", True),
             (" − L", False), ("x", True),
             (" · Ideal fringe assumes matched arm return powers", False)],
            size=12.5, color=MUTED, role="note")

    return tostring(root, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--figures", action="store_true", help="Also copy to figures/")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    svg_bytes = build_svg()
    svg_path = args.output_dir / "physics-schematic.svg"
    svg_path.write_bytes(svg_bytes)
    print(f"wrote {svg_path}")

    import fitz
    with fitz.open(stream=svg_bytes, filetype="svg") as doc:
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
        png_path = args.output_dir / "physics-schematic.png"
        pix.save(png_path)
        print(f"wrote {png_path}")
        if args.figures:
            (ROOT / "figures" / "physics-schematic.svg").write_bytes(svg_bytes)
            pix.save(ROOT / "figures" / "physics-schematic.png")
            print("updated figures/physics-schematic.{svg,png}")


if __name__ == "__main__":
    main()
