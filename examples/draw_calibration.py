#!/usr/bin/env python3
"""Render a bilingual workflow from the same simulation as calibration_panel.py.

The base model's training is schematic. The simulation starts with frozen logits.
Only calibration outcomes enter the loss curve and temperature fit. Test case 36
illustrates a threshold crossing. Brier scores use the entire test set.

This script generates WF-09 in English and WF-10 in Chinese. Both versions
show the calibration and test sets on separate tracks.
"""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

from calibration_panel import RAW, CAL, ALERT, simulate, sigmoid, fit_temperature
from svg_preview import render
from draw_weather import add, dot, group, label, line, rect

W, H = 1080, 342
ACCENT = "#DAAA4D"
INK, SUB, WIRE, RULE = "#203245", "#536477", "#586c7c", "#c6d0d5"
BLUE, PALE, FOG, TEAL = "#507997", "#e8f1f7", "#b4cdde", "#2f796e"


def arrow(g, path, x, y):
    line(g, path + f" M{x-7} {y-4} l7 4 -7 4", WIRE, 1.7)


def padlock(g, x, y, color):
    p = add(g, "g", transform=f"translate({x} {y})")
    line(p, "M-8 0 V-7 a8 8 0 0 1 16 0 V0", "#fff", 6)
    line(p, "M-8 0 V-7 a8 8 0 0 1 16 0 V0", color, 2.6)
    add(p, "rect", x=-13, y=-2, width=26, height=21, rx=4, fill=color, stroke="white",
        stroke_width=1.8)
    dot(p, 0, 6, 2.6, "#fff")
    line(p, "M0 6 V12", "#fff", 2.2)


def training(root, tr):
    g = group(root, "separate-training-set")
    label(g, 24, 32, tr("Train on separate data", "用独立训练集拟合模型"), 22, INK, 700, "start")
    line(g, "M24 45 H301", RULE, 1)
    label(g, 24, 75, tr("Simulated next-day rain forecasts", "模拟次日降雨预报"), 17, SUB, 450, "start")

    # Layered weather charts, with isobars and an observed precipitation symbol.
    maps = group(g, "weather-records")
    for y in (180, 169, 158):
        line(maps, f"M25 {y} l80 0 29 41 -80 0 Z", BLUE, 1.2, PALE)
    for d in ("M36 159 Q47 169 64 169 T91 176 T121 198",
              "M32 167 Q46 177 61 176 T85 184 T107 198",
              "M43 182 Q62 180 69 187 T93 198",
              "M81 159 Q84 164 100 168 T125 188"):
        line(maps, d, BLUE, 1.1)
    for x, y in [(60, 176), (91, 176), (85, 195), (102, 168)]:
        dot(maps, x, y, 3.1, "#fff", TEAL, 1.8)
    dot(maps, 88, 114, 14, ACCENT)
    for angle in range(0, 360, 45):
        line(maps, "M88 96 V92", ACCENT, 1.8, transform=f"rotate({angle} 88 114)")
    line(maps, "M47 136 a11 11 0 0 1 0 -22 a17 17 0 0 1 33 1 "
               "a11 11 0 0 1 0 21 Z", BLUE, 1.35, PALE)
    line(maps, "M42 132 Q44 134 48 134 H80 Q88 134 89 127", FOG, 2.4)
    for x in (51, 64, 77):
        line(maps, f"M{x} 141 l-4 9", BLUE, 2.2)

    model = group(g, "frozen-model")
    arrow(model, "M139 173 H178", 178, 173)
    for y in (190, 174, 158, 142):
        line(model, f"M191 {y} l23 -13 H282 l-23 13 Z", BLUE, 1.1, PALE)
        line(model, f"M191 {y} h68 v9 h-68 Z", BLUE, 1.1, FOG)
        line(model, f"M259 {y} l23 -13 v9 l-23 13 Z", BLUE, 1.1, BLUE)
    padlock(model, 266, 185, CAL)
    for x, top, bottom in [(81, tr("Past weather", "历史气象观测"), tr("and rainfall", "及降雨实况")),
                           (236, tr("Frozen model", "固定模型参数"), tr("Output logit z", "输出 logit z"))]:
        label(g, x, 249, top, 17, INK, 600)
        label(g, x, 273, bottom, 16, SUB, 450)
    line(g, "M24 293 H301", RULE, 1)
    label(g, 24, 320, tr("All three sets are disjoint.", "训练、校准和测试集互不重叠。"), 16, SUB, 450, "start")
    for y in (109, 283):
        v = 12 if y < 173 else -12
        arrow(g, f"M291 173 H305 q12 0 12 {-v} V{y+v} q0 {-v} 12 {-v} H353", 353, y)


def heading(g, title, n, y):
    label(g, 366, y, title, 22, INK, 700, "start")
    label(g, 1056, y, f"n = {n:,}", 17, SUB, 500, "end")
    line(g, f"M366 {y+13} H1056", RULE, 1)


