---
name: readinglevelup
description: Explain every paper in a topic folder and, above all, how they
  relate — a reading brief written for someone who has not read them. Use when
  the user wants to understand a folder of papers, wants them explained,
  compared or contrasted, asks how the papers in a directory differ or relate to
  each other, mentions READING.md or a reading brief or a study guide; or when a
  paperlevelup folder is organized and they want to actually understand it
  rather than write a survey. Not for organizing PDFs — that is paperlevelup.
  Not for writing a survey manuscript — that is surveylevelup.
---

# Reading Level Up — agent workflow

This file is your operating manual. It takes a corpus that `paperlevelup` has
already organized and produces, per category folder, a **brief**: a document
that carries a reader who has read none of these papers to the point where they
understand what each one does and — the part no summary gives them — how the
papers stand to each other.

**The reader is the whole design.** Not the corpus, not the taxonomy, not
coverage. Every rule below exists to keep one question in front of you: *can
someone who has not read these papers actually follow this?* A brief that only
makes sense to someone who has already read the corpus has failed completely,
and it fails silently — it reads fine to you, because you just read everything.

---

## Where this skill starts and stops

| | |
|---|---|
| **Upstream — `paperlevelup`** | PDFs → identified metadata → categories → `TOPIC.md`, `papers.jsonl`. Owns the corpus. |
| **This skill** | corpus → full text → a reading brief per category. Owns comprehension. |
| **Sideways — `surveylevelup`** | corpus → one defended organizing axis → a manuscript. A different job; see below. |
| **Not here** | organizing or expanding the corpus. Call `paperlevelup` for that, at any point. |

The seam is `papers.jsonl` plus the PDF tree. **This skill never writes to
either.** Its own state lives in `<topic>/.readinglevelup/`; its visible output
is `READING.md` inside each category folder.

**Why this is not `surveylevelup`.** A survey converges: its value is one
organizing axis, defended, and everything that does not serve that axis gets
cut. A brief diverges: its value is the whole picture, *including* the papers
that refuse to fit, the disagreements nobody has resolved, and the fact that two
papers solving the same problem have never cited each other. Running a survey
workflow to get a brief pays the entire cost of an extraction gate and a thesis
derivation for an artifact that then actively discards what you wanted. If the
user asks "now write this up as a survey", hand off.

## Running the scripts

The canonical checkout normally lives at `~/.claude/skills/readinglevelup/`;
Codex may discover the same directory through `~/.agents/skills/readinglevelup`.
The latter should be a symlink, not a second copy.

Call the scripts by absolute path from wherever you are — they find their own
topic folder by walking up to a directory containing `.paperlevelup/`:

```bash
python3 ~/.claude/skills/readinglevelup/scripts/inventory.py --topic "<dir>"
```

Every script prints JSON. `--topic` is the paperlevelup topic folder, which is
normally the directory the user has open. `--category` takes a category name, a
subfolder path, or an unambiguous prefix.

| Script | Does |
|---|---|
| `inventory.py` | Report each category's roster, metadata, extraction state, whether a brief exists |
| `fulltext.py` | PDFs → `.readinglevelup/fulltext/<slug>.md`, with page markers. Cached; `--force` re-extracts |
| `check.py` | Bookkeeping on a written brief: every paper linked, links resolve, skeleton sections present |

**The division of labour is the same as `paperlevelup`'s.** The scripts do text
extraction and bookkeeping and make no judgements. What the reader needs
explained, which relations are real, how much background to write, what to cut —
all yours, in conversation with the user.

---

## The reader model

**Fix the reader before you write a line, and say who they are in the brief's
own header.** The default, unless the user says otherwise:

> Solid general training in the field the corpus sits in — an undergraduate or
> master's level. **No specialization in any of the subfields the papers come
> from.** Comfortable with the general vocabulary; has never worked with the
> specific formalism, standard, or subfield machinery any individual paper
> assumes.

Concretely, for a corpus of systems and programming-languages papers, that reader
knows what a function and a type are, and does *not* know what `fork` does, what a
fixed-point combinator is for, what noninterference means, or what a Jacobian has
to do with information flow. All four have to be taught before they are used.

**The failure mode is one-directional and invisible from where you sit.** Having
just read every paper, the vocabulary feels shared and the connections feel
obvious. They are neither. Symptoms to hunt for in your own draft:

