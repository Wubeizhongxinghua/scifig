#!/usr/bin/env python3
"""Compare two classifiers and two ways to pool simulated center differences.

The landscapes and classifiers are schematic. All counts, rates, bands and
intervals use forest_panel.py. Each ribbon links the same center's two weights.
Its width reflects the share of a center in each weighted mean.

As in WF-09 and WF-10, the two tracks share a reading direction. The
row key identifies each center, following J9-F2. Tapered ribbons show how
each center's weight changes between the two summaries.
"""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

from svg_preview import render
from draw_weather import add, dot, group, label, line, rect
from forest_panel import BASE, CENTER, CENTERS, IMAGE, UPGRADE, effects, number, pool, simulate

W, H = 1160, 354
INK, SUB, WIRE, RULE = "#203245", "#536477", "#586c7c", "#c6d0d5"
BLUE, SKY, LEAF, SUN = "#527ba0", "#e8f1f7", "#2f796e", "#e2b65b"


def arrow(g, d, x, y):
    line(g, d + f" M{x-7} {y-4} l7 4 -7 4", WIRE, 1.6)


def images(g, y, coast):
    # Two independent test sets. Each stack has a distinct front photograph.
    s = add(g, "g", transform=f"translate(24 {y-23})")
    for i in (10, 5, 0):
        add(s, "rect", x=i, y=-i, width=69, height=52, rx=2,
            fill="#fff", stroke=BLUE, stroke_width=1)
    rect(s, 3, 3, 63, 46, SKY)
    dot(s, 47 if coast else 16, 14, 6, SUN)
    if coast:
        line(s, "M3 28 Q11 20 22 26 T46 24 Q58 21 66 26 V48 H3 Z", "none", 0, BLUE, opacity=.45)
        rect(s, 3, 29, 63, 20, BLUE)
        for x, h, w in [(48,32,12), (38,37,18), (51,43,11), (40,46,5), (32,40,12)]:
            line(s, f"M{x} {h} h{w}", "#fff", 1.1, opacity=.72)
        line(s, "M3 32 L21 29 L30 33 L33 42 L44 49 H3 Z", "none", 0, LEAF)
        line(s, "M14 30 L17 15 H23 L26 30 Z", INK, .8, "#fff")
        line(s, "M15 14 L20 10 L25 14 Z M17 16 H23 V19 H17 Z M19 30 V26 H21 V30",
             INK, .9, INK)
        line(s, "M16 22 H24", CENTER, 2.5)
    else:
        line(s, "M3 33 L17 20 L24 27 L41 9 L66 34 V49 H3 Z", "none", 0, BLUE)
        line(s, "M41 9 L32 19 L38 16 L42 20 L44 17 L51 19 Z", "none", 0, "#fff")
        line(s, "M3 30 Q17 32 31 37 Q46 28 66 26 V49 H3 Z", "none", 0, LEAF)
        line(s, "M32 37 Q56 38 39 42 Q26 45 53 49 H30 Q21 44 35 42 Q50 39 32 37",
             "none", 0, SKY)
        for x, h in [(12, 14), (20, 9), (57, 15), (50, 10)]:
            line(s, f"M{x} 41 v-5 m-4 1 l4 {-h} 4 {h} Z", INK, .9, INK)


def classifier(g, y, color):
    p = add(g, "g", transform=f"translate(163 {y})")
    for side in range(4):
        contacts = add(p, "g", transform=f"rotate({90*side})")
        for i in range(-15, 16, 6):
            line(contacts, f"M{i} -21 v-6", WIRE, 1.65)
    add(p, "rect", x=-22, y=-22, width=44, height=44, rx=5,
        stroke=color, stroke_width=1.6, fill="#fff")
    add(p, "rect", x=-19, y=-19, width=38, height=38, rx=3, fill=color, opacity=.12)
    layers = [(-12, (-9, 0, 9)), (0, (-13, -4, 4, 13)), (12, (-6, 6))]
    for (x, a), (z, b) in zip(layers, layers[1:]):
        for u in a:
            for v in b:
                line(p, f"M{x} {u} L{z} {v}", color, .95, opacity=.76)
    for x, nodes in layers:
        for v in nodes:
            dot(p, x, v, 2.35, "#fff", color, 1.35)


