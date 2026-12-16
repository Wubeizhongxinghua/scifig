import argparse
import json
import copy
from pathlib import Path
import shutil
import tempfile
import unittest

from PIL import Image

from scripts import reference_set as bank
from scripts.panel_plan import check, split


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = bank.load(verify=True)

    def test_nc_plates(self):
        for i in range(1, 5):
            row = self.rows[f"J8-F{i}"]
            self.assertEqual(row["collection"], "journal")
            self.assertIn("nc2025", row["tags"])
        result = bank.select(self.rows, "panel", ["dense", "asymmetric"])
        self.assertEqual(result[0]["id"], "J8-F4")

    def test_browser_data(self):
        data = (bank.ROOT / "catalog.js").read_text(encoding="utf-8")
        self.assertTrue(data.startswith("const plates = ["))
        cards = json.loads(data.partition(" = ")[2])
        self.assertEqual(data, bank.gallery_data(self.rows))
        self.assertEqual([c["id"] for c in cards], list(self.rows))
        for c in cards:
            filename = c.get("example") or c["file"]
            self.assertEqual(Path(filename).name, filename)
            self.assertTrue(self.rows[c["id"]]["path"].is_file())
            self.assertNotIn("path", c)
            if "raincloud" in c["tags"]:
                self.assertIn("雨云图", c["aliases"])

    def test_source_notes_and_local_examples(self):
        self.assertEqual(self.rows["J9-F4"]["correction"], "10.1038/s41551-025-01589-0")
        notes = [row for row in self.rows.values() if "example" in row]
        self.assertGreaterEqual(len(notes), 95)
        for r in notes:
            with self.subTest(reference=r["id"]):
                self.assertNotIn("file", r)
                self.assertNotIn("svg", r)
                self.assertNotIn("image_url", r)
                self.assertTrue(r["source"].startswith("https://"))
                self.assertTrue(r["example_label"])
                self.assertEqual(r["path"], bank.ROOT.parents[1] / "figures" / r["example"])
        for index in bank.ROOT.glob("*/catalog.json"):
            page = index.with_name("index.md").read_text(encoding="utf-8")
            self.assertEqual(page, bank.index_text(index.parent))
            for row in json.loads(index.read_text(encoding="utf-8")):
                if "example" in row:
                    self.assertIn(f"({row['source']})", page)
                    self.assertIn(f"](../../../figures/{row['example']})", page)

    def test_queries(self):
        for term in ("雨云图", "森林图", "雷达图"):
            zh = bank.select(self.rows, "plot", [term])
            self.assertEqual(zh, bank.select(self.rows, "plot", [bank.ALIASES[term]]))
            self.assertIn(bank.ALIASES[term], zh[0]["tags"])
        for lang, key in (("en", "WF-09"), ("zh", "WF-10")):
            self.assertEqual(bank.select(self.rows, "schematic", ["校准"], lang)[0]["id"], key)

    def test_sources(self):
        for prefix in ("S1", "S2", "S3", "S4", "S5", "J1", "J2", "J3", "J4", "J5", "J6", "J7"):
            self.assertTrue(any(k.startswith(prefix+"-") for k in self.rows))
        self.assertTrue(all(f"XHS-{i:02}" in self.rows for i in range(1, 12)))
        for key in ("WF-09", "WF-10"):
            self.assertIn("svg", self.rows[key])
            row = self.rows[key]
            self.assertEqual(row["format"], "example")
            for field in ("file", "svg"):
                source = bank.ROOT.parents[1] / "figures" / row[field]
                preview = bank.ROOT / "workflow" / row[field]
                self.assertEqual(bank.digest(source), bank.digest(preview))

    def test_routing(self):
        self.assertEqual(bank.select(self.rows, "schematic", ["parallel"], "zh")[0]["id"], "WF-10")
        self.assertEqual(bank.select(self.rows, "schematic", ["architecture"])[0]["id"], "WF-09")
        for kind in bank.KINDS:
            refs = bank.select(self.rows, kind, ["residual", "prediction"])
            if kind != "schematic":
                self.assertIn("XHS-01", [r["id"] for r in refs])

    def test_default_examples(self):
        for kind, first in (("plot", ["S5-F2", "XHS-01"]), ("panel", ["J6-F3", "XHS-11"])):
            refs = bank.select(self.rows, kind)
            self.assertEqual([r["id"] for r in refs[:2]], first)
            self.assertGreaterEqual(len({r["collection"] for r in refs}), 3)
            self.assertEqual(len({r["id"] for r in refs}), 4)
            self.assertEqual(bank.select(self.rows, kind, ["unmatched"]), refs)
        for lang, key in (("en", "WF-09"), ("zh", "WF-10")):
            refs = bank.select(self.rows, "schematic", lang=lang)
            self.assertEqual(refs[0]["id"], key)
            self.assertGreaterEqual(len({r["collection"] for r in refs}), 2)

    def test_tag_priority_and_required_sources(self):
        self.assertEqual(bank.select(self.rows, "plot", ["BOX"]), bank.select(self.rows, "plot", ["boxplot"]))
        self.assertIn("J4-F2", [r["id"] for r in bank.select(self.rows, "plot", ["box"])])
        self.assertEqual(bank.select(self.rows, "panel", ["paired", "difference"])[0]["id"], "S5-F2")
        for kind, required in (("schematic", "workflow"), ("panel", "journal")):
            refs = bank.select(self.rows, kind, count=1)
            self.assertEqual([r["collection"] for r in refs], [required])
            with self.assertRaisesRegex(ValueError, "count"):
                bank.select(self.rows, kind, count=0)

    def test_missing_builtin(self):
        bank.check_presets(self.rows)
        names = {"journal", "methods", "workflow", "xhs"}
        for name in names:
            remaining = {k: v for k, v in self.rows.items() if v["collection"] != name}
            with self.assertRaisesRegex(ValueError, name):
                bank.check_presets(remaining)
        incomplete = self.rows.copy()
        del incomplete["XHS-11"]
        with self.assertRaisesRegex(ValueError, "XHS-11"):
            bank.check_presets(incomplete)

    def test_missing_catalog(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "catalog.json"):
                bank.check_presets(self.rows, Path(temp) / "reference-set")

    def test_edit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "reference-set"
            shutil.copytree(bank.ROOT/"workflow", root/"workflow")
            file = Path(temp)/"new.png"
            Image.new("RGB", (37, 48)).save(file)
            args = argparse.Namespace(image=file, id="DEMO", tags=["latency"], collection="custom",
                                      replace=False, kinds=["plot"], title="Demo", source="simulation",
                                      borrow="One axis")
            bank.add(args, root)
            self.assertEqual(bank.select(bank.load(root), "plot", ["latency"])[0]["id"], "DEMO")
            with self.assertRaises(ValueError):
                bank.add(args, root)
            args.replace = True
            Image.new("RGB", (64, 48)).save(file)
            bank.add(args, root)
            self.assertEqual(bank.load(root, verify=True)["DEMO"]["pixels"], [64, 48])
            (root/"custom"/"DEMO.png").write_bytes(b"broken")
            with self.assertRaises((OSError, ValueError)):
                bank.load(root, verify=True)

    def test_source_note_validation(self):
        note = self.rows["J1-F1"]
        for bad in (dict(example="../plot.png"), dict(example="missing.png"),
                    dict(source="https://example.org/figure?param=123"),
                    dict(source="https://guest@localhost/figure"),
                    dict(example_label=""), dict(file="picture.png"), dict(svg="picture.svg")):
            with self.subTest(change=bad), self.assertRaises(ValueError):
                bank.example_path(bank.ROOT, dict(note, **bad))

    def test_shared_example_cannot_be_replaced_as_a_local_image(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "assets" / "reference-set"
            folder = root / "journal"
            folder.mkdir(parents=True)
            note = dict(self.rows["J1-F1"], example="sample.png")
            del note["collection"], note["path"]
            (folder / "catalog.json").write_text(json.dumps([note]), encoding="utf-8")
            path = Path(temp) / "figures" / note["example"]
            path.parent.mkdir()
            Image.new("RGB", (5, 5)).save(path)
            before = path.read_bytes()
            replacement = Path(temp) / "replacement.png"
            Image.new("RGB", (4, 4)).save(replacement)
            args = argparse.Namespace(id=note["id"], collection="journal", replace=True, image=replacement)
            with self.assertRaisesRegex(ValueError, "new ID"):
                bank.add(args, root)
            self.assertEqual(before, path.read_bytes())

    def test_mixed_sheet(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "comparison.png"
            bank.sheet([self.rows[k] for k in ("J9-F4", "WF-10")], output)
            with Image.open(output) as image:
                self.assertGreater(image.width, image.height)
                image.verify()

    def test_split(self):
        for n, special in [(2,1), (3,1), (5,1), (7,1), (8,2), (10,2), (15,3)]:
            self.assertEqual(split(n), (n-special, special))
        with self.assertRaises(ValueError):
            split(1)

    def test_plan(self):
        source = {"J":dict(kinds=["panel"], collection="journal")}
        good = dict(page_mm=[160, 100], references=["J"], panels=[
            dict(id="A", role="standard", box_mm=[0, 0, 100, 100], chart="scatter"),
            dict(id="B", role="custom", box_mm=[105, 0, 55, 100], chart="paired ranks",
                 question="Who changed rank?", encoding="join ranks by ID")])
        self.assertEqual(check(good, source), (1,1))
        for invalid in [dict(box_mm=[90, 0, 55, 100]), dict(box_mm=[110, 0, 55, 100]),
                        dict(encoding=""), dict(role="standard"), dict(schematic=True),
                        dict(box_mm=[105, 4, 55, 90])]:
            plan = copy.deepcopy(good)
            plan["panels"][1].update(invalid)
            with self.assertRaises(ValueError):
                check(plan, source)
        good["panels"][0]["box_mm"] = [0, 0, 55, 100]
        with self.assertRaisesRegex(ValueError, "uniform"):
            check(good, source)