- A term used in a comparison table that was never introduced.
- A sentence that is only informative if you already know the prior work —
  "replaces the open-ended REPL of RLM" tells an unprepared reader nothing,
  because they do not know what RLM did or why its REPL was open-ended.
- A named system (`CaMeL`, `RLM`, `AgentDojo`) treated as common knowledge.
- An acronym expanded but not explained. Expanding `IFC` to "information flow
  control" is not an explanation.
- A number quoted without the scale that makes it mean something.

**Test:** for every technical noun in the brief, can you point at the sentence
where it was introduced? If not, either introduce it or cut it.

The full detection pass, and how to write background against it, is in
`references/reader-model.md`. Read it before the first brief of a project.

**Analogies are load-bearing, not decoration.** One good concrete analogy per
hard concept, and prefer mechanism over vibe: "hardware-enforced memory
isolation versus a tape-on-the-door notice" teaches the actual difference;
"very secure" teaches nothing. When an analogy is imperfect in a way that will
mislead later, say where it breaks.

---

## The unit is one category folder

One brief per category, written into that folder as `READING.md`. Categories run
roughly 4–12 papers, which is the size where relations are still fully
enumerable — and relations are the product.

A topic-level `READING.md` mapping the categories to each other is worth writing
**only after** at least two category briefs exist, and only if the categories
turn out to be genuinely related. Do not open with it.

If the user points at a whole topic folder, say which category you are starting
with and why, rather than starting all of them at once.

---

## The work

### Step 1 — inventory

```bash
python3 ~/.claude/skills/readinglevelup/scripts/inventory.py --topic "<dir>"
```

Read `TOPIC.md` too. It tells you what the corpus owner already believes about
these papers, which is worth knowing both as a starting point and as something
you may have to correct.

### Step 2 — extract full text

```bash
python3 ~/.claude/skills/readinglevelup/scripts/fulltext.py --topic "<dir>" --category "<name>"
```

**Reading full text is not optional here, and it is not a step you can trade
away.** Abstract-level material is already in `TOPIC.md`; reproducing it is how
a brief ends up worthless. Everything that makes a brief worth having is below
the abstract line:

- the actual mechanism, in enough detail that the reader could argue with it
- the ablation that reveals which component carries the result
- the failure cases, and the cells where the method loses
- **the limits the authors admit** — usually the most valuable paragraph in any
  paper, and the one that never survives into an abstract
- what the paper does *not* prove, and whether it says so

For long papers, read selectively but read the same things in each: framing and
motivation, the core mechanism, theorem statements and what they quantify over,
evaluation design, ablations, related work, limitations. Skim proofs unless a
proof's *shape* is the contribution.

### Step 3 — find the axes before writing anything

Lay the papers side by side and ask what they actually differ on. Good axes are
specific to this collection and would not have been guessable from the category
name. Generic axes (method / dataset / evaluation) mean you have not found one
yet.

Useful probes:

- What does each paper make into a first-class object that the others leave
  implicit?
- What is each one's authority — who or what is not allowed to be wrong?
- What role does each assign to the component they share?
- What does each one's guarantee actually quantify over, and where does its
  coverage stop?
- What does each one give up to get what it gets?

Two to four axes carry a whole brief. They become the columns of the comparison
table and the spine of the disagreements section.

### Step 4 — write the brief

Use `templates/READING.md` as the skeleton and `references/relations.md` for the
relation kinds worth hunting. The section order is deliberate: nobody can read a
comparison table built from vocabulary they do not have, so background comes
first, and relations come before the per-paper sections because the per-paper
sections are there to support them.

### Step 5 — check the bookkeeping

```bash
python3 ~/.claude/skills/readinglevelup/scripts/check.py --topic "<dir>" --category "<name>"
```

Clean output means every paper is linked, the links resolve, and the skeleton is
intact. It says nothing about whether the brief is any good.

### Step 6 — hand it back with its open questions

Report what you wrote, and name explicitly: which relation claims you are least
sure of, which papers you had to read shallowly, where you guessed at the
reader's level. Those are the places the user's own knowledge is worth spending.

---

## What a brief must deliver

**Two products, and the second is the one that does not exist anywhere else.**

