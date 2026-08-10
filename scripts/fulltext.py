"""PDFs -> .readinglevelup/fulltext/<slug>.md, one file per paper.

A text dump, not a commitment. Reading full text is the whole point of this
skill: a brief written from abstracts reproduces TOPIC.md, and the material that
makes a brief worth having — the actual mechanism, the ablation that shows which
part carries the result, the failure cases, the limits the authors admit — is
never in the abstract.

Page markers are kept so you can cite a page when the brief needs one.

Usage:
    python fulltext.py --topic "<dir>" --category "Some Category"
    python fulltext.py --topic "<dir>" --all
    python fulltext.py --topic "<dir>" --category "..." --force
"""

import argparse
import re
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover
    fitz = None

from common import (add_topic_arg, category_of, die, find_topic, load_records,
                    now_iso, paper_key, pdf_path, print_json, records_in,
                    resolve_category, sidecar_dir, slug)

LIGATURES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl",
             "‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "--"}


def clean(text: str) -> str:
    for bad, good in LIGATURES.items():
        text = text.replace(bad, good)
    text = re.sub(r"-\n(?=[a-z])", "", text)        # de-hyphenate line breaks
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract(topic: Path, record: dict, out_dir: Path, force: bool) -> dict:
    key = paper_key(record)
    target = out_dir / f"{slug(key)}.md"
    if target.is_file() and not force:
        return {"key": key, "status": "skipped_existing"}
    pdf = pdf_path(topic, record)
    if not pdf.is_file():
        return {"key": key, "status": "failed", "problem": "pdf not found",
                "path": str(pdf)}
    try:
        with fitz.open(pdf) as doc:
            pages = [page.get_text() for page in doc]
    except Exception as exc:                        # noqa: BLE001
        return {"key": key, "status": "failed",
                "problem": f"{type(exc).__name__}: {exc}"}
    body = "\n\n".join(f"===== PAGE {i + 1} =====\n{clean(page)}"
                       for i, page in enumerate(pages))
    if len(re.sub(r"===== PAGE \d+ =====", "", body).strip()) < 500:
        return {"key": key, "status": "failed",
                "problem": "almost no extractable text",
                "hint": "probably a scanned PDF; it needs OCR or manual handling"}
    title = (record.get("title") or "").replace('"', "")
    header = (f"---\nkey: {key}\ntitle: \"{title}\"\n"
              f"venue: {record.get('venue')}\nyear: {record.get('year')}\n"
              f"pages: {len(pages)}\nextracted: {now_iso()}\n---\n\n")
    target.write_text(header + body)
    return {"key": key, "status": "written", "pages": len(pages),
            "chars": len(body), "file": target.name}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_topic_arg(parser)
    parser.add_argument("--category", metavar="NAME", default=None)
    parser.add_argument("--all", action="store_true", help="every category")
    parser.add_argument("--force", action="store_true", help="re-extract existing files")
    args = parser.parse_args()

    if fitz is None:
        die("PyMuPDF is not installed", fix="pip install pymupdf")

    topic = find_topic(args.topic)
    records = load_records(topic)
    out_dir = sidecar_dir(topic) / "fulltext"
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.all:
        wanted = sorted({category_of(r) for r in records if category_of(r)})
    else:
        wanted = [resolve_category(topic, records, args.category)]

    results, failed = [], []
    for name in wanted:
        for record in records_in(records, name):
            outcome = extract(topic, record, out_dir, args.force)
            outcome["category"] = name
            results.append(outcome)
            if outcome["status"] == "failed":
                failed.append(outcome)

    counts = {}
    for outcome in results:
        counts[outcome["status"]] = counts.get(outcome["status"], 0) + 1

    print_json({
        "topic": str(topic),
        "categories": wanted,
        "counts": counts,
        "failed": failed,
        "fulltext_dir": str(out_dir.relative_to(topic)),
        "results": results,
        "note": "a failure here means that paper must be read from the PDF directly; "
                "never write it up from its abstract and leave the gap unstated",
    })


if __name__ == "__main__":
    main()
