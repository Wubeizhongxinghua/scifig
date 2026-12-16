"""Bilingual schematic of the clock and trigger views in pulse_panel.py.

As in WF-09 and WF-10, individual examples are shown apart from the aggregate.
Four trials illustrate the shift. Both averages use all 64 trials.
Run with --svg-only for editable output without a browser.
"""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

from draw_weather import add, group, label, line, rect, dot
from svg_preview import render
from pulse_panel import CLOCK, EVENT, ROWS, simulate

W, H = 1136, 388
INK, SECONDARY, GRAY = "#203342", "#536674", "#C5D0D7"


def trace(g, x, y, values, width, scale, color, weight=2):
    step = width / (len(values)-1)
    points = " ".join(f"{x+i*step:.2f},{y-scale*v:.2f}" for i, v in enumerate(values))
    line(g, "M"+points, color, weight)


def arrow(g, x, y, x2):
    dx = 6 if x2 > x else -6
    line(g, f"M{x} {y}H{x2}m{-dx} -4l{dx} 4 {-dx} 4", SECONDARY, 1.8)


def build(lang):
    def tr(en, zh):
        return zh if lang == "zh-CN" else en

    t, delay, original, aligned = simulate()
    select = [ROWS[i] for i in (0, 2, 4, 5)]
    root = ET.Element("svg", dict(width=str(W), height=str(H), viewBox=f"0 0 {W} {H}",
                          xmlns="http://www.w3.org/2000/svg", lang=lang))
    add(root, "title").text = tr("Averaging 64 simulated pulses", "64 条模拟脉冲的对齐与平均")
    add(root, "desc").text = tr("For four example trials, move the trigger to zero. Compare both means on the full set.",
                                "以四条记录演示将触发点移到零时刻，再用全部记录比较两种平均曲线。")
    rect(root, 0, 0, W, H, "white")
    g = group(root, "stage-headings")
    for x, end, title in [(20, 282, tr("Clock time", "按时钟记录")),
                          (315, 508, tr("Shift by trigger", "按触发时刻平移")),
                          (540, 769, tr("Aligned signals", "将触发点对齐到零")),
                          (807, 1116, tr("Mean of all 64 trials", "用全部 64 条记录求平均"))]:
        label(g, x, 32, title, 20, INK, 650, "start")
        line(g, f"M{x} 45H{end}", GRAY)
    label(g, 280, 32, tr("4 of 64", "示例 4 条"), 15, SECONDARY, 500, "end")
    for x in [159, 639, 411]:
        line(g, f"M{x} 66V324", GRAY, 1.1, stroke_dasharray="4 5")
    for row, y in zip(select, (102, 172, 242, 312)):
        g = group(root, "trial-"+str(row+1))
        label(g, 22, y+5, f"{row+1:02}", 15, SECONDARY, 550, "start")
        for x, data, at, color in [(61, original, delay[row], CLOCK), (541, aligned, 0, EVENT)]:
            line(g, f"M{x} {y}h224", GRAY, .9)
            trace(g, x, y, data[row], 224, 31, color)
            dot(g, x+2.8*(at-t[0]), y-31*data[row, int(at-t[0])], 4.2, "white", color, 2)
        start = 411+delay[row]*4
        dot(g, start, y, 3.4, CLOCK)
        arrow(g, start, y, 411)
        delta = f"{-delay[row]:+d} ms".replace("-", "−")
        label(g, 411, y-14, delta, 15, SECONDARY, 550)
    g = group(root, "averages")
    line(g,"M782 66V332",GRAY,1.1)
    for data, color, base, name in [(original, CLOCK, 149, tr("Clock","时钟平均")),
                                     (aligned, EVENT, 286, tr("Aligned","对齐后平均"))]:
        mean = data.mean(0)
        label(g, 812, base-66, name, 17, color, 650, "start")
        label(g, 1112, base-66, f"{mean.max():.2f} mV", 19, color, 650, "end")
        line(g, f"M811 {base}h300 M942.25 {base-54}v98", GRAY, 1)
        trace(g, 811, base, mean, 300, 51, color, 2.7)
        idx = int(mean.argmax())
        dot(g, 811+idx*3.75, base-mean[idx]*51, 4, "white", color, 2.1)
    line(g, "M20 344H1116", GRAY)
    dot(g, 29, 365, 4.3, "white", CLOCK, 2)
    label(g, 42, 371, tr("Recorded trigger", "独立记录的触发点"), 16, SECONDARY, 500, "start")
    label(g, 411, 371, tr("Time shift (ms)", "平移量（毫秒）"), 16, SECONDARY, 500)
    label(g, 650, 371, tr("Same voltage scale", "电压刻度保持不变"), 16, SECONDARY, 500)
    label(g, 961, 371, tr("Peak of the mean trace", "读出平均曲线的峰值"), 16, SECONDARY, 500)
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--svg-only", action="store_true")
    parser.add_argument("--chrome")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for language in ("zh-CN", "en"):
        svg = args.out.resolve()/f"pulse-workflow.{language}.svg"
        svg.write_bytes(build(language))
        if not args.svg_only:
            render(svg, args.chrome)
