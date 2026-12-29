---
name: expository-research-writing
description: >-
  Write or revise mathematical research papers in Olivier Bousquet's expository
  style: self-contained for motivated non-experts, rich in background and
  intuition, progressive disclosure from overview to full proofs, visual aids
  (diagrams/tables), worked examples, and candid scope/limitations. Use
  mathematical-exposition instead for surveys, lecture notes, and introductory
  expositions.
---

# Expository Research Writing

Write mathematical papers that teach the domain while proving new results,
targeting a mathematically literate reader outside the immediate subfield.

## Core Principles

- **Self-contained setup:** define central objects, notation, and domain
  background cleanly before using them.
- **Standard mathematical prose:** keep intuition rigorous and subordinate to
  formal statements; avoid internal campaign nicknames and vague process jargon.
- **One name per object.** Prefer the standard term when its definition matches.
  Coin a term only for a genuinely recurring concept without a suitable name.
  State a one-off condition directly. Reserve illustrative names for concrete
  examples. Use the same term in the abstract, statements, proofs and figures.
- **Progressive disclosure:** give readers three entry points—quick conceptual
  idea (first pass), theorem-and-roadmap architecture (second pass), and full
  technical proofs/appendices (third pass). Move long technical bulk to
  appendices when it interrupts the narrative arc.

## Write the mathematics directly

Before delivering new or revised exposition, **rewrite a representative
passage without its local terminology**. Include the most vocabulary-heavy
definition or claim. A label can be defined, used consistently and repeated
throughout a note yet still make the argument harder to understand.

1. **Find hidden definitions.** Read headings, introductory prose, examples,
   statements and captions. Look for ordinary words doing technical work,
   including words inherited from earlier drafts. Ask what the reader must
   remember to understand each noun or verb. Inspect clusters together.
2. **State the objects and operations.** What set is quantified over? What
   does the function take and return? Which entries must agree? What changes,
   what stays fixed, and what quantity is minimized? Rewrite the sentence
   with the relevant answers. Preserve hypotheses, quantifier order and units.
   Use plain language alongside notation. Avoid replacing a string of names
   with a string of unexplained symbols.
3. **Compare the two readings.** Prefer the direct version whenever it is
   as clear or clearer. Keep a coined term only if it captures a recurring
   distinction that a standard term or short description cannot convey as
   clearly. Repetition caused by the author's own naming scheme is weak
   evidence. Keep established technical uses precise and ordinary prose natural.
4. **Apply the decision throughout the assigned text.** Rewrite connected
   passages, including earlier introductions, headings, tables, figure labels
   and summaries. Remove obsolete definitions. Search for surviving variants
   and reread the edited passage without the glossary. A reader should be able
   to say what is given, what is sought and what the result asserts. If the
   scope is review only, supply concrete replacement prose instead of editing.

For example, “The profile records the cheapest witness for each observation”
may conflate a minimum with a matrix attaining it. If the calculation returns
values, write “Given an integer matrix and prescribed row and column sums,
what is the smallest number of entries we must change to attain those sums?”
If the algorithm also returns a minimizing matrix, say so separately. Check the source before choosing.

