#!/usr/bin/env python3
"""Check the final PDF, including cross-axis text collisions. Requires PyMuPDF."""
import argparse
from pathlib import Path
import sys

try:
    import pymupdf as fitz
except ImportError:
    import fitz


def problems(page, width_mm=None, min_pt=5.):
    """Yield review candidates. Text boxes approximate ink, especially for maths."""
    if width_mm is not None and abs(page.rect.width * 25.4 / 72 - width_mm) > .15:
        yield f"expected page width {width_mm:g} mm"
    for font in page.get_fonts():
        xref, _, kind, name = font[:4]
        if kind == "Type3" or not xref or not page.parent.extract_font(xref)[3]:
            yield f"check font {name} ({kind})"
    spans = []
    for block in page.get_text("dict", flags=0)["blocks"]:
        for line in block.get("lines", []):
            for s in line["spans"]:
                text = s["text"].strip()
                if not text:
                    continue
                box = fitz.Rect(s["bbox"]) * page.rotation_matrix
                if s["size"] < min_pt - .01:
                    yield f"small {s['size']:.1f} pt: {text!r}"
                if not page.rect.contains(box):
                    yield f"page edge: {text!r}"
                if "\ufffd" in text:
                    yield f"replacement glyph: {text!r}"
                spans.append((box, text))
    if not spans:
        yield "no extractable text"
    active = []
    for box, text in sorted(spans, key=lambda item: item[0].y0):
        active = [(r, t) for r, t in active if r.y1 > box.y0]
        for other, previous in active:
            area = (box & other).get_area()
            if area > .10 * min(box.get_area(), other.get_area()):
                yield f"overlap near ({box.x0:.0f}, {box.y0:.0f}) pt: {previous!r} / {text!r}"
        active.append((box, text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--width-mm", type=float)
    parser.add_argument("--min-pt", type=float, default=5.)
    parser.add_argument("--proof", type=Path, help="Directory for colour and grey previews")
    args = parser.parse_args()
    count = 0
    with fitz.open(args.file) as pdf:
        for i, page in enumerate(pdf, start=1):
            w, h = [x * 25.4 / 72 for x in (page.rect.width, page.rect.height)]
            print(f"Page {i}, {w:.2f} x {h:.2f} mm")
            for issue in problems(page, args.width_mm, args.min_pt):
                print("Review:", issue)
                count += 1
            if args.proof:
                args.proof.mkdir(parents=True, exist_ok=True)
                for tag, space, dpi in [("colour", fitz.csRGB, 300), ("grey", fitz.csGRAY, 150)]:
                    dest = args.proof / f"{args.file.stem}-{i}-{tag}.png"
                    page.get_pixmap(colorspace=space, dpi=dpi).save(str(dest))
    print(f"{count} items to review. Inspect the rendered page for clipped marks and missing labels.")
    return int(count > 0)


if __name__ == "__main__":
    sys.exit(main())
