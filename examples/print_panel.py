#!/usr/bin/env python3
"""Render a print-scale panel with the scifig print style.

Run from the repository root:

    python examples/print_panel.py

Writes editable SVG and PDF plus a PNG preview under out/ at 89 mm width.
For Nature double-column figures use 183 mm and choose the height for the content.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

plt.style.use(ROOT / "assets" / "scifig-print.mplstyle")

rng = np.random.default_rng(7)
groups = {
    "control": ("#527ba0", 4.1, 0.55),
    "treated": ("#a95340", 5.3, 0.62),
    "rescue": ("#2f796e", 4.4, 0.50),
}

width_mm, height_mm = 89, 61
fig, ax = plt.subplots(figsize=(width_mm / 25.4, height_mm / 25.4), constrained_layout=True)
group_labels = []
for i, (name, (color, mu, sd)) in enumerate(groups.items()):
    values = rng.normal(mu, sd, 14)
    ax.scatter(np.full(values.size, i) + rng.uniform(-0.12, 0.12, values.size),
               values, s=6, facecolors="none", edgecolors=color, linewidths=0.4, zorder=3)
    ax.errorbar(i, values.mean(), yerr=values.std(ddof=1), fmt="o", color=color,
                markersize=2.8, capsize=1.2, elinewidth=0.5, markeredgewidth=0.5,
                zorder=4)
    group_labels.append(f"{name}\n(n = {values.size})")

ax.set_title("Synthetic data · mean ± SD", loc="left")
ax.set_xticks(range(len(groups)), group_labels)
ax.set_ylabel("Signal (a.u.)")
ax.set_xlabel("Condition")

for extension in ("svg", "pdf", "png"):
    path = OUT / f"print-panel.{extension}"
    fig.savefig(path)
    print(f"wrote {path}")
plt.close(fig)
