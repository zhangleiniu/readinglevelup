<div id="header" align="center">
  <h1>Reading Level Up</h1>
</div>

**Understand a folder of papers**, including the part no per-paper summary gives
you: how they stand to each other.

This is the third member of a set. [`paperlevelup`](https://github.com/zhangleiniu/paperlevelup)
turns a folder of PDFs into an organized, identified corpus.
[`surveylevelup`](https://github.com/zhangleiniu/surveylevelup) takes that
corpus and drives it to a survey manuscript. `readinglevelup` sits between them
and does neither: it produces a **reading brief** — a document that carries
someone who has read none of these papers to the point where they understand
each one and, above all, how the papers relate, differ, and disagree.

---

## What it produces

One `READING.md` per category folder:

1. **A worked example** the whole category can be pinned to
2. **Background**, sized by how many fields the papers span — the terms,
   formalisms and prior systems the papers assume and never introduce
3. **A comparison table**, the centerpiece, built on axes derived from reading
4. **Lineage** — who is answering whom, with the citation edges verified, and
   the absent edges named
5. **Per-paper depth** — mechanism, evidence, and the limits the authors admit
6. **Where they disagree**, in both sides' strongest form
7. **A reading order**, with a reason per step

## The three claims it rests on

**1. Relations cannot live in per-paper summaries.**
"This is the direct successor to X" is only informative with X on the same page.
So relations get their own home in the document — a table, a lineage figure, a
disagreements section — and the per-paper sections exist to support them, not
the other way round. Most tooling produces N summaries and calls the job done;
the thing that was actually wanted was the N×N.

**2. The reader is the design, and the default draft fails them silently.**
A brief written straight after reading the corpus is legible only to someone who
has already read the corpus — and it reads fine to its author every time. The
default reader here has solid general training and **no specialization in any
subfield the papers come from**. Every term, system name and benchmark is
introduced before use. See
[`references/reader-model.md`](references/reader-model.md).

**3. A brief diverges where a survey converges.**
A survey's value is one organizing axis, defended; everything that does not
serve it gets cut. A brief wants the whole picture — including the papers that
refuse to fit, the arguments nobody has settled, and the two papers solving the
same problem that have never cited each other. Running a survey workflow to get
a brief pays for a thesis derivation and an extraction gate, then discards
exactly what you wanted.

## How it's put together

Deliberately light. Three scripts, and they only extract text and count things:

| Script | Does |
|---|---|
| `inventory.py` | Each category's roster, metadata, extraction state, whether a brief exists |
| `fulltext.py` | PDFs → `.readinglevelup/fulltext/<slug>.md` with page markers |
| `check.py` | Every paper linked, links resolve, skeleton sections present |

There is no gate, no governance document set, no card schema, no project
scaffold. What the reader needs explained, which relations are real, how much
background to write — all judgement, all in conversation. The agent is the
orchestrator; [`SKILL.md`](SKILL.md) tells it how.

## Setup

```bash
pip install pymupdf
```

For Codex, expose this same checkout through its user-level skills directory:

```bash
mkdir -p ~/.agents/skills
ln -s ~/.claude/skills/readinglevelup ~/.agents/skills/readinglevelup
```

Keep one real copy at `~/.claude/skills/readinglevelup/` so both agents always
run the same scripts. The `name`/`description` frontmatter at the top of
`SKILL.md` controls when the skill loads; keep that block intact when editing.

## Use it

Open a `paperlevelup` topic folder and say:

> explain the papers in this folder and how they relate

or point at one category:

> write a reading brief for "Some Category"

In Claude Code, `/readinglevelup` invokes it explicitly. In Codex:

```text
$readinglevelup write a reading brief for this category
```

## Running the scripts yourself

```bash
RLU=~/.claude/skills/readinglevelup/scripts
TOPIC=~/Downloads/Papers/MyTopic

python3 $RLU/inventory.py --topic "$TOPIC"
python3 $RLU/fulltext.py  --topic "$TOPIC" --category "Some Category"
python3 $RLU/fulltext.py  --topic "$TOPIC" --all
python3 $RLU/check.py     --topic "$TOPIC" --all
```

## What lands in the topic folder

```
MyTopic/
├── TOPIC.md                     paperlevelup's report
├── <Category>/
│   ├── READING.md               the brief
│   └── [2026 arXiv]Title.pdf
├── .paperlevelup/               upstream state — read-only here
└── .readinglevelup/
    └── fulltext/<slug>.md       extracted text, cached
```

`.paperlevelup/` and the PDFs are never written to. The brief lives beside the
papers it covers, so it travels with them.

## Design notes

**Why one brief per category folder, not per topic.** Categories run 4–12
papers, which is the size where relations are still fully enumerable — and the
relations are the product. A topic-level map is worth writing only once two
category briefs exist and the categories turn out to be genuinely related.

**Why full text is mandatory.** Abstract-level material already exists in
`TOPIC.md`; a brief built from abstracts reproduces it and adds nothing. What
makes a brief worth having is below the abstract line: the ablation that shows
which component carries the result, the cells where the method loses, and the
limits the authors admit — the last of which is usually the most valuable
paragraph in a paper and never survives into its abstract.

**Why citation claims get verified.** "Builds on", "responds to", "the direct
successor of" are checkable against a reference list, and inventing one is a
fabrication that survives into whatever the user writes next. The absence of an
edge is itself a finding: a category whose papers form no citation community is
a theme the corpus owner imposed rather than one the literature formed, and that
changes how it should be written about.

**Why the background section has no fixed length.** It is sized by how many
distinct fields the category spans. A category drawing on four fields needs
roughly a quarter of the brief spent on vocabulary, and a shorter one is no use
to a reader who then cannot read the comparison table.
