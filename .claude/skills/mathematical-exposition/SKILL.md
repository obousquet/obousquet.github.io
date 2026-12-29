---
name: mathematical-exposition
description: >-
  Write or revise mathematical surveys, introductory expositions, tutorials,
  lecture notes, and book-style narratives in the Ash-Gross style:
  clash-before-tool motivation, recurring protagonist objects, explicit
  wayfinding, two-tier definitions and appendices, rigorous black-box
  interfaces, dual-track footnotes, and radical epistemic honesty. Distinct
  from expository-research-writing, which targets original research papers.
---

# Mathematical Exposition

Guide newcomers or mathematically literate outsiders into deep mathematics as a
connected narrative **without faking proofs, hiding hypotheses, or softening the
underlying objects**, distilling Avner Ash and Robert Gross's craft in *Elliptic
Tales* and *Fearless Symmetry*.

- Use `mathematical-exposition` for surveys, introductory expositions,
  tutorials, lecture notes, and book-style mathematical narratives.
- Use `expository-research-writing` for original research papers.
- Use `ledger-to-journal-writeup` for converting campaign proof ledgers into
  journal papers.

## Vocabulary

Use standard mathematical vocabulary whenever possible. Introduce a new term
only for a genuinely recurring concept with no suitable standard name. Describe
a one-off property directly. Reserve illustrative names for concrete examples.
Keep one name per object from the first intuitive explanation through the formal
definition and appendix. When revisiting a concept, vary the explanation while
keeping its name fixed.

