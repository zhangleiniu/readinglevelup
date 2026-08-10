# Relation kinds worth hunting

A brief's value is concentrated in relations, and relations do not surface by
themselves. This is the checklist to run against a category once you have read
it. Most categories yield three or four of these; a category that yields none is
usually a category that has not been read closely enough yet.

Every relation asserted must be checkable. Citation claims are verified against
reference lists. Everything else is an argument you are making, and it should
read like one.

---

## 1. Direct lineage

One paper is a successor to, refinement of, or rebuttal of another. **Verify it
in the reference list before asserting it.**

What makes it worth writing beyond "B cites A": what B kept, what B threw away,
and whether B's own results show the trade was worth it. A successor that is
slower and more accurate is a different story from one that is strictly better,
and the abstract will not tell you which.

## 2. Same problem, opposite prescription

Two papers agree on the disease and disagree on the cure. The most valuable
relation kind, and the most often missed, because each paper only argues its own
side.

Write both prescriptions in their strongest form, then say what evidence would
distinguish them. If nobody has run that comparison, **say that** — an
unresolved question, clearly stated, is a finding.

Especially valuable when the two papers do not cite each other, which is common
when they come from different communities.

## 3. The same lesson learned twice, independently

Two papers arrive at one conclusion from different directions, neither knowing
about the other. The convergence is stronger evidence than either paper alone,
and stating it is a genuine contribution of the brief rather than a summary of
one.

Look for it where a paper reports something it clearly did not set out to find.

## 4. The same-shaped curve, measured by several systems

Several papers independently report a trade-off with the same shape — tighter
constraints buy safety and cost capability, more structure helps weak
configurations and helps strong ones less, and so on. Individually each is an
implementation detail; collected into one table, they are a property of the
problem.

Assemble the numbers into a single table with the conditions attached. Do not
average across papers whose setups differ; put them side by side and let the
shape show.

## 5. Orthogonal mechanisms against one root cause

Several papers treat the same underlying problem with mechanisms that are not in
competition — they work along different dimensions and could in principle be
combined. Worth a table of its own: direction, mechanism, what is preserved.

The question the reader will have, and that you should answer explicitly: has
anyone combined them, and if not, is there a reason?

## 6. Where the responsibility for one guarantee sits

Pick a property every paper in the category must somehow provide — termination,
isolation, correctness, staying inside budget — and ask each paper who is on the
hook for it. The answers are usually more different than the papers make them
sound, and some papers only provide the property in a weakened form they are
careful not to advertise.

## 7. The counterproposal

One paper that rejects the premise the others share. Give it its own treatment:
what premise it denies, what it offers instead, and what it concedes.

A category with a counterproposal is more interesting than one without, and
burying it as "another approach" throws away the most useful thing in the
folder.

## 8. Where the guarantee stops

Not a relation between papers so much as an axis along which to compare them,
and often the sharpest one available. For each paper: what does the guarantee
quantify over, and what falls outside?

Papers advertise the strength of a guarantee and rarely advertise its scope. Two
systems can both claim machine-checked proofs and mean wildly different things —
one covering an entire language including the parts that generate code, another
covering a local approximation in a small neighbourhood with an external
assumption imported unproved. Presenting those as equivalent because both say
"formally verified" is a serious misread, and the brief is where it gets caught.

## 9. No relation at all

If a paper genuinely stands alone — different community, different method,
different problem — say so. Manufacturing a connection to fill a slot in a table
is worse than an honest gap, and the isolation is itself informative: it usually
means the corpus owner put it there for a reason worth asking about.
