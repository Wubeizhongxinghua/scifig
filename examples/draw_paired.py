"""Read the paired survey simulation to build a bilingual site-to-summary diagram.

As in WF-09 and WF-10, the diagram links an individual observation to
a summary. Here the observation is a matched pair of readings.
"""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

from draw_weather import add, label, dot, group, line, rect
from svg_preview import render
from paired_panel import simulate, SITES, TARGET, COLORS, INK, BEFORE, AFTER, MUTED, LINK

W, H = 1120, 370


def build(lang):
    def tr(en, zh):
        return zh if lang == "zh-CN" else en
    x, rows = simulate()
    root = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "width":str(W), "height":str(H),
                              "viewBox":f"0 0 {W} {H}", "lang":lang})
    add(root, "title").text = tr("Paired measurements at 128 simulated positions", "128 个模拟测点的配对读数")
    add(root, "desc").text = tr("Measure the same positions twice, subtract, then count reductions of at least six decibels.",
                                "同一测点安装前后各测一次，计算降幅，再按路段统计降幅至少为 6 分贝的测点。")
    rect(root, 0, 0, W, H, "white")
    g = group(root, "stages")
    for left, right, heading in [
        (21, 329, tr("Pair the same position", "按测点配对")),
        (380, 801, tr("Locate gaps along each road", "按道路位置查看降幅")),
        (853, 1099, tr(f"Reduction ≥ {TARGET} dB", f"降幅 ≥ {TARGET} dB 的测点"))]:
        label(g, left, 34, heading, 21, INK, 650, "start")
        line(g, f"M{left} 47H{right}", LINK)
    for cx in (352, 827):
        line(g, f"M{cx-14} 179h28l-7 -5m7 5l-7 5", MUTED, 1.9)

    # One fixed example uses unrounded data in the same subtraction as the full analysis.
    loc = 7
    before, after = (float(v[loc]) for v in rows[0][2:])
    g = group(root, "one-position")
    label(g, 22, 78, f"{SITES[0]}   /   {x[loc]:.1f} m", 17, INK, 650, "start")
    for i,(color, value, name) in enumerate(((BEFORE,before,tr("Before","安装前")),
                                             (AFTER,after,tr("After","安装后")))):
        y=144+89*i
        label(g, 21, y-16, name, 15, color, 600, "start")
        # A source, a barrier and a microphone at a fixed location.
        add(g,"path",d=f"M83 {y-16}h8l13 -9v33l-13 -9h-8Z",fill=color)
        for n in range(3):
            a=10+n*6
            line(g,f"M{110+n*9} {y-8-a}q{a} {a} 0 {a*2}",color,1.7)
        if i:
            rect(g,150,y-43,9,61,MUTED)
            rect(g,145,y+16,19,3,MUTED)
        line(g,f"M78 {y+20}H213",LINK)
        add(g,"rect",x=182,y=y-32,width=14,height=27,rx=7,fill="white",stroke=color,stroke_width=2)
        line(g,f"M177 {y-18}v6a12 12 0 0 0 24 0v-6M189 {y}v18m-10 0h20",color,1.9)
        label(g,324,y-4,f"{value:.1f} dBA",18,color,650,"end")
    label(g,22,302,tr("Reduction","降幅"),17,INK,600,"start")
    label(g,324,302,f"{before-after:.1f} dB",20,INK,650,"end")
    g=group(root,"site-maps")
    radius=3.55
    for i,(sections, _, a, b) in enumerate(rows):
        y=91+60*i
        color=COLORS[i]
        good=a-b>=TARGET
        label(g,381,y+6,SITES[i],16,INK,600,"start")
        for lo,hi in sections:
            rect(g,467+2*lo,y-20,2*(hi-lo),5,MUTED)
        for j,hit in enumerate(good):
            dot(g,467+2*x[j],y,radius,color if hit else "white",color,1.4)
        n=int(good.sum())
        rect(g,854,y-6,165,13,"#E9ECEF")
        rect(g,854,y-6,165*n/len(good),13,color)
        label(g,1097,y+6,f"{n} / {len(good)}",16,INK,600,"end")
    line(g,"M467 291h320",LINK)
    for pos in (0,40,80,120,160):
        xx=467+pos*2
        line(g,f"M{xx} 291v5",MUTED)
        label(g,xx,314,str(pos),14,MUTED)
    line(g,"M21 326H1099",LINK)
    label(g,22,354,tr("Simulated paired survey", "模拟配对调查"),16,MUTED,500,"start")
    rect(g,383,345,23,5,MUTED)
    label(g,414,354,tr("Barrier","隔声屏"),15,MUTED,500,"start")
    label(g,790,354,tr("Position along road (m)","沿路位置（米）"),16,MUTED,500,"end")
    for xx,hit in [(860,True),(986,False)]:
        dot(g,xx,348,5,INK if hit else "white",INK,1.5)
        label(g,xx+12,354,("≥" if hit else "<")+f" {TARGET} dB",16,INK,500,"start")
    ET.indent(root)
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--svg-only", action="store_true")
    parser.add_argument("--chrome")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for lang in ("zh-CN", "en"):
        svg=args.out.resolve()/f"paired-workflow.{lang}.svg"
        svg.write_bytes(build(lang))
        if not args.svg_only:
            render(svg,args.chrome)