def calibrate(root, tr, z, rain, temp):
    g = group(root, "calibration-set")
    heading(g, tr("Fit temperature T on the calibration set", "只在校准集上拟合温度参数 T"), len(z), 32)
    label(g, 401, 71, tr("Logit z", "分数 z"), 16, INK, 600)
    label(g, 481, 71, tr("Rain", "降雨"), 16, INK, 600)
    for i, (score, event) in enumerate(zip(z[:3], rain[:3])):
        y = 98 + 26*i
        line(g, f"M366 {y-19} H514", RULE, 0.9)
        label(g, 401, y, f"{score:.2f}".replace("-", "−"), 16, SUB, 450, mono=True)
        label(g, 481, y, tr("Yes", "有") if event else tr("No", "无"), 16, TEAL if event else SUB)
    arrow(g, "M531 109 H574", 574, 109)

    # Plot actual mean binary log loss against T on the calibration sample.
    chart = group(g, "calibration-log-loss")
    label(chart, 684, 70, tr("Mean log loss", "平均对数损失"), 16, INK, 600)
    def point(t):
        loss = np.mean(np.logaddexp(0, z/t) - rain*z/t)
        return 623 + 37*(t-1), 141 - (loss-.54)*470

    line(chart, "M623 79 V141 H771", WIRE, 1)
    for l in (.55, .65):
        y = 141 - (l-.54)*470
        line(chart, f"M619 {y} H771", RULE, .85, stroke_dasharray="3 4")
        label(chart, 614, y+5, f"{l:.2f}", 14, SUB, 400, "end")
    for t in (1, 3, 5):
        label(chart, point(t)[0], 159, str(t), 14, SUB, 400)
    label(chart, 789, 146, "T", 15, INK, 600)
    path = " ".join(f"{x:.2f},{y:.2f}" for x, y in map(point, np.linspace(1, 5, 101)))
    line(chart, "M"+path, TEAL, 2.2)
    x, y = point(temp)
    line(chart, f"M{x} {y} V141", TEAL, 1.3, stroke_dasharray="2 3")
    dot(chart, x, y, 4.8, "#fff", TEAL, 2.2)
    arrow(g, "M799 109 H843", 843, 109)
    padlock(g, 883, 88, CAL)
    label(g, 969, 97, f"T = {temp:.3f}", 21, CAL, 700)
    label(g, 954, 137, "p = sigmoid(z / T)", 17, INK, 450, mono=True)


def evaluate(root, tr, z, rain, temp):
    g = group(root, "independent-test-set")
    heading(g, tr("Use fixed T on the independent test set", "固定 T，在独立测试集上比较预报"), len(z), 195)
    i = 35
    label(g, 437, 236, tr("Test case 36", "测试样本 36"), 16, INK, 600)
    label(g, 437, 275, f"z = {z[i]:.3f}", 18, INK, 550, mono=True)
    label(g, 437, 312, tr("Rain observed", "实况有雨") if rain[i] else tr("No rain observed", "实况无雨"), 16, SUB, 450)
    arrow(g, "M510 269 H548", 548, 269)
    label(g, 736, 236, tr("Rain probability", "降雨概率"), 16, INK, 600)
    label(g, 960, 236, tr("Brier score (all cases)", "Brier 分数（全测试集）"), 16, INK, 600)
    line(g, "M855 221 V324", RULE, 1)
    for name, y, p, color in [(tr("Raw (T = 1)", "原始 (T = 1)"), 266, sigmoid(z), RAW),
                              (tr("Calibrated", "校准后"), 306, sigmoid(z/temp), CAL)]:
        label(g, 562, y+6, name, 16, INK, 500, "start")
        rect(g, 661, y-4, 114, 8, PALE)
        rect(g, 661, y-4, f"{114*p[i]:.3f}", 8, color)
        label(g, 840, y+6, f"{p[i]:.1%}", 17, color, 600, "end")
        if color == RAW:
            dot(g, 910, y, 5.2, color, color, 2.1)
        else:
            add(g, "rect", x=905, y=y-5, width=10, height=10, fill=color, stroke=color, stroke_width=2.1)
        label(g, 974, y+6, f"{np.mean((p-rain)**2):.4f}", 18, INK, 500, mono=True)
    x = 661 + 114*ALERT
    line(g, f"M{x} 250 V275 M{x} 297 V318", WIRE, 1.3, stroke_dasharray="3 3")
    label(g, x, 291, tr(f"{ALERT:.0%} alert", f"{ALERT:.0%} 预警线"), 14, SUB, 550)


def build(lang):
    def tr(en, zh):
        return zh if lang == "zh-CN" else en

    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(W),
        "height": str(H), "viewBox": f"0 0 {W} {H}", "lang": lang, "role": "img",
        "aria-labelledby": "title desc"})
    add(root, "title", id="title").text = tr("Calibrating next-day rain forecasts", "校准次日降雨预报")
    add(root, "desc", id="desc").text = tr(
        "The simulation starts with a trained model. Fit one temperature by minimizing log loss "
        "on independent calibration forecasts. Hold it fixed for testing. The dashed line marks "
        "the alert threshold for one example. Brier scores summarize all test cases.",
        "模拟从已训练的模型开始。在独立校准集上选择使对数损失最小的温度参数，固定后用于测试。"
        "虚线表示一条示例预报的预警阈值。Brier 分数基于测试集全部预报计算。")
    rect(root, 0, 0, W, H, "white")
    a, b, z, y = simulate()
    temp = fit_temperature(a, b)
    training(root, tr)
    calibrate(root, tr, a, b, temp)
    evaluate(root, tr, z, y, temp)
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
        target = args.out.resolve()/f"calibration-workflow.{lang}.svg"
        target.write_bytes(build(lang))
        if not args.svg_only:
            render(target, args.chrome)
        print(target)