Check for [banned mathematical jargon](../expository-research-writing/SKILL.md#banned-mathematical-jargon) throughout.
An example's literal vocabulary must not become a name for a mathematical
object merely because the example recurs.

For every pedagogical note, including Markdown and interactive guides,
[write the mathematics directly](../expository-research-writing/SKILL.md#write-the-mathematics-directly). At the transition from a running example to
a general result, rewrite the result without the story's vocabulary. Try
reading it before the example. Can a reader identify the sets, maps and
claim? Carry clearer wording through the guide, including navigation text,
controls and worked solutions. Keep the concrete story where it helps.

For a survey or note with an abstract or introduction, adapt the
[opening review](../expository-research-writing/SKILL.md#abstract-and-introduction). Frame the guiding question and the understanding
the reader will gain. Introduce the example before the formalism and define
each term before relying on it. Keep the chapter inventory out of the abstract.

## 1. Macro-Architecture: Story as a Logical Engine

- **One grand quest + recurring protagonist objects:** Declare the destination
  theorem, conjecture, or big question up front, and keep 1–3 concrete,
  computable model objects alive across the whole arc (e.g., one curve, polynomial,
  group, or matrix family revisited under geometry, algebra, and analysis).
  Re-examining familiar ground makes new abstraction feel like upgrading a
  microscope rather than changing subjects.
- **Lakatosian "clash -> forced invention" motivation:** Never open with a wall
  of dry prerequisites. Stage a concrete paradox, computational puzzle, or clash
  between naive definitions first, test explicit cases that break, and introduce
  a construction by explaining which difficulty it addresses (missing
  solutions -> closure; parallel or boundary misses -> projectivization or
  compactification; collapsing tangency -> intersection multiplicity).
- **Explicit wayfinding, transition bridges, and skip contracts:** Open major
  sections or chapters with a short set-off road map stating where we have been,
  what this section builds, what is reused downstream, and what is optional
  scenery. Insert dedicated zoom-out transition sections before crossing
  between fields, provide prerequisite/reading paths in multi-part works, and
  bracket optional technical passages inline (`Skippable detail ... End of
  skippable detail`) so readers always know what is load-bearing.

## 2. Spatial Rigor: Separate Flow from Completeness, Never Omit

Popularization fails by replacing definitions with metaphors; keep every claim
honest by relocating bulk rather than deleting edge cases or hypotheses:

- **Two-tier architecture:** Split narrative momentum from formal bulk:
  1. Give an honest **working definition** in main prose—*immediately flagging
     where it is incomplete or subtly conditional*—paired with the **official
     general definition** in a section or chapter appendix.
  2. Present structural classifications and conceptual proofs in the body while
     moving heavy algebraic or computational verifications to appendices
     (candidly noting any computer-algebra assistance).
- **Radical epistemic honesty ("truth in advertising"):** Enforce sharp visual
  and verbal boundaries between *heuristic*, *fact cited without proof*,
  *proved theorem*, and *open conjecture*:
  - **Quarantine illegal heuristics:** Put scare quotes or an explicit
    heuristic warning around manipulations outside their validity/convergence
    domain, explain why the step is invalid, pass to a rigorous finite or
    regularized surrogate, and anchor the intuition in the strongest true
    theorem—stating the exact implication direction.
  - **Truth in advertising on hypotheses:** Even when a subtle technical
    condition holds automatically in all running examples, include it in the
    general statement and explain why it is there.
  - **Name exact omission boundaries:** Explicitly name excluded regimes (bad
    primes, characteristic pitfalls, non-reduced or singular strata, flatness or
    regularity hypotheses), state their structural role accurately, and cite
    sources instead of presenting a simplified case as unconditional.
- **Black-box interfaces as rigorous abstractions:** When full internal
  machinery cannot be built from scratch, formalize the black-box contract
  itself—exact inputs, outputs, indexing invariants/labels (level, weight,
  degree, conductor), finiteness or uniqueness properties, and compatibility
  laws—so readers follow real logical structure rather than loose analogies.
- **Dual-track exposition via footnotes:** Use footnotes as a quiet second
  channel for experienced readers to supply stronger hypotheses/conclusions
  (e.g., uniform vs. pointwise convergence), degenerate edge cases, redundant
  axioms, or canonical alternative constructions without cluttering main prose.
- **Justify "picky" conventions:** Explain why seemingly pedantic conventions
  (redundant generators, order of vanishing `0` for nonvanishing values,
  equivalence classes defined by net effect) are needed mid-proof and keep
  general theorems clean across all eventualities.

## 3. Micro-Pedagogy: Teaching Abstraction and Mathematical Thinking

- **Make the example do part of the reasoning.** Use the guide to
  [proofs, examples and remarks](../expository-research-writing/references/proofs-and-examples.md). Pause where the reader can predict the next step.
  Compute it, explain which feature generalizes, and prove that it does.
  Return to the example to interpret the result. Add a contrasting case
  when it exposes an actual misconception or limitation.
- **Teach the change of viewpoint.** Show the same calculation in the
  familiar and new notation. Identify what each symbol represents and
  what the new formulation makes easier. In a diagram or table, walk
  through one entry before asking the reader to infer the pattern.
- **Use a second proof selectively.** Explain what question the first
  proof left unanswered and how the next argument answers it. A brief
  exercise can let readers discover the key step. Supply its solution
  before using it further.
- **Axiom-testing probes or dramatizations (when apt):** For subtle multi-axiom
  objects, test concrete candidate instances—or use a brief structured Q&A—that
  probes each axiom in strict logical sequence to expose both rigid constraints
  and hidden freedom, never as decorative whimsy.
- **Preempt objections, steward notation, and pace humanely:** Voice sharp
  reader skepticism aloud and answer it head-on. Add short meta-mathematical
  pauses explaining why definitions are judged by usefulness, how chosen notation
  guides thought (explicitly spelling out notation grammars across related
  symbol families), and how evidence or analogies can mislead (citing genuine
  counterexamples to plausible conjectures). Use spiral repetition—restating key
  terms from a fresh concrete angle right before heavy use—and humane breathers
  before dense conceptual turns.

Run the [revision check](../expository-research-writing/references/prose-audit.md#before-accepting-a-revision).
Before the next abstraction, vary one feature of a running example and show
what the old formulation cannot explain. Skip the variation when the need
is already evident.
Remove redundant announcements and replace lists of references with the
reasoning they support. Keep the references needed to check the argument.

## 4. Revision Checklist

- Do 1–3 concrete protagonist objects recur across the narrative, and does a
  visible clash or paradox motivate each major abstraction before it is defined?
- Do major sections state explicit road maps, transition bridges, and skip
  contracts distinguishing load-bearing steps from optional enrichment?
- Are working shortcuts backed by official definitions/proofs in appendices,
  technical extras routed to dual-track footnotes, and black-box boundaries
  formalized cleanly?
- Are heuristics visually quarantined, hypotheses and omitted regimes stated with
  truth in advertising, and "picky" conventions explicitly justified?
- Can readers perform the decisive step on a small example and explain why
  it works in general? Does each return to an example teach something new?
