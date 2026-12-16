"""Verify links from the installable skill to its local examples and references."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class Documents(unittest.TestCase):
    def test_local_links(self):
        pages = [*ROOT.glob("README*.md"), ROOT / "SKILL.md", *ROOT.glob("references/*.md"),
                 *ROOT.glob("assets/reference-set/*/index.md")]
        for page in pages:
            text = page.read_text(encoding="utf-8")
            urls = re.findall(r"\]\(([^)\s]+)\)", text)
            urls += re.findall(r'<(?:a|img)\b[^>]*\b(?:href|src)="([^"]+)"', text)
            for url in urls:
                if url.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                with self.subTest(page=page.name, url=url):
                    dest = (page.parent / unquote(url.split("#")[0])).resolve()
                    self.assertTrue(dest.is_file(), str(dest))

    def test_language_links_and_resources(self):
        """Keep navigation, editable figures and reproduction instructions in sync."""
        resources = []
        for page, target, language in (("README.md", "README.zh-CN.md", "zh-CN"),
                                        ("README.zh-CN.md", "README.md", "en")):
            body = (ROOT / page).read_text(encoding="utf-8")
            button = body.split("# scifig", 1)[0]
            self.assertIn(f'<a href="{target}">', button)
            self.assertIn(f'src="assets/language/{language}.svg"', button)
            headings = re.findall(r"^#+ (.+)$", body, flags=re.M)
            anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
            for anchor in re.findall(r'(?:\]\(#|href="#)([^")]+)', body):
                with self.subTest(page=page, anchor=anchor):
                    self.assertIn(anchor, anchors)
            files = set(re.findall(r'(?:\]\(|(?:src|href)=")((?:figures|examples|assets/plans)/[^")]+)', body))
            commands = re.findall(r"```sh\n(.*?)```", body, flags=re.S)
            flag = "zh" if page.endswith(".zh-CN.md") else "en"
            self.assertIn(f"select schematic parallel --lang {flag}", body)
            resources.append((files, [c.replace(f"--lang {flag}", "--lang LANG") for c in commands]))
        self.assertEqual(*resources)
