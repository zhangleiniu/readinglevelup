# The reader model, and how to write background for it

The one failure this skill exists to prevent: a brief that is only legible to
someone who has already read the corpus. It is worth its own document because it
is the mistake you will make by default, and because you cannot detect it by
rereading your own draft.

---

## Why the default draft fails

You write the brief immediately after reading every paper. At that moment the
vocabulary feels shared, the systems feel like common knowledge, and the
connections feel obvious — because they are, *to you, right now*. Nothing in the
draft looks wrong. The prose is accurate, the comparisons hold, the numbers are
right. It is simply unreadable by the person it was written for, and it will
read fine to you every time you check.

So it cannot be caught by rereading. It has to be caught by an explicit pass
against an explicit reader.

## Fix the reader in writing

Name the reader in the brief's own header, in two lines: what they know, and
what they specifically do not. Naming what they do not know matters more, and it
should be specific to this category:

> **Assumes:** general training in the field — comfortable with functions,
> types, processes, probability.
> **Does not assume:** operating-system internals, lambda calculus, formal
> verification, or information-flow control. §1 covers those.

That second line is the contract. Everything it names must be taught before it
is used; everything it does not name may be assumed. Writing it down converts a
vague instinct into something you can check the draft against.

## The detection pass

Reread the draft hunting only for these. Do not fix while hunting; collect
first, or you will drift back into writing and stop looking.

**Unintroduced technical nouns.** For every technical noun, point at the
sentence that introduced it. No sentence, no noun. Tables are the worst
offenders: a comparison table concentrates jargon by design, and it is read
early.

**Sentences that only work with prior context.** "Replaces the open-ended REPL
of the earlier system with a typed runtime" is empty to a reader who does not
know what the earlier system did or why its REPL being open-ended was a problem.
Either introduce the predecessor or restate the sentence so it stands alone.

**Named systems and benchmarks treated as common knowledge.** Every system named
in a comparison needs one clause saying what it is and why it is being compared
against. A benchmark needs to say what it measures and what a good score means.

**Expanded but unexplained acronyms.** Expanding an acronym is not explaining
it. The reader needs the concept, and the expansion is often actively unhelpful.

**Bare numbers.** A number with no comparison teaches nothing. Attach the
baseline, the ceiling, or the prior state of the art — whichever makes it mean
something.

**Assumed motivation.** "This is the obvious problem with X" — obvious to whom?
If the paper's motivation depends on knowing why the status quo hurts, spell out
the hurt.

## Writing the background section

**Size it by field spread, not by template.** Count the distinct fields whose
vocabulary the papers assume without introduction. One field: a few paragraphs,
or fold terms in at first use. Two or three: its own section, one subsection
each. Four or more: expect a quarter of the brief, and do not apologize for it —
a reader who cannot follow §3 has no use for a shorter §1.

**Organize by concept group, in the order the papers need them.** Never
alphabetically, never as a glossary at the back. A glossary is a lookup
structure; this is a teaching structure, and the difference is the order.

**Mark who each subsection serves.** "(needed for papers B and D)" lets a reader
who knows one field skip it cleanly instead of scanning for the parts they need.

**Spend everything you introduce.** Background that never gets used is a tax.
Cut it, however tempting the completeness.

**Teach the primitives, not the field.** The reader needs exactly enough to
follow this category. Three sentences on what a fixed-point combinator is *for*
beat a correct account of its derivation. When in doubt, ask what the brief
later requires the reader to do with the concept, and teach that.

## Analogies

One per hard concept, and it must carry mechanism rather than mood.

- **Good**: hardware-enforced memory isolation is a load-bearing wall; an
  exception handler is a sign taped to the door. The analogy transfers the
  actual property — one cannot be bypassed by the party it constrains.
- **Bad**: "isolation makes it much safer." Nothing transfers.

**Say where the analogy breaks** when the mismatch will mislead later. A reader
who takes an analogy further than it goes is worse off than one who never had
it, and they will not know they have gone too far.

Prefer analogies from the reader's assumed background over ones from everyday
life when both are available: they transfer more precisely, and they reinforce
something the reader already has.

## Calibration, when the user is in the loop

The reader is a parameter, and the user is the one who knows its value. Two
things worth asking once, early, rather than guessing repeatedly:

- Is the brief for them, or for someone they will hand it to? Those are usually
  different levels.
- Which of the fields this category spans do they already work in? Those
  subsections can be compressed to a vocabulary list.

After the first brief, ask which parts were too steep and which were
condescending. Both answers are cheap to act on and expensive to guess.
