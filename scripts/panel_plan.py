"""Check panel roles and the outer layout in millimetres, before drawing."""
import argparse
import json
import math
from pathlib import Path
import sys

if __package__:
    from .reference_set import load
else:
    from reference_set import load


def split(n):
    """Nearest achievable count with one genuine custom view on any composite."""
    if type(n) is not int or n < 2:
        raise ValueError("Use two or more independent panels. A single plot is outside this rule.")
    custom = max(1, (n + 2) // 5)
    return n - custom, custom


def valid_box(box):
    return isinstance(box, list) and len(box) == 4 and all(
        type(v) in (int, float) and math.isfinite(v) for v in box)


def check(plan, catalog):
    """Frames include titles and axes. The origin is the upper left of the page."""
    w, h = plan["page_mm"]
    panels = plan["panels"]
    expected = split(len(panels))
    if not valid_box([0, 0, w, h]) or min(w, h) <= 0:
        raise ValueError("Invalid page dimensions")
    used = [catalog[key] for key in plan["references"]]
    if not any("panel" in r["kinds"] for r in used):
        raise ValueError("Select a composition reference")
    frames = {}
    ncustom = 0
    for p in panels:
        name, box = p["id"], p["box_mm"]
        if not isinstance(name, str) or not name.strip() or name in frames or not valid_box(box):
            raise ValueError(f"Invalid or duplicate frame {name}")
        if p["role"] not in ("standard", "custom") or not p["chart"].strip():
            raise ValueError(f"Specify a chart and role for {name}")
        if p["role"] == "custom":
            ncustom += 1
            if not all(p.get(k, "").strip() for k in ("encoding", "question")):
                raise ValueError(f"Explain the custom data encoding and question for {name}")
        if p.get("schematic") and not any(r["collection"] == "workflow" for r in used):
            raise ValueError("Include a workflow reference for the schematic")
        x, y, width, height = box
        if (min(x, y) < 0 or min(width, height) <= 0 or x+width > w+.001 or y+height > h+.001):
            raise ValueError(f"Frame outside page: {name}")
        for other, (u, v, a, b) in frames.items():
            if min(x+width, u+a) > max(x, u)+.001 and min(y+height, v+b) > max(y, v)+.001:
                raise ValueError(f"Overlapping frames: {other}, {name}")
        frames[name] = box
    if ncustom != expected[1]:
        raise ValueError(f"Expected {expected[0]} standard + {expected[1]} custom, got {ncustom} custom")
    areas = [a*b for _, _, a, b in frames.values()]
    ratios = [a/b for _, _, a, b in frames.values()]
    if max(areas)/min(areas) < 1.25 or max(ratios)/min(ratios) < 1.25:
        raise ValueError("Vary both frame area and aspect ratio. Avoid uniform tiles.")
    for name, (x, y, a, b) in frames.items():
        if not any(min(abs(x-u), abs(y-v), abs(x+a-u-c), abs(y+b-v-d)) <= .5
                   for other, (u, v, c, d) in frames.items() if other != name):
            raise ValueError(f"No aligned edge within 0.5 mm: {name}")
    return expected


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    arg = cli.add_mutually_exclusive_group(required=True)
    arg.add_argument("--count", type=int)
    arg.add_argument("--check", type=Path)
    args = cli.parse_args()
    if args.count is not None:
        regular, custom = split(args.count)
    else:
        regular, custom = check(json.loads(args.check.read_text(encoding="utf-8")), load())
    print(f"{regular} standard + {custom} custom ({custom/(regular+custom):.1%} custom)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as error:
        sys.exit(f"Plan failed: {error}")
