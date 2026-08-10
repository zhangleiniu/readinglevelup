import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from common import (brief_links, category_of, find_topic, load_records,
                    paper_key, records_in, resolve_category, slug)
import check


RECORDS = [
    {"key": "[2026 arXiv]Alpha- A Thing.pdf",
     "path": "Cat One/[2026 arXiv]Alpha- A Thing.pdf",
     "category": "Cat One", "title": "Alpha: A Thing", "year": 2026},
    {"key": "[2024 ICML]Beta.pdf",
     "path": "Cat One/[2024 ICML]Beta.pdf",
     "category": "Cat One", "title": "Beta", "year": 2024},
    {"key": "[2025 NeurIPS]Gamma.pdf",
     "path": "Cat Two/[2025 NeurIPS]Gamma.pdf",
     "title": "Gamma", "year": 2025},        # no category field: derive from path
]


def make_topic(tmp: Path) -> Path:
    topic = tmp / "MyTopic"
    (topic / ".paperlevelup").mkdir(parents=True)
    lines = "\n".join(json.dumps(r) for r in RECORDS)
    (topic / ".paperlevelup" / "papers.jsonl").write_text(lines + "\n")
    for record in RECORDS:
        pdf = topic / record["path"]
        pdf.parent.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(b"%PDF-1.4 stub")
    return topic


class TestCorpusReading(unittest.TestCase):
    def test_category_falls_back_to_path_segment(self):
        self.assertEqual(category_of(RECORDS[0]), "Cat One")
        self.assertEqual(category_of(RECORDS[2]), "Cat Two")

    def test_records_sort_by_year_then_title(self):
        picked = records_in(RECORDS, "Cat One")
        self.assertEqual([paper_key(r) for r in picked],
                         ["[2024 ICML]Beta.pdf", "[2026 arXiv]Alpha- A Thing.pdf"])

    def test_slug_is_ascii_and_stable(self):
        key = "[2026 arXiv]λ_A- A Typed Lambda Calculus.pdf"
        self.assertEqual(slug(key), slug(key))
        self.assertTrue(all(ord(c) < 128 for c in slug(key)))
        self.assertNotIn(".pdf", slug(key))

    def test_find_topic_walks_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            topic = make_topic(Path(tmp))
            # find_topic resolves symlinks (/var -> /private/var on macOS)
            self.assertEqual(find_topic(topic / "Cat One"), topic.resolve())
            self.assertEqual(len(load_records(topic)), 3)

    def test_resolve_category_accepts_prefix_and_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            topic = make_topic(Path(tmp))
            self.assertEqual(resolve_category(topic, RECORDS, "Cat T"), "Cat Two")
            self.assertEqual(resolve_category(topic, RECORDS, "Cat One/"), "Cat One")


class TestBriefChecks(unittest.TestCase):
    def test_links_are_percent_decoded(self):
        with tempfile.TemporaryDirectory() as tmp:
            brief = Path(tmp) / "READING.md"
            brief.write_text("see [Alpha](%5B2026%20arXiv%5DAlpha-%20A%20Thing.pdf)\n")
            self.assertEqual(brief_links(brief), ["[2026 arXiv]Alpha- A Thing.pdf"])

    def test_external_links_are_not_treated_as_files(self):
        self.assertFalse(check.is_local("https://example.org/x.pdf"))
        self.assertFalse(check.is_local("#section"))
        self.assertTrue(check.is_local("[2026 arXiv]Alpha- A Thing.pdf"))

    def test_audit_reports_coverage_and_broken_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            topic = make_topic(Path(tmp))
            (topic / "Cat One" / "READING.md").write_text(
                "> reader model\n\n"
                "## 3\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n"
                "### [Alpha](%5B2026%20arXiv%5DAlpha-%20A%20Thing.pdf)\n"
                "### [Missing](nope.pdf)\n")
            result = check.audit(topic, RECORDS, "Cat One")
            self.assertTrue(result["brief_exists"])
            self.assertEqual(result["papers_linked"], 1)
            self.assertEqual(result["not_linked"], ["[2024 ICML]Beta.pdf"])
            self.assertEqual(result["broken_links"], ["nope.pdf"])
            self.assertEqual(result["missing_sections"], [])

    def test_audit_flags_a_missing_skeleton(self):
        with tempfile.TemporaryDirectory() as tmp:
            topic = make_topic(Path(tmp))
            (topic / "Cat One" / "READING.md").write_text("just prose, no table\n")
            result = check.audit(topic, RECORDS, "Cat One")
            self.assertIn("comparison_table", result["missing_sections"])
            self.assertIn("audience_note", result["missing_sections"])

    def test_missing_brief_is_reported_not_crashed(self):
        with tempfile.TemporaryDirectory() as tmp:
            topic = make_topic(Path(tmp))
            result = check.audit(topic, RECORDS, "Cat Two")
            self.assertFalse(result["brief_exists"])


if __name__ == "__main__":
    unittest.main()