**Per-paper depth.** What problem, what mechanism, what evidence, what it costs,
where it breaks. Enough that the reader could decide whether to read the paper.

**Cross-paper relations.** And note what follows: **a relation cannot live in a
per-paper summary.** "This is the direct successor to X" is only informative
when X is on the same page. Relations therefore need their own home in the
document — a comparison table, a lineage figure, a disagreements section — and
the per-paper sections exist to support them, not the other way round.

The relation kinds worth hunting are in `references/relations.md`. The two that
repay the most effort:

- **Same problem, opposite prescription.** Two papers that agree on the disease
  and disagree on the cure. Especially when they do not cite each other.
- **The same lesson learned twice, independently.** When two papers arrive at
  one conclusion from different directions and neither knows about the other,
  that convergence is stronger evidence than either paper alone, and stating it
  is a genuine contribution of the brief.

### Citation relations are checkable — so check them

Before you write "builds on", "responds to", "the direct successor of": open
the reference list and verify it. If the edge is not there, **say so plainly**.
"These two solve adjacent problems in the same style and do not cite each other"
is a real finding, and inventing a lineage that does not exist is a fabrication
that will survive into whatever the user writes next.

**A folder's theme is often imposed rather than organic.** Categories come from
the corpus owner, not from the literature. If the papers in a category form no
citation community, say so in the brief. It changes how the user should write
about them, and it is exactly the kind of thing the brief exists to surface.

---

## Sizing the background section

**Length is set by how many distinct fields the category spans, not by a
template.** Count the fields whose vocabulary a paper assumes without
introduction. Then:

| Fields spanned | Background section |
|---|---|
| One | A few paragraphs, or fold the terms into the per-paper sections at first use |
| Two or three | Its own section, one subsection per field |
| Four or more | Its own section, and expect it to run to a quarter of the brief |

Organize it by concept group, in the order the papers need them — never
alphabetically, never as a glossary. Mark which papers each subsection serves,
so a reader who already knows one field can skip it without hunting.

Include only what the brief actually uses. Every term introduced must be spent;
background that goes unused is a tax on the reader.

---

## Hard rules

- **The corpus is read-only.** `.paperlevelup/` and the PDFs are upstream state.
  This skill writes `READING.md` files and its own `.readinglevelup/` sidecar,
  nothing else.
- **Full text or nothing.** No paper gets written up from its abstract. If
  extraction failed and you could not read the PDF, say so in the brief where
  that paper is discussed.
- **Introduce before you use.** Every term, system name, benchmark and acronym
  gets an explanation the first time it appears — including in tables.
- **Verify every citation relation you assert**, and report the absence of
  edges as a finding rather than passing over it in silence.
- **Never recycle `TOPIC.md` prose.** If a sentence could have been written from
  the abstract, it is not doing this document's job.
- **Quote numbers with the comparison that makes them mean something.** "75%
  task completion" is noise; "75%, against 37.5% for the same system with its
  policy checks enabled" is the finding.
- **Attribute limitations to whoever said them.** The limits an author admits
  and the limits you noticed are different kinds of claim and must read
  differently.
- **The comparison table is the centerpiece, not an appendix.** If it can be
  moved to the end without loss, the brief is not relation-first yet.
- **State disagreement as disagreement.** Where papers conflict, give both
  positions their strongest form and say what would settle it. Do not smooth it
  into a consensus that nobody holds.
- **Say what you did not read.** A paper skimmed, a proof skipped, an appendix
  ignored — name it. An unmarked gap is worse than an acknowledged one.

---

## Principles

- **Write for someone who has read nothing.** The single rule this skill exists
  to enforce. Everything else is a consequence.
- **Relations are the product.** Per-paper depth is the substrate that makes
  relations legible, not the deliverable.
- **The interesting content is below the abstract line.** Ablations, failure
  cells, admitted limits, and what a theorem does *not* cover.
- **Teach the vocabulary you spend.** One concrete analogy per hard concept, and
  say where the analogy breaks.
- **Divergence, not convergence.** Keep the papers that refuse to fit, the
  unresolved arguments, and the missing citation edges. A survey cuts them; this
  is where they belong.
- **Say what you did.** Every relation claimed, every paper read shallowly,
  every place you guessed at the reader's level — state it.
