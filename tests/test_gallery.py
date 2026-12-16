"""Check the offline README plates with the same catalog used for selection."""
from decimal import Decimal
import json
import re
import xml.etree.ElementTree as ET
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from scripts.panel_plan import check
from scripts.reference_set import load, preset_ids

ROOT = Path(__file__).resolve().parents[1]


def comparable_svg(data):
    """Ignore platform-dependent tails of long SVG coordinates only."""
    def rounded(match):
        return format(Decimal(match[0].decode("ascii")), ".9f").encode("ascii")

    def coordinates(attribute):
        return re.sub(rb"\d+\.\d{10,}", rounded, attribute[0])

    def tag(element):
        return re.sub(rb'\s(?:d|x|y|cx|cy)="[^"]*"', coordinates, element[0])

    return re.sub(rb"<[a-zA-Z][^<>]*>", tag, data)


class GalleryTest(unittest.TestCase):
    cases = ("pulse", "paired", "forest", "calibration")

    def test_print_and_screen_scatter(self):
        for path in sorted((ROOT / "assets").glob("*.mplstyle")):
            with self.subTest(path=path.name), plt.style.context(path):
                fig, ax = plt.subplots()
                try:
                    ax.scatter([0, 1], [1, 0])
                    fig.canvas.draw()
                finally:
                    plt.close(fig)

    def test_original_images_only(self):
        count = sum(len(ids) for ids in preset_ids().values())
        for page, lang, heading, unit in (("README.md", "en", "Gallery", "entries"),
                                          ("README.zh-CN.md", "zh-CN", "模拟案例", "条")):
            readme = (ROOT / page).read_text(encoding="utf-8")
            gallery = readme.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
            self.assertNotIn("assets/reference-set", gallery)
            self.assertIn("assets/reference-set/gallery.html", readme)
            self.assertRegex(readme, rf"gallery\.html\).*?{count}\s*{unit}")
            paths = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme)
            paths += re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', readme, re.I)
            paths.remove("assets/language/" + ("zh-CN.svg" if lang == "en" else "en.svg"))
            for path in paths:
                with self.subTest(page=page, image=path):
                    file = ROOT / path
                    self.assertEqual(file.resolve().parent, ROOT / "figures")
                    self.assertTrue(file.is_file())
            for case in self.cases:
                for name in (f"{case}-panel.png", f"{case}-workflow.{lang}.png"):
                    self.assertIn(f"figures/{name}", paths)
                    self.assertIn(f"figures/{name}", gallery)
            self.assertIn(f"figures/weather-workflow.{lang}.png", paths)

    def test_weather_workflow(self):
        with tempfile.TemporaryDirectory() as dest:
            for lang in ("en", "zh-CN"):
                subprocess.run([sys.executable, "examples/draw_weather.py", "--svg-only",
                                "--out", dest, "--lang", lang], cwd=ROOT, check=True,
                               stdout=subprocess.PIPE)
                svg = f"weather-workflow.{lang}.svg"
                self.assertEqual(comparable_svg((Path(dest) / svg).read_bytes()),
                                 comparable_svg((ROOT / "figures" / svg).read_bytes()))

    def test_svg_comparison_keeps_labels_and_style_exact(self):
        raw = b'<path d="M1.234567890123 2.5" stroke-width="1.234567890123"/><text>1.234567890123</text>'
        self.assertEqual(comparable_svg(raw), comparable_svg(raw.replace(b"M1.234567890123", b"M1.234567890124")))
        for change in (raw.replace(b"123", b"124"), raw.replace(b"M1.23", b"M1.24"),
                       raw.replace(b"2.5", b"2.50"), raw.replace(b"text", b"tspan")):
            self.assertNotEqual(comparable_svg(raw), comparable_svg(change))

    def test_reproducible_case_pairs(self):
        refs = load()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as dest:
            for case in self.cases:
                with self.subTest(case=case):
                    plan = f"assets/plans/{case}.json"
                    self.assertEqual(check(json.loads((ROOT / plan).read_text(encoding="utf-8")), refs), (4, 1))
                    command = f"examples/draw_{case}.py"
                    for path in (plan, command, f"examples/{case}_panel.py", f"figures/{case}-panel.pdf"):
                        self.assertIn(path, readme)
                        self.assertTrue((ROOT / path).is_file())
                    subprocess.run([sys.executable, command, "--svg-only", "--out", dest], cwd=ROOT,
                                   check=True, stdout=subprocess.PIPE)
                    for lang in ("en", "zh-CN"):
                        svg = f"{case}-workflow.{lang}.svg"
                        source = ROOT / "figures" / svg
                        self.assertEqual(comparable_svg((Path(dest) / svg).read_bytes()),
                                         comparable_svg(source.read_bytes()))
                        self.assertIn(f"figures/{svg}", readme)
                        size = ET.parse(source).getroot().attrib
                        with Image.open(source.with_suffix(".png")) as image:
                            self.assertEqual(image.size, (4*int(size["width"]), 4*int(size["height"])))
                            image.verify()

    manuscript_cases = ("fragments", "visits", "blur", "drift", "urban", "tide")

    def test_manuscript_section(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("## Ten-panel manuscript figures\n", 1)[1].split("\n## ", 1)[0]
        embedded = re.findall(r"!\[[^\]]*\]\(figures/([a-z-]+)-panel\.png\)", section)
        for stem in ("spectrum", "sensor", "reference", *self.manuscript_cases):
            with self.subTest(plate=stem):
                self.assertEqual(embedded.count(stem), 1)
                self.assertIn(f"](figures/{stem}-panel.pdf)", section)
                self.assertIn(f"](examples/{stem}_panel.py)", section)
                self.assertTrue((ROOT / "examples" / f"{stem}_panel.py").is_file())
                if stem in self.manuscript_cases:
                    self.assertIn(f"](assets/plans/{stem}.json)", section)

    def test_gallery(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        refs = load()
        names = ["reference", "sensor", "spectrum", "physics", "chemistry", "biology",
                 *self.manuscript_cases]
        for name in names:
            with self.subTest(plate=name):
                plan_path = "assets/panel-plan.json" if name == "reference" else f"assets/plans/{name}.json"
                plan = json.loads((ROOT / plan_path).read_text(encoding="utf-8"))
                self.assertEqual(check(plan, refs), (8, 2))
                self.assertEqual([q["id"].lower() for q in plan["panels"]], list("abcdefghij"))
                png = "figures/demo-spatial.png" if name == "physics" else f"figures/{name}-panel.png"
                pdf = f"figures/{name}-panel.pdf"
                for file in [plan_path, png, pdf]:
                    self.assertIn("]("+file+")", readme, file)
                with (ROOT / pdf).open("rb") as fh:
                    self.assertEqual(fh.read(5), b"%PDF-")
                with Image.open(ROOT / png) as image:
                    w, h = plan["page_mm"]
                    self.assertAlmostEqual(image.width/image.height, w/h, delta=.002)
                    self.assertGreaterEqual(image.width, int(w/25.4*300))
                    image.verify()