Apply the [ban on mathematical jargon](#banned-mathematical-jargon) throughout
the assigned text, even when a local term passes the comparison above.

Treat other words such as *record*, *profile*, *observation*, *witness*,
*description*, *cost*, *decision*, *answer* and *reconstruction* as
prompts to inspect meaning. For example, “reconstruct the matrix from its row
sums” states an operation. “The reconstruction stage repairs the record”
leaves the reader to infer both the operation and its input.

### Banned mathematical jargon

**Ban** *price*, *marked*, *shore*, *charged*, *repair*, *pay*, *payment*,
*retained*, *descent*, *boundary* and *choice* when naming or describing mathematical
objects, quantities or operations. This includes verbs, inflections and
compounds. The only exception is a precise, established mathematical use
of that expression in the relevant field.

- Search the entire assigned text case-insensitively, including inherited
  prose, titles, diagrams, tables and glossary entries. Check variants such
  as *prices*, *charging*, *paid*, *repairs* and *choices*. Read each in context.
- For each mathematical use, identify the standard concept and verify that
  its meaning here agrees. For example, a *descent* of a permutation is an
  index $i$ with $\pi(i)>\pi(i+1)$. That convention does not justify calling
  an arbitrary reduction a “descent”. The *axiom of choice* is standard.
  Calling a feasible vector a “choice” throughout a paper is insufficiently
  precise. A local definition, repeated use or glossary entry never suffices.
- Identify the referent in the sentence and compare it with the field's
  definition. A standard word can still be misleading in a particular use.
  Keep “boundary” for the topological boundary of a set. If it means where
  the argument stops, give the last proved range and the first open case.
  Preserve “charge” for a finitely additive measure when that convention
  applies. A count assigned to a vertex needs its own justification.
- When reviewing, distinguish established uses, ordinary language, and uses
  that need verification. Check the surrounding definition or a field source
  before alleging misuse. A keyword hit alone establishes nothing.
- If unsure, check an appropriate mathematical reference or rewrite directly.
  State the actual set, map, inequality or modification. For example, if
  the claim is a counting bound, replace “each marked vertex pays for two
  repairs” with “each vertex in $S$ is incident to at most two deleted edges”
  only after checking that this is the intended bound.
- Search again after editing. Leave ordinary prose and literal details of
  concrete examples alone when they carry no mathematical meaning. Preserve
  exact quotations, cited titles and link targets.

## Remove formulaic prose

Apply the [revision check](references/prose-audit.md#before-accepting-a-revision)
as you draft. Hide each major new definition or lemma and check whether the
reader knows what it must accomplish. State the limitation of the simpler
approach when it explains the next step. For long drafts, use
`python3 scripts/math_prose.py --audit paper.pdf` to select further passages.

Apply the [prose audit](references/prose-audit.md) to the densest paragraph
and a section transition. Replace repeated previews and lists of lemma numbers
with the mathematical reason one result leads to the next. Check claims of
ease, importance and generality against the proof. Split competing conclusions
while keeping each hypothesis attached. Preserve attribution and disclosures.
Use statistics to find passages worth rereading, never to infer authorship.

## Abstract and introduction

When writing or revising a paper opening, follow the
[opening guide and worked examples](references/paper-openings.md).
Frame the question before announcing results. Give the abstract one central
contribution and explain its significance. Rebuild the motivation in the
introduction before the specialized setup. Define every necessary term and
symbol before relying on it, independently in each opening.

**Read each opening in isolation.** Cover the rest of the paper. Can a reader
identify the question, why it is difficult or useful, the main advance and its
limits? Underline the sentence carrying the main contribution. If several
unrelated claims compete, rewrite around the central question. Read forward
once more, stopping at every term whose meaning depends on later text.
Move its definition earlier, describe it directly or defer the claim. Apply
these fixes before delivery.

## Proofs, examples and remarks

Use the [worked example and reading notes](references/proofs-and-examples.md)
when writing or revising a substantial argument. Find the first move a reader
could verify but would struggle to think of. Explain what makes it useful
before carrying it out. At a change of representation, show how to interpret
the answer in the original problem. Give an example that exercises this step.

On revision, read the sentences immediately before and after each major
display. Can the reader tell why the calculation is needed and what it
establishes? Fix missing explanations where they belong. Keep a remark or
alternative proof only when it adds an insight the reader can identify.

## Paper & Theorem Architecture

1. **Motivation and landscape:** state the question, why it matters, and how it
   fits known work (without turning the introduction into a research log).
2. **Background & running examples:** supply minimal standard definitions and
   small worked examples concrete enough to revisit across sections.
3. **Main results & honest comparison:** present theorems cleanly alongside a
   compact comparison table or map stating precisely what prior results prove
   (weaker, stronger, orthogonal, different hypotheses) and avoiding unsourced
   priority or optimality claims (`literature-research` verifies comparisons).
4. **Proof strategy before proof details:** lead long proofs with a short roadmap
   explaining the main reductions, key lemmas, and where the hard step lies;
   state simpler special cases first when they illuminate the mechanism, keep
   intuition tied to lemma statements, and distinguish where a proof uses
   a hypothesis from evidence that the theorem requires it.
5. **Examples, diagrams, and tables:** include small finite or low-dimensional
   examples near non-obvious definitions, commutative/dependency diagrams, and
   summary/comparison tables only when they reduce reader load.
6. **Candid limitations:** state which assumptions appear essential vs. open,
   sharpness vs. sufficiency of bounds, method robustness, and concrete open
   directions without defensive disclaimers.

## Revision Checklist

- Can a non-expert state the problem, main results, and proof idea after
  skimming only the intro, theorem statements, and roadmaps?
- Is every central symbol defined before use? Does each worked example
  explain a step, distinguish two claims or show the scope of a result?
- Can the reader identify the objects and operations without translating
  local labels? Are limitations explicit?

When this skill conflicts with terse brevity, favor reader orientation and place
routine technical bulk in appendices; use `proof-simplification` when proofs
themselves carry avoidable mathematical machinery, and use
`mathematical-exposition` instead for surveys, lecture notes, or introductory
expositions rather than original research papers.
