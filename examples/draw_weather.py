#!/usr/bin/env python3
"""Build the README weather workflow. Use --lang en for English and --svg-only for a standard-library build."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

W, H = 1000, 278
INK, SUB, WIRE, RULE = "#203245", "#536477", "#586c7c", "#c6d0d5"
BLUE, BL, PALE = "#476f95", "#a5c2d7", "#e8f1f7"
GREEN, SEA, MINT = "#286f64", "#97c3b3", "#e2f1eb"
GOLD, SAND = "#965d24", "#fbefd5"
SANS = "Arial, 'Noto Sans CJK SC', 'PingFang SC', 'Microsoft YaHei', 'Hiragino Sans GB', sans-serif"
MONO = "'DejaVu Sans Mono', Menlo, Consolas, monospace"


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return add(parent, "g", id=name)


def label(parent, x, y, value, size=17, color=INK, weight=550, anchor="middle", mono=False):
    el = add(parent, "text", x=x, y=y, fill=color, font_size=size,
             font_weight=weight, font_family=MONO if mono else SANS, text_anchor=anchor,
             data_scifig_text_role="body")
    el.text = value


def line(parent, d, color=WIRE, width=1.2, fill="none", **attrs):
    add(parent, "path", d=d, stroke=color, stroke_width=width, fill=fill,
        stroke_linecap="round", stroke_linejoin="round", **attrs)


def rect(parent, x, y, w, h, fill):
    add(parent, "rect", x=x, y=y, width=w, height=h, fill=fill)


def dot(parent, x, y, r, fill, edge="none", width=1.2):
    add(parent, "circle", cx=x, cy=y, r=r, fill=fill, stroke=edge, stroke_width=width)


def arrow(parent, d, x, y):
    line(parent, d+f" M{x-7} {y-4} l7 4 -7 4", WIRE, 1.8)


def structure(root, tr):
    g = group(root, "stage-headings")
    for x, right, title in [(22,198,tr("Inputs", "观测站记录")),
                            (222,390,tr("Check time zones", "校对时区和时间戳")),
                            (418,575,tr("Quality checks", "检查数据质量")),
                            (616,796,tr("Join by site & hour", "按站点和小时合并")),
                            (833,978,tr("Output files", "输出文件"))]:
        label(g, x, 32, title, tr(19, 21), INK, 650, "start")
        line(g, f"M{x} 45 H{right}", RULE, 1)
    label(g, 198, 32, tr("Same period", "同一时段"), 15, SUB, 450, "end")
    line(g, "M22 170 H565 M842 170 H978", RULE, 1, stroke_dasharray="4 5")
    links = group(root, "data-flow")
    for y in [97,209]:
        arrow(links, f"M{tr(200, 152)} {y} H252", 252, y)
        arrow(links, f"M351 {y} H420", 420, y)
    line(links, "M553 97 H570 Q582 97 582 109 V141 Q582 153 594 153"
                " M553 209 H570 Q582 209 582 197 V165 Q582 153 594 153", WIRE, 1.8)
    arrow(links, "M594 153 H611", 611, 153)
    arrow(links, "M799 153 H821 Q833 153 833 141 V109 Q833 97 845 97 H877", 877, 97)
    arrow(links, "M799 153 H821 Q833 153 833 165 V197 Q833 209 845 209 H877", 877, 209)


def observations(root, tr):
    temp = group(root, "temperature-source")
    line(temp, "M35 102 V79 a7 7 0 0 1 14 0 V102 A11 11 0 1 1 35 102 Z", BLUE, 1.35, PALE)
    line(temp, "M42 90 V111", BLUE, 5)
    dot(temp, 42, 111, 7.2, BLUE)
    for i in range(5):
        line(temp, f"M54 {77+6*i} h{9 if i%2==0 else 5}", BLUE, 1.4)
    label(temp, 78, 104, tr("Temperature", "气温"), tr(17, 19), INK, 600, "start")
    label(temp, 22, 145, "temperature.csv", 17, BLUE, 500, "start", True)
    rain = group(root, "rainfall-source")
    for x, y, k in [(37,184,0.68),(51,184,0.68),(44,193,0.55)]:
        line(rain, f"M{x} {y} c{-3*k} {6*k} {-7*k} {9*k} {-7*k} {13*k} "
             f"a{7*k} {7*k} 0 0 0 {14*k} 0 c0 {-4*k} {-4*k} {-7*k} {-7*k} {-13*k} Z",
             BLUE, 1, BL)
    line(rain, "M25 204 H63 L55 214 V231 H33 V214 Z", BLUE, 1.25, PALE)
    rect(rain, 34, 218, 20, 12, BL)
    line(rain, "M34 218 H54 M48 214 H55 M50 222 H55 M48 226 H55", BLUE, 1)
    label(rain, 78, 216, tr("Rainfall", "降水量"), tr(17, 19), INK, 600, "start")
    label(rain, 22, 257, "rain.csv", 17, BLUE, 500, "start", True)


def clocks(root, tr):
    for name, y in [("temperature-time",97), ("rainfall-time",209)]:
        g = group(root, name)
        globe = add(g, "g", transform=f"translate(290 {y-2})")
        dot(globe, 0, 0, 22, PALE, BLUE)
        line(globe, "M0 -22 C-16 -16 -16 16 0 22 C16 16 16 -16 0 -22 "
             "M-19 -11 Q0 -6 19 -11 M-22 0 H22 M-19 11 Q0 6 19 11 M0 -22 V22", "#7b9bb7", 1)
        dial = add(g, "g", transform=f"translate(318 {y+3})")
        dot(dial, 0, 0, 21, "#fff", BLUE, 1.55)
        for a in range(0,360,30):
            line(dial, "M0 -18 V-15" if a%90==0 else "M0 -18 V-17", BLUE, 1.15,
                 transform=f"rotate({a})")
        line(dial, "M0 -12 V0 L9 5", BLUE, 2.15)
        dot(dial, 0, 0, 2.4, BLUE)
        label(g, 305, y+48, tr("Verify timestamps", "核对时间"), 17, SUB, 450)


def checks(root, tr):
    # Schematic shapes only. Neither trace encodes measured values.
    temp = group(root,"reading-range")
    rect(temp,432,88,112,26,PALE)
    line(temp, "M432 88 H544 M432 114 H544", "#7c9eb7", 1, stroke_dasharray="3 3")
    line(temp, "M434 108 L449 101 L464 104 L479 94 L494 76 L509 99 L524 96 L541 107", BLUE, 1.9)
    for x,y in [(434,108),(449,101),(464,104),(479,94),(509,99),(524,96),(541,107)]:
        dot(temp,x,y,2.6,BLUE)
    dot(temp,494,76,6.5,SAND,GOLD)
    dot(temp,494,76,2.8,GOLD)
    label(temp,488,145,tr("Out of range?", "读数是否超出范围"))
    rain = group(root,"cumulative-rainfall")
    rect(rain,477,185,22,46,SAND)
    line(rain, "M477 185 v46 M499 185 v46", GOLD, 1, stroke_dasharray="3 4")
    line(rain, "M433 229 H448 V222 H465 V216 H477 M499 205 H516 V197 H533 V189 H543", BLUE, 2)
    for x, y in [(477,216),(499,205)]:
        dot(rain,x,y,3.2,"#fff",GOLD,1.6)
    label(rain,488,257,tr("Gaps in rain totals?", "累计量是否中断"))


def merged_table(root, tr):
    g = group(root, "merge-by-station-hour")
    line(g, "M617 90 H794 M617 216 H794", WIRE, 1.3)
    columns = [(tr(636, 639), tr("Site", "站点"), "#b1c0ca"),
               (tr(675, 681), tr("Hour", "小时"), "#b1c0ca"),
               (722, tr("Temp.", "气温"), BLUE),
               (tr(770, 768), tr("Rain", "降水量"), BL)]
    for x,t,_ in columns:
        label(g, x, 111, t, tr(14, 15), INK, 550)
    line(g, "M617 120 H794", "#9dacb8", 1)
    for y in (144,168,192):
        line(g, f"M617 {y} H794", RULE, 0.8)
    for i,y in enumerate((132,156,180,204)):
        for x,_,c in columns:
            if i==3 and x==722:
                label(g,x,209,"NA",15,GOLD,600,mono=True)
            else:
                rect(g,x-12,y-3,24,6,c)
    line(g,"M722 221 V236", "#9aaab6", 0.95)
    dot(g,722,221,1.9,"#9aaab6")
    label(g,704,257,tr("Use", "缺测用"),16,SUB,450,"end")
    label(g,722,257,"NA",16,GOLD,600,mono=True)
    label(g,740,257,tr("if missing", "标识"),16,SUB,450,"start")


def products(root, tr):
    for name, y, title in [("hourly-file",97,tr("Hourly records", "逐小时记录")),
                           ("daily-file",209,tr("Daily summary", "按日统计"))]:
        g=group(root,name)
        page=add(g,"g",transform=f"translate(907 {y})")
        line(page,"M-20 -24 H5 L17 -12 V22 H-20 Z", GREEN, 1.3, MINT)
        line(page,"M5 -24 V-12 H17 Z", GREEN, 1.1, SEA)
        line(page,"M-14 -13 H-3 M-14 -6 H10 M-14 1 H0 M-14 8 H-4 M-14 15 H-4", GREEN,1.45)
        if name=="hourly-file":
            dot(page,14,12,15,"#fff",GREEN,1.5)
            line(page,"M14 2 V12 L21 16",GREEN,1.8)
            dot(page,14,12,2,GREEN)
        else:
            rect(page,0,1,29,24,"#fff")
            rect(page,0,1,29,6,SEA)
            line(page,"M0 1 H29 V25 H0 Z M0 7 H29 M7 -2 V4 M22 -2 V4",GREEN,1.3)
            for yy in (11,18):
                for xx in (5,13,21):
                    rect(page,xx,yy,3.5,3.5,GREEN)
        label(g,909,y+48,title,18,GREEN,600)


def build(lang="zh-CN"):
    def tr(en, zh):
        return zh if lang == "zh-CN" else en

    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg","width":str(W),"height":str(H),
        "viewBox":f"0 0 {W} {H}","lang":lang,"role":"img","aria-labelledby":"title desc"})
    add(svg,"title", id="title").text = tr(
        "Processing temperature and rainfall records from weather stations",
        "观测站气温与降水量记录的处理流程")
    add(svg,"desc", id="desc").text = tr(
        "The files temperature.csv and rain.csv cover the same period. Check the time zones "
        "and timestamps in both files. Look for temperature readings outside the expected range "
        "and gaps in cumulative rainfall records. Join the records by station and hour, mark "
        "missing values as NA, and save hourly records and daily summaries in separate files.",
        "观测站同一时段的气温记录 temperature.csv 和降水量记录 rain.csv 都先校对时区和时间戳。"
        "随后检查气温读数是否超出范围、降水累计量是否中断。按站点和小时合并后，分别输出逐小时记录和按日统计两份文件。缺测用 NA 标识。")
    rect(svg,0,0,W,H,"#fff")
    for draw in (structure,observations,clocks,checks,merged_table,products):
        draw(svg, tr)
    ET.indent(svg)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True)


def render(source, executable=None):
    from PIL import Image
    chrome = executable or next((p for p in (
        shutil.which("chromium"), shutil.which("google-chrome"), shutil.which("chrome"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if p and Path(p).is_file()), None)
    if not chrome:
        raise SystemExit("Use --chrome PATH to supply a Chrome or Chromium executable.")
    with tempfile.TemporaryDirectory() as temp:
        shot = Path(temp)/"proof.png"
        preview = Path(temp)/"workflow.svg"
        shutil.copyfile(source, preview)
        subprocess.run([chrome,"--headless","--disable-background-networking","--no-first-run",
                        f"--user-data-dir={temp}/profile", "--hide-scrollbars","--force-device-scale-factor=4",
                        f"--window-size={W},{H}",f"--screenshot={shot}", preview.as_uri()],check=True,timeout=45)
        with Image.open(shot) as im:
            if im.size != (4*W,4*H):
                raise ValueError(f"Unexpected render size {im.size}")
            im.convert("RGB").save(source.with_suffix(".png"),dpi=(384,384), optimize=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang",choices=("en","zh-CN"),default="zh-CN",help="Output language (default: zh-CN)")
    parser.add_argument("--svg-only",action="store_true")
    parser.add_argument("--chrome",help="Path to a Chrome or Chromium executable")
    parser.add_argument("--out",type=Path,default=Path("out"))
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    target=args.out.resolve()/f"weather-workflow.{args.lang}.svg"
    target.write_bytes(build(args.lang))
    if not args.svg_only:
        render(target,args.chrome)
    print(target)
