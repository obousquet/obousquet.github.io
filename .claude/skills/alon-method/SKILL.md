---
name: alon-method
description: >-
  Attack a mathematical problem by importing techniques from adjacent or distant
  fields (probabilistic, polynomial, topological, spectral, geometric,
  algebraic, entropic, coding, or convex/LP methods). Use when a direct native
  proof stalls or an external encoding and theorem transfer can expose hidden
  structure.
---

# Alon Method

When native reductions stall, import a stronger viewpoint: find a neighboring or
distant theorem, encode the problem into its language, and turn the original
difficulty into the gap between true and desired hypotheses. Inside a campaign,
`honest-conjecture-resolution` tracks progress and route limits; use
`theory-building` when the task shifts to building an internal calculus,
refining representations, or constructing a full correspondence.

## Method-Import Workflow

1. **Frame the target or capability.** Decide whether the import serves an open
   conjecture or yields a general transfer principle. At a plateau, consider
   encoding the whole target rather than a convenient local subclaim.
2. **Generate bold cross-domain leaps.** Brainstorm multiple candidates and
   force at least one leap from an unfamiliar, distant field—not merely
   adjacent tweaks: probabilistic method (expectation, alteration, LLL,
   concentration, entropy compression), polynomial vanishing/Nullstellensatz,
   linear-algebra rank/eigenvalues/exterior powers, topological obstructions
   (Borsuk–Ulam, Tucker, Sperner, sheaf/homology), spectral expansion,
   Shannon/Shearer entropy, convex/LP duality or Helly–Radon, additive
   combinatorics, or algorithmic potential analyses. Use
   [examples](references/examples.md) only as analogical prompts.
3. **Hunt for a toolkit-unlocking transfer.** Look for a single missing lemma
   that imports an *entire* external toolbox rather than one fragile inequality.
4. **Write the exact dictionary & stress early.** Map objects, constraints,
   witnesses, and preserved vs. forgotten data (`signs`, `colors`,
   `compatibility`). Immediately test whether the encoding distinguishes hard
   counterexamples and equality cases; discard false proxies early.
5. **Isolate & check the missing transfer.** State the exact bridge from true
   inputs to imported hypotheses, verify why it is genuinely simpler than the
   original obstacle, and attack its weakest assumption first.
6. **Verify primary source & return cleanly.** Check the exact external theorem
   verbatim via `literature-research`, translate the conclusion back to native
   quantifiers, and verify constants and edge cases.

## Scope Of Failed Imports & Return

- Identical encoded data with opposite target status refutes *that* encoding,
  never an entire mathematical discipline (e.g., all spectral or polynomial
  methods).
- Separate verified counterexamples, proved encoding limitations, unproved
  transfer lemmas, and inconclusive searches. Return the dictionary, checked
  source, native consequence or obstruction, and next campaign recommendation.