def example(root, tr, n, base, upgrade):
    g = group(root, "independent-image-sets")
    label(g, 24, 71, tr("Center 01", "中心 01"), 17, INK, 650, "start")
    label(g, 319, 71, tr("Errors / images", "错分数 / 图像数"), 16, SUB, 450, "end")
    line(g, "M24 191 H316", RULE, 1, stroke_dasharray="4 5")
    for i, (name, y, color, errors) in enumerate([
            (tr("Baseline", "原版"), 119, BASE, base), (tr("Upgrade", "新版"), 239, UPGRADE, upgrade)]):
        s = group(g, "upgrade" if i else "baseline")
        images(s, y, i)
        arrow(s, f"M111 {y} H128", 128, y)
        classifier(s, y, color)
        label(s, 163, y+52, name, 17, INK, 600)
        arrow(s, f"M197 {y} H217", 217, y)
        label(s, 269, y-5, f"{errors:,} / {n:,}", 16, SUB, 450)
        label(s, 269, y+21, f"{errors/n:.2%}", 21, INK, 650)
    line(g, "M320 239 H325 Q335 239 335 229 V129 Q335 119 325 119 H320", WIRE, 1.6)
    arrow(g, "M326 119 Q335 119 335 110 Q335 98 345 98 H359", 359, 98)


def differences(root, tr, delta):
    g = group(root, "center-differences")
    label(g, 368, 71, tr("Upgrade − baseline (pp)", "新版 − 原版（百分点）"), 16, SUB, 450, "start")

    def x(t):
        return round(496 + 15*t, 2)

    add(g, "rect", x=365, y=86, width=205, height=23, fill=BLUE, opacity=.1)
    line(g, f"M{x(0)} 83 V273", WIRE, 1, stroke_dasharray="3 4")
    for i, (key, d) in enumerate(zip(CENTERS, delta)):
        y = 98 + 18*i
        label(g, 380, y+5, key, 15, INK if not i else SUB, 650 if not i else 450, mono=True)
        line(g, f"M{x(0)} {y} H{x(d)}", BLUE if not i else RULE, 2.3)
        dot(g, x(d), y, 4, BLUE, BLUE, 1.7)
    label(g, 532, 103, number(delta[0]), 15, INK, 650)
    line(g, "M399 273 H567", WIRE, 1)
    for t in (-6, -3, 0, 3):
        line(g, f"M{x(t)} 273 v4", WIRE, 1)
        label(g, x(t), 295, number(t, 0), 15, SUB, 450)
    for y, sign in ((102, -1), (242, 1)):
        arrow(g, f"M575 172 H584 q11 0 11 {11*sign} V{y-11*sign} q0 {11*sign} 11 {11*sign} H616",
              616, y)


def weights(root, tr, by_image, equal):
    g = group(root, "center-weight-comparison")
    left, width = 627, 249
    top, bottom = [np.round(left + width*np.r_[0., np.cumsum(a)], 2) for a in (by_image, equal)]
    for i, key in enumerate(CENTERS):
        a, b = top[i:i+2]
        c, d = bottom[i:i+2]
        band = group(g, "weight-" + key)
        add(band, "title").text = tr(
            f"Center {key}, by image count {by_image[i]:.1%}, by center {equal[i]:.1%}",
            f"中心 {key}，按图像数加权 {by_image[i]:.1%}，各中心等权 {equal[i]:.1%}")
        line(band, f"M{a} 111 H{b} C{b} 165 {d} 165 {d} 209 V233 H{c} V209 C{c} 165 {a} 165 {a} 111 Z",
             "#fff", 1.3, BLUE, fill_opacity=.46 if not i else .16 + .06*(i%2))
        for start, end, y, color in ((a, b, 102, IMAGE), (c, d, 242, CENTER)):
            add(band, "rect", x=start, y=y-9, width=round(end-start, 2), height=18, fill=color,
                stroke="#fff", stroke_width=1, fill_opacity=1 if not i else .52+.16*(i%2))
        label(band, (c+d)/2, 226, key, 14, INK, 650 if not i else 450, mono=True)
    for y, title, w, color in [
            (71, tr("Per image", "按图像数加权"), by_image, IMAGE),
            (286, tr("Per center", "各中心等权"), equal, CENTER)]:
        label(g, left, y, title, 17, INK, 600, "start")
        label(g, left+width, y, tr(f"Center 01 · {w[0]:.1%}", f"中心 01 · {w[0]:.1%}"), 16, color, 650, "end")
    for y in (102, 242):
        arrow(g, f"M884 {y} H914", 914, y)


