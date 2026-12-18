---
name: theory-building
description: >-
  Develop coherent mathematical theory beyond single-route proof attempts:
  explore closures and invariants around objects (Grothendieck rising sea),
  discover generative operations and calculi with concrete models and validity
  theorems, diagnose and refine lossy representations, or construct new
  settings and two-way correspondences with explicit comparison theorems.
---

# Theory Building

When local tactics stall—or when partial proofs begin rhyming—build the
mathematical world directly: definitions, examples, constructions, invariants,
and unifying theorems. Inside a campaign, `honest-conjecture-resolution` retains
status authority; return established laws, models, and obligations to the same
campaign state, keeping developed theory visibly distinct from the initiating
conjecture's status.

Choose among the four interacting lenses below plus the Five-Hallmarks
scorecard; load [constructions and checks](references/constructions-and-checks.md)
for technical patterns and stage anchors.

## Generative Catalysts (Aim High, Verify Strictly)

- **Ask for the "ideal object."** Ask: *what ideal (seemingly impossible)
  object, if it existed, would turn this cluster of hard theorems into three
  lines—and what minimal enlargement, extra data, or renormalization lets it
  exist?*
- **Formulate bold falsifiable conjectures.** State sharp characterizations,
  exact obstruction thresholds, or universal dualities rather than cautious
  sufficient conditions, then immediately try to break them with red-team
  adversaries.
- **Test cross-problem leverage.** Check whether a proposed internal object or
  central theorem attacks a second problem outside the originating narrow prompt.

## Related Questions And Independent Results

When a conjecture resists repeated special cases, ask which phenomenon
deserves a theory of its own. For example, if proofs keep gluing graphs
along different boundaries, ask which information about a boundary determines
whether a coloring extends after *any* admissible gluing. Try to prove a
composition law or exhibit two pieces that the proposed information fails
to distinguish. Either outcome can guide a theory beyond the initial family.

Periodically review unexpected results, even during a successful direct
attack. Look for an independent question, a theorem or method that answers
it, and an example showing its reach. Compare with prior work before claiming
novelty. If these form a coherent contribution, propose a separate paper
with its central claim, evidence and open obligations. If the idea is earlier
stage, propose a distinct exploration with a decisive next test. Keep only
the material needed by the original paper there, with a precise reference
to any result it uses. Return useful tools to the driver for testing against
the original obstacle.

## 1. Territory, Closure, And Foundations

Start from concrete objects, neighboring phenomena, and extremal/boundary cases
(checking `research-knowledge` and `literature-research` first):

- **Vary and close.** Test restrictions, products, quotients, extensions,
  gluing, duals, limits, or completions. Record types, admissibility, and
  witnesses leaving the class; compare enriched presentations and ambient
  enlargements.
- **Keep three claims separate:** syntactic well-formedness, well-defined
  realization, and structural/quantitative theorems. Formal closure never proves
  existence or estimates on its own.
- **Assess cumulatively.** Judge foundations by new explanatory power, unified
  constructions, and surviving comparisons—not immediate single-turn lemmas.

## 2. Generative Operations And Calculi

When recurring arguments hide shared algebra, build syntax, semantics, and
bounds together:

- **Record mechanism, not prose.** Capture primitive operations' domains,
  admissibility, conserved data (signs, provenance, regularity, scales), and
  error propagation.
- **Compute composites & defects.** Test small composites, prove exact
  identities, calculate commutators/remainders, and let observed behavior suggest
  the algebra instead of prescribing jargon upfront.
- **Prove reliability on concrete models.** Pair leaf theorems, primitive
  admissibility, structural induction, and a root readout theorem (plus limit
  convergence if infinite). Never hide the essential bound inside an interface
  assumption without proving it on models.

## 3. Representation Refinement

When a summary or quotient loses data required by observations $Q: X \to Y$ or
operations $u$:

| Observed failure | Diagnosis and action |
|---|---|
| Concrete object violates target | Correct or refute the target itself |
| Proposed auxiliary identity fails | Revise the law; target may survive |
| Equal retained summaries give unequal $Q$ | Refine representation $\alpha$ or weaken exact recovery |
| Operation leaves object class | Enlarge objects/presentations and prove comparison |
| Identity holds, quantitative control absent | Prove the missing estimate |

- **Exact recovery vs. bounds:** exact readout $Q(x)=q(\alpha(x))$ exists iff
  $Q$ is constant on $\alpha$-fibers; refuting a common upper bound requires
  violating the bound itself. Deterministic operations also require congruence
  under $\alpha$ and matching definedness domains.
- **Meaningful repairs:** adjoin the minimal missing datum (sign, source labels,
  transition, remainder) without smuggling the unresolved problem into $\alpha$,
  and use finite partition/observable-space refinement when inputs are finite.

## 4. Settings And Two-Way Correspondences

Design new settings or dictionaries with explicit comparison obligations:

- **Enlargements & completions ($J: C \to D$):** specify test morphisms, retained
  vs. identified structure, and lost exactness/limits.
- **Correspondences ($F, G$):** specify variance and exact claim (equivalence,
  adjunction, restricted-image inverse, or partial dictionary); matching
  invariants alone never establishes equivalence.
- **Preservation vs. reflection:** reflect image theorems back with explicit
  quantifiers and effective bounds (qualitative compactness gives no uniform
  finite bounds; keep model existence separate from conservativity).

## 5. Unification Scorecard (Five Hallmarks)

At consolidation milestones in a unification or `theory-building` campaign (not
for standalone proofs), evaluate maturity across five domain-neutral hallmarks
inspired by Hairer's theory of regularity structures:

1. **Canonical internal object:** genuine object with internal laws and
   transformations, not a thin hypothesis-bundling wrapper.
2. **Heavy central engine:** one nontrivial reusable theorem carrying the core
   load and subsuming earlier ad hoc modules instead of stacking another layer.
3. **Universal-vs-native factorization:** clean split leaving a demonstrably
   smaller or more tractable native residual rather than the open core renamed.
4. **Non-obvious algebra or structural law:** unexpected identities, dualities,
   linearizations, or group/operator actions discovered from interactions rather
   than put in by hand.
5. **External leverage on hard targets:** cracks stubborn conjectures or decisive
   adversaries beyond toy benchmarks.

Score with anchored stages (`None`, `Wrapper`, `Scoped`, `Unified`,
`Breakthrough`) plus **What changed** and **Exact blocker / falsifier**—never
subjective percentages. Reading the profile (`5 -> 3 & 1 -> 2 & 4 -> back to 5`)
exposes the bottleneck; see Section 5 of
[constructions and checks](references/constructions-and-checks.md).

## Boundaries And Handoff

Use `alon-method` for one-way external theorem imports, `proof-exegesis` to
expose a proof's bare mechanism, `proof-simplification` to shorten a valid
proof, and `proof-developer` to prove a selected claim. Keep durable models,
comparisons, and exact statuses in the project's own artifacts.
