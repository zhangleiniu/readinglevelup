"""Shared helpers: topic discovery, corpus loading, category resolution.

This skill reads a `paperlevelup` topic folder and never writes into it beyond
its own `.readinglevelup/` sidecar and the `READING.md` files it is asked to
produce. `.paperlevelup/` is upstream state and is strictly read-only here.
"""

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

SIDECAR = ".readinglevelup"
UPSTREAM = ".paperlevelup"
BRIEF_NAME = "READING.md"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def print_json(payload) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def die(message: str, **extra):
    print_json({"error": message, **extra})
    raise SystemExit(1)


# --------------------------------------------------------------------------
# topic discovery
# --------------------------------------------------------------------------

def add_topic_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--topic", metavar="DIR", default=None,
                        help="paperlevelup topic folder; defaults to walking up from cwd")


def find_topic(start=None) -> Path:
    """Walk up from `start` (or cwd) to the directory holding .paperlevelup/."""
    here = Path(start).expanduser().resolve() if start else Path.cwd().resolve()
    for candidate in [here, *here.parents]:
        if (candidate / UPSTREAM).is_dir():
            return candidate
    die("not inside a paperlevelup topic folder (no .paperlevelup/ found)",
        looked_from=str(here),
        fix="pass --topic, or run paperlevelup on this folder first")


def sidecar_dir(topic: Path) -> Path:
    path = topic / SIDECAR
    path.mkdir(parents=True, exist_ok=True)
    return path


# --------------------------------------------------------------------------
# corpus
# --------------------------------------------------------------------------

def load_records(topic: Path) -> list:
    path = topic / UPSTREAM / "papers.jsonl"
    if not path.is_file():
        die("no papers.jsonl in this topic", expected=str(path),
            fix="run paperlevelup's collect.py first")
    records = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def load_taxonomy(topic: Path) -> dict:
    path = topic / UPSTREAM / "taxonomy.json"
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError:
        return {}


def category_of(record: dict) -> str:
    """Category name, from the record if present, else the first path segment."""
    name = record.get("category")
    if name:
        return name
    rel = record.get("path") or ""
    parts = Path(rel).parts
    return parts[0] if len(parts) > 1 else ""


def resolve_category(topic: Path, records: list, wanted: str) -> str:
    """Accept a category name, a subfolder path, or a unique case-insensitive prefix."""
    names = sorted({category_of(r) for r in records if category_of(r)})
    if not wanted:
        die("no category given", available=names,
            fix="pass --category NAME, or --all to cover every category")
    probe = Path(wanted).name.strip("/")
    for name in names:
        if name == probe:
            return name
    hits = [n for n in names if n.lower().startswith(probe.lower())]
    if len(hits) == 1:
        return hits[0]
    die("category not resolved", asked=wanted, matched=hits, available=names)


def records_in(records: list, category: str) -> list:
    picked = [r for r in records if category_of(r) == category]
    return sorted(picked, key=lambda r: (r.get("year") or 0, r.get("title") or ""))


# --------------------------------------------------------------------------
# naming
# --------------------------------------------------------------------------

def slug(text: str, limit: int = 60) -> str:
    """Stable ASCII slug for a PDF basename; used for full-text filenames."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode()
    text = re.sub(r"\.pdf$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-")
    return text[:limit].strip("-").lower() or "paper"


def paper_key(record: dict) -> str:
    return record.get("key") or Path(record.get("path") or "").name


def pdf_path(topic: Path, record: dict) -> Path:
    rel = record.get("path") or paper_key(record)
    return topic / rel


# --------------------------------------------------------------------------
# brief parsing (bookkeeping only — never judges the prose)
# --------------------------------------------------------------------------

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def brief_links(brief: Path) -> list:
    """Every markdown link target in the brief, percent-decoded."""
    if not brief.is_file():
        return []
    return [unquote(m.group(1)) for m in LINK_RE.finditer(brief.read_text())]
