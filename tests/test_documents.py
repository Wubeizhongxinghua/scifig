"""Verify links from the installable skill to its local examples and references."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class Documents(unittest.TestCase):
    def test_local_links(self):
        pages = [ROOT / "README.md", ROOT / "SKILL.md", *ROOT.glob("references/*.md"),
                 *ROOT.glob("assets/reference-set/*/index.md")]
        for page in pages:
            text = page.read_text(encoding="utf-8")
            for url in re.findall(r"\]\(([^)\s]+)\)", text):
                if url.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                with self.subTest(page=page.name, url=url):
                    dest = (page.parent / unquote(url.split("#")[0])).resolve()
                    self.assertTrue(dest.is_file(), str(dest))
