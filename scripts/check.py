"""Bookkeeping checks on a written brief. It never judges the prose.

Three things a script can check without an opinion:

  coverage      every paper in the category is linked at least once
  links         every relative link in the brief resolves on disk
  sections      the skeleton's required headings are present

Everything that actually matters about a brief — whether the relations are real,
whether the background is pitched right, whether a claim survives the paper —
cannot be checked here and is not attempted.

Usage:
    python check.py --topic "<dir>" --category "Some Category"
    python check.py --topic "<dir>" --all
"""

import argparse
import re
from pathlib import Path
from urllib.parse import urlparse

from common import (BRIEF_NAME, add_topic_arg, brief_links, category_of,
                    find_topic, load_records, paper_key, print_json, records_in,
                    resolve_category)

REQUIRED_HEADINGS = [
    ("audience_note", re.compile(r"^\s*>", re.M)),
    ("comparison_table", re.compile(r"^\|.*\|.*\|", re.M)),
    ("per_paper_section", re.compile(r"^#{2,3}\s", re.M)),
]


def is_local(target: str) -> bool:
    parsed = urlparse(target)
    return not parsed.scheme and not parsed.netloc and not target.startswith("#")


def audit(topic: Path, records: list, category: str) -> dict:
    brief = topic / category / BRIEF_NAME
    if not brief.is_file():
        return {"category": category, "brief_exists": False,
                "brief_path": str(brief.relative_to(topic))}

    text = brief.read_text()
    links = brief_links(brief)
    local = [t for t in links if is_local(t)]

    broken = []
    for target in local:
        resolved = (brief.parent / target).resolve()
        if not resolved.exists():
            broken.append(target)

    linked_names = {Path(t).name for t in local}
    covered, uncovered = [], []
    for record in records_in(records, category):
        key = paper_key(record)
        (covered if key in linked_names else uncovered).append(key)

    missing_sections = [name for name, pattern in REQUIRED_HEADINGS
                        if not pattern.search(text)]

    return {
        "category": category,
        "brief_exists": True,
        "brief_path": str(brief.relative_to(topic)),
        "words": len(text.split()),
        "papers_linked": len(covered),
        "papers_total": len(covered) + len(uncovered),
        "not_linked": uncovered,
        "broken_links": broken,
        "missing_sections": missing_sections,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_topic_arg(parser)
    parser.add_argument("--category", metavar="NAME", default=None)
    parser.add_argument("--all", action="store_true", help="every category")
    args = parser.parse_args()

    topic = find_topic(args.topic)
    records = load_records(topic)

    if args.all or not args.category:
        wanted = sorted({category_of(r) for r in records if category_of(r)})
    else:
        wanted = [resolve_category(topic, records, args.category)]

    blocks = [audit(topic, records, name) for name in wanted]
    problems = sum(len(b.get("not_linked", [])) + len(b.get("broken_links", []))
                   + len(b.get("missing_sections", [])) for b in blocks)

    print_json({
        "topic": str(topic),
        "briefs": blocks,
        "problems": problems,
        "note": "clean output means the bookkeeping holds, not that the brief is good; "
                "the reader model and the relation claims are yours to defend",
    })


if __name__ == "__main__":
    main()
