"""Optional checks for PDF output when PyMuPDF is installed."""
import unittest

try:
    from scripts.check_figure_pdf import fitz, problems
except ModuleNotFoundError as err:
    if err.name != "fitz":
        raise
    fitz = None


@unittest.skipUnless(fitz, "requires PyMuPDF")
class ProofTest(unittest.TestCase):
    def test_overlaps(self):
        with fitz.open() as doc:
            page = doc.new_page()
            for y in (60, 64):
                page.insert_text((50, y), "Concentration")
            page.insert_text((20, 50), "x", fontsize=4)
            hits = list(problems(page, width_mm=184))
            for hint in ["overlap", "small", "expected page width", "check font"]:
                self.assertTrue(any(hint in line for line in hits), hits)

    def test_blank(self):
        with fitz.open() as doc:
            page = doc.new_page()
            self.assertEqual(list(problems(page)), ["no extractable text"])