def pooled(root, delta, variance, by_image, equal):
    g = group(root, "pooled-estimates")

    def x(t):
        return round(1095 + 41*t, 2)

    line(g, f"M{x(0)} 84 V158 M{x(0)} 191 V260", WIRE, 1.2, stroke_dasharray="3 4")
    for y, w, color in ((102, by_image, IMAGE), (242, equal, CENTER)):
        mean, lo, hi = pool(delta, variance, w)
        label(g, 1031, 71 if y == 102 else 286, f"{number(mean)}  ({number(lo)}, {number(hi)})", 18, INK, 600)
        line(g, f"M{x(lo)} {y} L{x(mean)} {y-10} L{x(hi)} {y} L{x(mean)} {y+10} Z",
             color, 2, color)
        line(g, f"M{x(mean)} {y-9} v18", "#fff", 1.6)
    line(g, "M931 158 H1136", WIRE, 1)
    for t in range(-4, 2):
        line(g, f"M{x(t)} 158 v4", WIRE, 1)
        label(g, x(t), 181, number(t, 0), 15, SUB, 450)


def build(lang):
    def tr(en, zh):
        return zh if lang == "zh-CN" else en

    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(W),
        "height": str(H), "viewBox": f"0 0 {W} {H}", "lang": lang, "role": "img",
        "aria-labelledby": "title desc"})
    add(root, "title", id="title").text = tr("Pooling changes in image classification error",
                                             "汇总图像分类错误率的变化")
    add(root, "desc", id="desc").text = tr(
        "Each simulated center compares two classifiers on independent sets of equal size. "
        "Widths show each center’s share under image weighting and equal center weighting. "
        "Diamonds span normal 95% confidence intervals for fixed centers. Vertical bars mark means.",
        "各模拟中心用等量、独立的两组图像比较分类器。色带两端宽度表示按图像数加权和各中心等权时的权重。"
        "菱形两端为固定这些中心时按正态近似计算的 95% 置信区间，竖线表示汇总差值。")
    rect(root, 0, 0, W, H, "#fff")
    for x, end, title in [
            (24, 319, tr("Image classification", "图像分类")),
            (368, 568, tr("Error rate change", "各中心错误率差值")),
            (627, 876, tr("Center weights", "各中心权重")),
            (925, 1136, tr("Pooled Δ (95% CI)", "汇总差值（95% CI）"))]:
        label(root, x, 32, title, 21, INK, 700, "start")
        line(root, f"M{x} 45 H{end}", RULE, 1)
    n, base, upgrade = simulate()
    delta, variance = effects(n, base, upgrade)
    by_image, equal = n/n.sum(), np.ones(len(n))/len(n)
    example(root, tr, n[0], base[0], upgrade[0])
    differences(root, tr, delta)
    weights(root, tr, by_image, equal)
    pooled(root, delta, variance, by_image, equal)
    line(root, "M24 311 H1136", RULE, 1)
    label(root, 24, 337, tr(f"Simulation · {len(n)} centers · {n.sum():,} independent images per version",
                             f"模拟数据 · {len(n)} 个中心 · 每个版本独立测试 {n.sum():,} 张图像"),
          16, SUB, 450, "start")
    label(root, 1136, 337, tr("Negative Δ favors the upgrade (pp = percentage points).",
                               "差值以百分点计，负值表示新版错误率更低。"), 16, SUB, 450, "end")
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg-only", action="store_true")
    parser.add_argument("--chrome", help="Path to a Chrome or Chromium executable")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "zh-CN"):
        target = args.out.resolve()/f"forest-workflow.{lang}.svg"
        target.write_bytes(build(lang))
        if not args.svg_only:
            render(target, args.chrome)
        print(target)
