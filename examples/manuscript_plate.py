"""Shared print layout for paired length profiles and longitudinal visits."""
import argparse
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ROOT / "scripts"))
import paper_figure as pf
from panel_plan import check
from reference_set import load

BLUE, TEAL, RED, GOLD, BERRY = "#255B85", "#16867E", "#C65142", "#E3AF4B", "#904D79"
INK, GRAY = "#232634", "#687C8E"
RAMP = ["#17496E", "#73ABCC", "#FAFAF8", "#E6876A", "#922942"]
DIVERGING = LinearSegmentedColormap.from_list("change", RAMP, 513)


class Plate:
    """Read outer rectangles in millimetres from the published plan."""
    def __init__(self, name):
        plan = json.loads((ASSETS / "plans" / f"{name}.json").read_text())
        if check(plan, load()) != (8, 2):
            raise ValueError("Expected ten manuscript panels")
        self.w, self.h = plan["page_mm"]
        self.fig = plt.figure(figsize=(self.w/25.4, self.h/25.4), dpi=144)
        self.frames = {p["id"].upper(): p["box_mm"] for p in plan["panels"]}

    def label(self, x, y, text, *, size=6, **kw):
        return self.fig.text(x/self.w, 1-y/self.h, text, va="center", fontsize=size, **kw)

    def axes(self, x, y, width, height):
        return self.fig.add_axes([x/self.w, 1-(y+height)/self.h, width/self.w, height/self.h])

    def panel(self, key, title, *, left=12, top=8, right=3, bottom=10):
        x, y, w, h = self.frames[key]
        self.label(x+1, y+3, key, size=9.5, weight="bold")
        self.label(x+6, y+3, title, size=7, weight="normal")
        return self.axes(x+left, y+top, w-left-right, h-top-bottom)


def render(name, draw):
    parser = argparse.ArgumentParser(description=f"Simulate and draw the {name} plate.")
    parser.add_argument("--out", type=Path, default=Path("out"))
    out = parser.parse_args().out
    out.mkdir(exist_ok=True, parents=True)
    style = pf.STYLE
    with plt.style.context(style), mpl.rc_context({
            "axes.labelsize": 6.5, "axes.linewidth": .5, "axes.labelpad": 2,
            "xtick.labelsize": 6, "ytick.labelsize": 6, "xtick.major.pad": 1.8,
            "ytick.major.pad": 1.8, "legend.fontsize": 6, "legend.frameon": False}):
        page = Plate(name)
        draw(page, out / f"{name}.csv")
        pf.save(page.fig, out / f"{name}-panel", dpi=350)
        plt.close(page.fig)
