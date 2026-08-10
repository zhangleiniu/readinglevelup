"""What is in a category, and what has been prepared for it.

Facts only. It reports the roster, the metadata each paper carries, whether its
full text has been extracted, and whether a brief already exists. It does not
decide what the brief should say, how much background the reader needs, or which
papers relate to which — all of that is yours.

Usage:
    python inventory.py --topic "<dir>"
    python inventory.py --topic "<dir>" --category "Some Category"
"""

import argparse
from pathlib import Path

from common import (BRIEF_NAME, add_topic_arg, category_of, find_topic,
                    load_records, load_taxonomy, paper_key, pdf_path, print_json,
                    records_in, resolve_category, sidecar_dir, slug)


def describe(topic: Path, records: list, category: str) -> dict:
    picked = records_in(records, category)
    ft_dir = topic / ".readinglevelup" / "fulltext"
    papers, years = [], []
    for record in picked:
        key = paper_key(record)
        year = record.get("year")
        if year:
            years.append(year)
        pdf = pdf_path(topic, record)
        papers.append({
            "key": key,
            "title": record.get("title"),
            "authors": record.get("authors") or [],
            "venue": record.get("venue"),
            "year": year,
            "has_abstract": bool(record.get("abstract")),
            "pdf_present": pdf.is_file(),
            "fulltext_extracted": (ft_dir / f"{slug(key)}.md").is_file(),
        })
    brief = topic / category / BRIEF_NAME
    return {
        "category": category,
        "count": len(papers),
        "year_range": [min(years), max(years)] if years else None,
        "brief_exists": brief.is_file(),
        "brief_path": str(brief.relative_to(topic)),
        "fulltext_missing": [p["key"] for p in papers if not p["fulltext_extracted"]],
        "papers": papers,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_topic_arg(parser)
    parser.add_argument("--category", metavar="NAME", default=None,
                        help="one category; omit to report every category")
    args = parser.parse_args()

    topic = find_topic(args.topic)
    sidecar_dir(topic)
    records = load_records(topic)
    taxonomy = load_taxonomy(topic)
    blurbs = {c.get("name"): c.get("description")
              for c in taxonomy.get("categories", []) if isinstance(c, dict)}

    if args.category:
        names = [resolve_category(topic, records, args.category)]
    else:
        names = sorted({category_of(r) for r in records if category_of(r)})

    blocks = []
    for name in names:
        block = describe(topic, records, name)
        block["description"] = blurbs.get(name)
        blocks.append(block)

    unfiled = [paper_key(r) for r in records if not category_of(r)]
    print_json({
        "topic": str(topic),
        "topic_report": (topic / "TOPIC.md").is_file(),
        "categories": blocks,
        "unfiled": unfiled,
        "note": "read TOPIC.md and the full text before drafting anything; "
                "abstract-level material is already in TOPIC.md and is not what a brief adds",
    })


if __name__ == "__main__":
    main()
