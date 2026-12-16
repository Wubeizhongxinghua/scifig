#!/usr/bin/env python3
"""scifig kit: draw and audit paper-grade schematics in the scifig house style.

Library
    from scifig_kit import Fig, PALETTE
    f = Fig("en", 238, "Title", "Alt text")
    f.header("Image features", 24, 427)
    f.arrow(108, 123, 142)
    f.save("fig.en.svg")

CLI
    python3 scifig_kit.py qa fig.svg      # audit, exit 1 on failure
    python3 scifig_kit.py demo out.svg    # minimal working figure
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

W = 1000
NS = "http://www.w3.org/2000/svg"

SANS = "Arial,'Noto Sans CJK SC','Microsoft YaHei','PingFang SC',sans-serif"
MONO = "'DejaVu Sans Mono',Consolas,monospace"
SERIF = "Georgia,'Times New Roman',serif"

PALETTE = {
    "ink": "#203245", "ink2": "#536477", "wire": "#586c7c",
    "rule": "#c6d0d5", "paper": "#ffffff", "panel": "#f5f8fa",
    "blue": "#527ba0", "blue_face": "#d4e4ef", "blue_light": "#e8f1f7", "blue_side": "#a5c2d7",
    "green": "#2f796e", "mint": "#d4e8df", "leaf": "#9bc4b0",
    "rust": "#a95340", "rose": "#edc6b8", "pale": "#fbefe9",
    "amber": "#9a702f", "gold": "#e2c385", "straw": "#f8edd5",
    "lilac": "#84698f", "mauve": "#decedf", "mist": "#f2ecf4",
    "off": "#8b99a2", "ghost": "#f7f9fa",
}
P = PALETTE


def _width(text: str, size: float, mono: bool) -> float:
    w = 0.0
    for ch in str(text):
        wide = unicodedata.east_asian_width(ch) in ("W", "F")
        if wide:
            w += size
        elif mono:
            w += size * 0.60
        else:
            w += size * (0.30 if ch in "il.,:;'|!" else 0.55)
    return w


class Fig:
    def __init__(self, lang: str, height: int, title: str, desc: str, width: int = W):
        self.lang, self.width, self.height = lang, width, height
        self.root = ET.Element("svg", {
            "xmlns": NS, "viewBox": f"0 0 {width} {height}",
            "width": str(width), "height": str(height),
            "lang": lang, "role": "img", "aria-labelledby": "title desc",
        })
        ET.SubElement(self.root, "title", id="title").text = title
        ET.SubElement(self.root, "desc", id="desc").text = desc
        self.rect(0, 0, width, height, P["paper"])

    # ---------- primitives ----------
    def item(self, tag, **attrs):
        clean = {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None}
        return ET.SubElement(self.root, tag, clean)

    def rect(self, x, y, w, h, fill, stroke=None, sw=1, dash=None, rx=None):
        return self.item("rect", x=x, y=y, width=w, height=h, fill=fill,
                         stroke=stroke, stroke_width=sw if stroke else None,
                         stroke_dasharray=dash, rx=rx)

    def path(self, d, color=None, sw=1.8, fill="none", dash=None, cap="round"):
        return self.item("path", d=d, fill=fill, stroke=color or P["wire"],
                         stroke_width=sw, stroke_linecap=cap, stroke_linejoin="round",
                         stroke_dasharray=dash)

    def line(self, x1, y1, x2, y2, color=None, sw=1.0, dash=None):
        return self.item("line", x1=x1, y1=y1, x2=x2, y2=y2,
                         stroke=color or P["rule"], stroke_width=sw,
                         stroke_linecap="round", stroke_dasharray=dash)

    def text(self, x, y, s, size=17, color=None, weight=400, anchor="start",
             font="sans", italic=False, *, role="body"):
        fam = {"sans": SANS, "mono": MONO, "serif": SERIF}[font]
        el = self.item("text", x=x, y=y, font_family=fam, font_size=size,
                       font_weight=weight, text_anchor=anchor,
                       fill=color or P["ink"], font_style="italic" if italic else None)
        el.text = str(s)
        el.set("data-scifig-text-role", role)
        return el

    # ---------- grammar ----------
    def header(self, title, x=24, rule_to=976, size=21, weight=650):
        self.text(x, 32, title, size, P["ink"], weight)
        self.line(x, 45, rule_to, 45, P["rule"], 1)
        return self

    def source(self, label, x=975, y=32):
        self.text(x, y, label, 15, P["ink2"], 400, "end", "mono")

    def chevron(self, x, y, color=None, orient="right", scale=1.0):
        c = color or P["wire"]
        d = {"right": f"M{x-7*scale} {y-4*scale} l{7*scale} {4*scale} -{7*scale} {4*scale}",
             "down": f"M{x-4*scale} {y-7*scale} l{4*scale} {7*scale} {4*scale} -{7*scale}",
             "up": f"M{x-4*scale} {y+7*scale} l{4*scale} {-7*scale} {4*scale} {7*scale}",
             "left": f"M{x+7*scale} {y-4*scale} l{-7*scale} {4*scale} {7*scale} {4*scale}"}[orient]
        self.path(d, c, 1.8)

    def arrow(self, x1, y, x2, color=None, dash=None, sw=1.8, head=2):
        c = color or P["wire"]
        self.path(f"M{x1} {y} H{x2-head}", c, sw, dash=dash)
        self.chevron(x2, y, c)

    def elbow(self, x1, y1, x2, y2, color=None, dash=None, sw=1.8, r=6):
        c = color or P["wire"]
        vx, vy = x2 - 1, y2 - 1
        self.path(f"M{x1} {y1} V{vy-r} Q{x1} {vy} {x1+r} {vy} H{vx}", c, sw, dash=dash)
        self.chevron(x2, y2, c)

    def brace(self, x, y1, y2, color=None, sw=1.6, r=8):
        """Vertical rounded brace used to fan-in / fan-out without an arrowhead."""
        c = color or P["wire"]
        ym = (y1 + y2) / 2
        self.path(f"M{x} {y1} H{x+r} Q{x+2*r} {y1} {x+2*r} {y1+r} V{ym-r} "
                  f"Q{x+2*r} {ym} {x+3*r} {ym} Q{x+2*r} {ym} {x+2*r} {ym+r} "
                  f"V{y2-r} Q{x+2*r} {y2} {x+r} {y2} H{x}", c, sw)

    def plus(self, x, y, r=9, color=None, sw=1.5):
        c = color or P["wire"]
        self.item("circle", cx=x, cy=y, r=r, fill=P["paper"], stroke=c, stroke_width=sw)
        self.path(f"M{x-r/1.5} {y} H{x+r/1.5} M{x} {y-r/1.5} V{y+r/1.5}", c, 1.1)

    # ---------- motifs ----------
    def tokens(self, x, y, labels, w=21, h=27, color="blue", gap=3):
        main, face = P[color], P[color + "_light"] if color + "_light" in P else P["blue_light"]
        for i, label in enumerate(labels):
            xx = x + i * (w + gap)
            self.rect(xx, y, w, h, face, main, 1)
            self.text(xx + w / 2, y + h * 0.66, label, 13, main, 550, "middle", role="value")

    def slab(self, x, y, w=132, layers=8, thick=8, dx=22, dy=11, color="blue"):
        main = P[color]
        face = {"blue": P["blue_light"], "green": P["mint"], "rust": P["rose"]}.get(color, P["blue_light"])
        side = {"blue": "#a9c4d7", "green": P["leaf"], "rust": "#bd7a68"}.get(color, P["blue_side"])
        front = {"blue": "#bcd2e1", "green": "#b8d6c9", "rust": "#e0b3a4"}.get(color, "#bcd2e1")
        for i in range(layers):
            yy = y - i * (thick + 1)
            self.path(f"M{x} {yy} l{dx} -{dy} h{w} l-{dx} {dy} Z", main, 1, face)
            self.path(f"M{x+w} {yy} l{dx} -{dy} v{thick} l-{dx} {dy} Z", main, 1, side)
            self.rect(x, yy, w, thick, front, main, 1)

    def vector_bar(self, x, y, cells=8, w=8, h=10, color="blue"):
        main = P[color]
        for i in range(cells):
            self.rect(x, y + i * (h + 1), w, h, P["blue_light"], main, 1)

    def head_cards(self, x, y, n=5, selected=4, w=42, h=56, step=14):
        """Overlapping index cards; earlier indices stay readable in the left sliver."""
        for i in range(n):
            xx = x + i * step
            on = i == selected
            self.rect(xx, y, w, h, P["mint"] if on else P["ghost"],
                      P["green"] if on else P["rule"], 2 if on else 1)
            if on:
                self.text(xx + w / 2, y + h / 2 + 6, str(i), 17, P["green"], 650, "middle")
            else:
                self.text(xx + step / 2, y + h / 2 + 5, str(i), 14, P["off"], 400, "middle")

    def mini_table(self, x, y, w, header, rows, col_x, size=15):
        self.text(col_x[0], y - 8, header[0], 15, P["ink2"], 500)
        if len(header) > 1:
            self.text(col_x[-1], y - 8, header[-1], 15, P["ink2"], 500, "end")
        self.line(x, y, x + w, y, P["wire"], 1.4)
        for i, row in enumerate(rows):
            yy = y + 22 * (i + 1)
            self.text(col_x[0], yy, row[0], size, P["ink"], 500, font="mono")
            self.text(col_x[-1], yy, row[-1], size, P["ink2"], 500, "end", font="mono")
            self.line(x, yy + 7, x + w, yy + 7, P["rule"], 0.65)

    def prob_row(self, x, y, label, value, w=64, h=7, color="rust"):
        self.text(x, y + 5, label, 15, P["ink"], 500, font="mono")
        self.rect(x + 60, y, w, h, P["rule"])
        self.rect(x + 60, y, w * value, h, P[color])
        self.text(x + 60 + w + 40, y + 5, f"{value:.3f}", 15, P[color], 600, "end", "mono")

    def footnote(self, s, x=24, y=None, size=13):
        y = y if y is not None else self.height - 12
        self.path(f"M{x} {y-11} V{y+3}", P["rule"], 2)
        self.text(x + 7, y, s, size, P["ink2"], 400, role="note")

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        ET.indent(self.root)
        path.write_bytes(ET.tostring(self.root, encoding="utf-8", xml_declaration=True))
        return path


# ---------------- audit ----------------
FORBIDDEN = ("/home/", "/scratch/", "/mnt/", "C:\\Users\\", "hf_", "ghp_", "AKIA")
CJK = re.compile(r"[\u3000-\u30ff\u31f0-\u31ff\u3400-\u9fff\uac00-\ud7af"
                 r"\uf900-\ufaff\uff00-\uffef\U00020000-\U000323af]")


def _cjk(s: str) -> bool:
    return CJK.search(s) is not None


def qa(path, min_body=14, min_note=12):
    """Estimate text layout for kit-generated SVGs with directly positioned text."""
    tree = ET.parse(path)
    root = tree.getroot()
    vb = root.get("viewBox", f"0 0 {W} 1000").split()
    width, height = float(vb[2]), float(vb[3])
    problems, texts = [], []
    tags = {el.tag.split("}")[-1] for el in root}

    if not {"title", "desc"} <= tags:
        problems.append(("missing-metadata", "no <title>/<desc>"))

    lang = root.get("lang") or root.get("{http://www.w3.org/XML/1998/namespace}lang", "")
    english = ".en." in Path(path).name or lang.lower().split("-")[0] == "en"
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag not in {"text", "title", "desc"}:
            continue
        s = "".join(el.itertext()).strip()
        if english and _cjk(s):
            problems.append(("cjk-in-english", s))
        if tag != "text" or not s:
            continue
        size = float(el.get("font-size", 16))
        anchor = el.get("text-anchor", "start")
        font = "mono" if "Mono" in (el.get("font-family") or "") else "sans"
        x, y = float(el.get("x", 0)), float(el.get("y", 0))
        w = _width(s, size, font == "mono")
        x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        texts.append({"s": s, "box": (x0, y - size * 0.78, w, size * 0.98)})

        if x0 < -1 or x0 + w > width + 1 or y - size < -1 or y > height + 1:
            problems.append(("out-of-canvas", f"{s!r} at ({x:.0f},{y:.0f})"))
        # Untagged SVGs from older versions retain the original note-size floor.
        minimum = min_body if el.get("data-scifig-text-role") == "body" else min_note
        if size < minimum:
            problems.append(("font-too-small", f"{s!r} {size}"))
        for bad in FORBIDDEN:
            if bad in s:
                problems.append(("sensitive-string", f"{bad!r} in {s!r}"))

    for i in range(len(texts)):
        ax, ay, aw, ah = texts[i]["box"]
        for j in range(i + 1, len(texts)):
            bx, by, bw, bh = texts[j]["box"]
            ox = min(ax + aw, bx + bw) - max(ax, bx)
            oy = min(ay + ah, by + bh) - max(ay, by)
            if ox > 0.5 and oy > 0.5:
                problems.append(("text-overlap", f"{texts[i]['s']!r} x {texts[j]['s']!r}"))

    return {"file": str(path), "texts": len(texts),
            "status": "ok" if not problems else "fail", "problems": problems}


def demo(path):
    f = Fig("en", 250, "Classifying a shape",
            "An encoder extracts eight features from a pixel image. A linear classifier "
            "and softmax assign the highest probability to the triangle.")
    f.header("Image features", 24, 427)
    f.header("Shape classification", 474, 975)

    # The image and all three class probabilities are illustrative.
    for row in range(9):
        for col in range(9):
            inside = 1 <= row <= 7 and 2 * abs(col - 4) <= row - 1
            f.rect(32 + col * 10, 75 + row * 10, 9, 9,
                   P["blue"] if inside else P["blue_light"])
    f.text(77, 194, "Input image", 17, P["ink"], 550, "middle")
    f.arrow(135, 120, 171)

    f.slab(185, 146, w=106, layers=7)
    f.text(249, 194, "Encoder", 17, P["blue"], 600, "middle")
    f.arrow(327, 120, 359)
    f.vector_bar(373, 77, cells=8, w=14)
    f.text(380, 194, "8 features", 17, P["ink"], 550, "middle")
    f.arrow(405, 120, 463)

    f.rect(476, 83, 144, 74, P["pale"], P["rust"])
    f.text(548, 113, "Linear scores", 17, P["rust"], 600, "middle")
    f.text(548, 140, "+ softmax", 16, P["rust"], 500, "middle")
    f.text(548, 194, "Classifier", 17, P["ink"], 550, "middle")
    f.arrow(633, 120, 671)

    probabilities = {"Circle": .12, "Triangle": .82, "Square": .06}
    prediction = max(probabilities, key=probabilities.get)
    for i, (label, value) in enumerate(probabilities.items()):
        y = 87 + i * 33
        color = P["green"] if label == prediction else P["ink2"]
        f.text(686, y + 5, label, 16, color, 550)
        f.rect(770, y - 5, 142, 10, P["blue_light"])
        f.rect(770, y - 5, 142 * value, 10, color)
        f.text(975, y + 5, f"{value:.2f}", 16, color, 600, "end", "mono")
    f.text(830, 194, "Class probabilities", 17, P["ink"], 550, "middle")
    f.footnote(f"In this example the model predicts a {prediction.lower()} "
               f"with probability {probabilities[prediction]:.2f}.", 24, 236)
    f.save(path)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("qa"); q.add_argument("svg")
    d = sub.add_parser("demo"); d.add_argument("out")
    args = ap.parse_args(argv)

    if args.cmd == "demo":
        print(demo(args.out)); return 0
    report = qa(args.svg)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
