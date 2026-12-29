---
name: proof-developer
description: >-
  Develop rigorous mathematical proofs of precisely stated conjectures. Use when
  proving a target theorem, lemma, or theory law: plans backward from the
  hardest step, tries creative proof pivots (strengthening, extremizers,
  duality), audits every gap, and produces publication-ready LaTeX.
---

# Proof Developer

Construct complete, auditable mathematical arguments. In a campaign,
`honest-conjecture-resolution` owns route priority; this skill builds and
verifies the selected proof while keeping correctness distinct from target
impact.

## 1. Frame The Statement & Plan Backward

Restate the exact claim (quantifiers, domains, boundary cases, equivalence vs.
implication vs. bound). Check `research-knowledge` / `literature-research` when
a known theorem might discharge a key step—verify primary hypotheses verbatim.

- **Attack the hardest step first.** Outline the finish, isolate the most
  uncertain indispensable implication, and test or prove it before proving
  routine setup lemmas. Do not prove in paper order just because easy
  definitions sit first on the page.
- **Check joint compatibility for constructions.** Separate "hypotheses supply
  admissible inputs" from "those inputs produce the witness" and verify all
  needed choices coexist simultaneously.

## 2. Creative Proof Moves

Before settling into a routine multi-lemma grind, test higher-leverage moves:

- **Strengthen the theorem or induction hypothesis.** A stronger, cleaner,
  more invariant claim (carrying extra structural data or a tighter quantitative
  form) is often dramatically easier to close than the bare target.
- **Inspect equality and extremizers first.** Characterize tightness or test the
  known extremal/boundary instances (`conjecture-explorer`); the deciding
  identity or inequality usually lives in measuring distance from the extremizer.
- **Look for the 1-page "Book proof."** Sketch the shortest direct conceptual
  route before adding scaffolding; when an approach needs three patches in a
  row, step back or pivot (`alon-method` for an external import,
  `theory-building` if recurring proofs share hidden structure).
- **Invert, dualize, or switch coordinates.** Test contrapositive, minimax/LP
  or convex duality, variational potentials, generating functions, or probabilistic
  reinterpretation before grinding pointwise bounds.

## 3. Build & Stress Every Inference

- Keep quantifiers, implication direction (`equivalent` vs. `sufficient`), and
  parameter dependencies explicit; check `0`, empty, and boundary cases.
- For induction / minimal counterexamples: name the strict descent measure,
  verify hypothesis closure, and prove any prescribed boundary extension needed
  by the assembly rather than assuming a smaller witness respects fixed data.
- Preserve target-relevant data when passing to a proxy or quotient.
- Challenge the weakest step against concrete discriminating examples; a finite
  check can refute a dubious subclaim quickly, though passing never proves it.

## 4. Audit & Deliver

Before declaring a claim proved, verify:

- Every object and assumption is defined before use; no circularity.
- Intermediate lemmas imply exact stated hypotheses/conclusions; cited theorems
  match primary hypotheses verbatim; all cases and endpoints close.
- No gap hidden behind "clearly" or "analogously," and no computational tests or
  conditional claims silently cited as theorems.

For a manuscript proof, follow the guidance on [proofs, examples and remarks](../expository-research-writing/references/proofs-and-examples.md).
Explain why the crucial construction addresses the difficulty. At the end
of a reduction, explicitly recover the original claim. Separate a failure
of this argument from a counterexample to the theorem.

If the proof fails, preserve what is proved honestly and report the exact
unresolved implication. When promoting finished mathematics, supply crisp LaTeX
matching project macros/labels (adding a roadmap before long proofs and compiling
with SyncTeX when tracked). Once valid, consider `proof-simplification` to
strip scaffolding and `proof-exegesis` if the bare mechanism generalizes.
