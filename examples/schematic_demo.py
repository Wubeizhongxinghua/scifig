"""Draw an editable schematic of specimen-keyed matching."""

import argparse
from decimal import Decimal
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, TOP = 1000, 328, 22
INK = "#203245"
SOFT = "#536477"
LINE = "#d4dde0"
WHITE = "#ffffff"
INPUTS = {
    "A": [("S01", "4.1"), ("S02", "5.8"), ("S03", "4.9")],
    "B": [("S03", "5.0"), ("S01", "4.4"), ("S04", "6.1")],
}
MARKS = {
    "S01": ("circle", "#2f796e", "#edf5f1"),
    "S03": ("triangle", "#a95340", "#fcf0ea"),
    "S02": ("square", "#536477", "#f2f5f7"),
    "S04": ("diamond", "#786782", "#f5f0f6"),
}
SANS = "Arial, Helvetica, DejaVu Sans, sans-serif"
MONO = "DejaVu Sans Mono, Menlo, monospace"


def item(root, tag, **attrs):
    return SubElement(root, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(root, x, y, content, *, size=15, color=INK, anchor="start", mono=False, weight=400):
    node = item(root, "text", x=x, y=y, fill=color, font_size=size, text_anchor=anchor,
                font_family=MONO if mono else SANS, font_weight=weight)
    node.text = str(content)


def stroke(root, path, color, width=1.6, **attrs):
    item(root, "path", d=path, stroke=color, stroke_width=width, fill="none",
         stroke_linecap="round", stroke_linejoin="round", **attrs)


def glyph(root, specimen, x, y, *, r=5, fill=None):
    shape, color, _ = MARKS[specimen]
    fill = color if fill is None else fill
    attrs = dict(fill=fill, stroke=color, stroke_width=1.1)
    if shape == "circle":
        item(root, "circle", cx=x, cy=y, r=r, **attrs)
    elif shape == "square":
        item(root, "rect", x=x-r+0.5, y=y-r+0.5, width=2*r-1, height=2*r-1, **attrs)
    elif shape == "triangle":
        item(root, "polygon", points=f"{x},{y-r-1} {x+r},{y+r-1} {x-r},{y+r-1}", **attrs)
    else:
        item(root, "polygon", points=f"{x},{y-r-1} {x+r},{y} {x},{y+r+1} {x-r},{y}", **attrs)


def port(root, x, y, color, *, active=True):
    item(root, "circle", cx=x, cy=y, r=3.1, stroke=color if active else "#a5b2b9",
         stroke_width=1.3, fill=WHITE)


def header(root, x, y, title, stop):
    label(root, x, y, title, size=20, weight=700)
    stroke(root, f"M{x} {y+12} H{stop}", LINE, 1.05)


def input_records(root, row_positions):
    for instrument, title_y in (("A", 62), ("B", 208)):
        header(root, 27, title_y, f"Instrument {instrument}", 183)
        for specimen, value in INPUTS[instrument]:
            y = row_positions[instrument, specimen]
            glyph(root, specimen, 34, y)
            label(root, 50, y+5, specimen, mono=True)
            label(root, 159, y+5, value, anchor="end", mono=True)
            port(root, 184, y, MARKS[specimen][1])


def route_into_slots(root, row_positions, slot_positions):
    for device, rows in INPUTS.items():
        for specimen, _ in rows:
            source = row_positions[device, specimen]
            target = slot_positions[specimen] + (-7 if device == "A" else 7)
            color = MARKS[specimen][1]
            path = f"M184 {source} C255 {source} 311 {target} 390 {target}"
            stroke(root, path, WHITE, 5.0)
            stroke(root, path, color, 1.95, data_specimen=specimen,
                   data_from=f"{device}-{specimen}", data_to=f"slot-{specimen}-{device}")


def aligned_slots(root, records, slot_positions):
    header(root, 390, 62, "Match by specimen ID", 592)
    for x, device in ((531, "A"), (573, "B")):
        label(root, x, 94, device, anchor="end", size=13, color=SOFT, weight=700)
    for specimen, y in slot_positions.items():
        _, color, tint = MARKS[specimen]
        item(root, "rect", x=390, y=y-17, width=201, height=34, fill=tint)
        glyph(root, specimen, 419, y)
        label(root, 436, y+5, specimen, mono=True, weight=700)
        for device, x, dy in (("A", 531, -7), ("B", 573, 7)):
            value = records[device].get(specimen)
            port(root, 390, y+dy, color, active=value is not None)
            label(root, x, y+5, value if value is not None else "—",
                  mono=True, anchor="end", color=INK if value is not None else SOFT)
        port(root, 591, y, color)


def route_to_results(root, paired, unpaired, slots, results):
    for specimen in paired + unpaired:
        _, color, _ = MARKS[specimen]
        sy, ty = slots[specimen], results[specimen]
        path = f"M591 {sy} C636 {sy} 651 {ty} 703 {ty}"
        group = "paired" if specimen in paired else "unmatched"
        stroke(root, path, color, 1.8, data_specimen=specimen,
               data_from=f"slot-{specimen}", data_to=f"{group}-{specimen}")
        stroke(root, f"M697 {ty-3.4} L703 {ty} 697 {ty+3.4}", color, 1.45)


def routed_results(root, records, paired, unpaired, rows):
    header(root, 711, 62, "Paired records", 973)
    label(root, 973, 94, "B − A", size=14, anchor="end", color=SOFT, weight=600)
    for specimen in paired:
        y = rows[specimen]
        color = MARKS[specimen][1]
        port(root, 707, y, color)
        glyph(root, specimen, 730, y)
        label(root, 748, y+5, specimen, mono=True, weight=700)
        delta = Decimal(records["B"][specimen]) - Decimal(records["A"][specimen])
        label(root, 973, y+7, f"{delta:+.1f}".replace("-", "−"), size=24, anchor="end",
              mono=True, color=color, weight=700)
        stroke(root, f"M721 {y+20} H973", LINE, 0.8)
    header(root, 711, 208, "Unmatched records", 973)
    label(root, 865, 237, "Source", size=13, anchor="end", color=SOFT)
    label(root, 973, 237, "Reading", size=13, anchor="end", color=SOFT)
    for specimen in unpaired:
        y = rows[specimen]
        port(root, 707, y, MARKS[specimen][1])
        glyph(root, specimen, 730, y)
        label(root, 748, y+5, specimen, mono=True, weight=700)
        device = next(device for device, values in records.items() if specimen in values)
        label(root, 865, y+5, device, anchor="end", mono=True)
        label(root, 973, y+5, records[device][specimen], anchor="end", mono=True)
        stroke(root, f"M721 {y+17} H973", LINE, 0.8)


def artwork():
    records = {instrument: dict(rows) for instrument, rows in INPUTS.items()}
    paired = sorted(records["A"].keys() & records["B"].keys())
    unpaired = sorted(records["A"].keys() ^ records["B"].keys())
    slot_positions = dict(zip(paired + unpaired, [116, 166, 241, 289]))
    result_positions = dict(zip(paired + unpaired, [116, 166, 263, 309]))
    input_positions = {
        (device, specimen): top + i * 35
        for device, top in [("A", 105), ("B", 245)]
        for i, (specimen, _) in enumerate(INPUTS[device])
    }

    root = Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(WIDTH),
                           "height": str(HEIGHT), "viewBox": f"0 {TOP} {WIDTH} {HEIGHT}",
                           "role": "img", "aria-labelledby": "title desc"})
    item(root, "title", id="title").text = "Match instrument readings by specimen ID"
    item(root, "desc", id="desc").text = (
        "Example instrument readings arrive in different orders. Tagged lines map each source row "
        "to its A or B port in a shared specimen slot. S01 and S03 have two measurements; "
        "their B minus A differences are +0.3 and +0.1. S02 has only an A reading of 5.8 "
        "and S04 only a B reading of 6.1. A dash marks an absent reading."
    )
    item(root, "rect", x=0, y=TOP, width=WIDTH, height=HEIGHT, fill=WHITE)
    route_into_slots(root, input_positions, slot_positions)
    route_to_results(root, paired, unpaired, slot_positions, result_positions)
    input_records(root, input_positions)
    aligned_slots(root, records, slot_positions)
    routed_results(root, records, paired, unpaired, result_positions)
    return tostring(root, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--png", action="store_true", help="Also render PNG using PyMuPDF")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    stem = args.output_dir / "specimen-matching"
    svg = artwork()
    stem.with_suffix(".svg").write_bytes(svg)
    if args.png:
        import pymupdf

        with pymupdf.open(stream=svg, filetype="svg") as doc:
            doc[0].get_pixmap(matrix=pymupdf.Matrix(1.56, 1.56), alpha=False).save(stem.with_suffix(".png"))


if __name__ == "__main__":
    main()
