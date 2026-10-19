import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "evm-tx-failure-diagnoser",
    "foundry-invariant-scaffold",
    "web3-agent-tx-safety",
    "slither-finding-verifier",
    "rpc-event-reliability",
}


class PreviewParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.card_count = 0
        self.ids = set()
        self.labelled_by = []
        self.headings = []
        self._heading_tag = None
        self._heading_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "article" and "sw-skill-card" in attrs.get("class", "").split():
            self.card_count += 1
        if attrs.get("aria-labelledby"):
            self.labelled_by.append(attrs["aria-labelledby"])
        if tag in {"h1", "h2", "h3"}:
            self._heading_tag = tag
            self._heading_text = []

    def handle_data(self, data):
        if self._heading_tag:
            self._heading_text.append(data)

    def handle_endtag(self, tag):
        if self._heading_tag == tag:
            self.headings.append((tag, "".join(self._heading_text).strip()))
            self._heading_tag = None
            self._heading_text = []


class WebsiteContentTests(unittest.TestCase):
    def test_static_preview_has_exactly_five_skill_cards(self):
        html = (ROOT / "website-integration/preview.html").read_text(encoding="utf-8")
        parser = PreviewParser()
        parser.feed(html)
        self.assertEqual(parser.card_count, 5)
        self.assertIn("sw-skills-title", parser.ids)
        self.assertTrue(all(label in parser.ids for label in parser.labelled_by))
        self.assertEqual(len([h for h in parser.headings if h[0] == "h1"]), 1)

    def test_component_contains_every_skill_directory(self):
        component = (ROOT / "website-integration/SpellbookSkillsSection.tsx").read_text(encoding="utf-8")
        found = set(re.findall(r'slug: "([a-z0-9-]+)"', component))
        self.assertEqual(found, EXPECTED)

    def test_css_has_mobile_and_reduced_motion_support(self):
        css = (ROOT / "website-integration/spellbook-skills.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 620px)", css)
        self.assertIn("prefers-reduced-motion: reduce", css)
        self.assertIn(":focus-visible", css)


if __name__ == "__main__":
    unittest.main()
