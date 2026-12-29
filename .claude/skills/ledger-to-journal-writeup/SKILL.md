---
name: ledger-to-journal-writeup
description: >-
  Convert proof ledgers, route notes, exploratory drafts, or campaign archives
  into journal-style self-contained LaTeX writeups. Use to remove chronology
  and campaign jargon, rebuild definitions in logical order, audit proof
  contracts, consolidate one-use lemma chains, subsume superseded modules, and
  align drafts with published-paper structure.
---

# Ledger to Journal Writeup

Transform working notes into a logical, self-contained mathematical paper—never
a polished chronological diary. Keep historical routes and old labels out of
main prose unless a short remark clarifies why a hypothesis or obstruction is
needed.

## Incremental Pass For Each Campaign Result

Follow the driver's [manuscript scan](../honest-conjecture-resolution/references/state-compression.md#consolidate-each-result).
Read the affected sections as if writing the paper today. Put the strongest
justified statement where the reader needs it, merge overlapping arguments,
and remove obsolete claims from the introduction, comparisons and conclusion
as well as the proofs. Keep any sharper or incomparable parts explicit.
Check for [banned mathematical jargon](../expository-research-writing/SKILL.md#banned-mathematical-jargon)
even when the ledger defines the term. Rewrite unsupported uses in the paper.
When several ledger terms occur together, [write the mathematics directly](../expository-research-writing/SKILL.md#write-the-mathematics-directly).
Replace the whole explanation where needed, including terms inherited from the
original draft. Repair labels, citations and examples. Pass the revised proofs to
`proof-simplification` and return the integrated edits to the driver.
Use the full conversion below when the paper's organization needs rebuilding.

## Conversion Workflow

Work in short passes (freeze source -> theorem graph -> definitions -> proof
contracts & subsumption -> orientation & examples -> build sync) rather than
smoothing prose before contracts stabilize:

1. **Freeze one source of truth.** Pick one authoritative `.tex` file (prefer a
   proof-only companion note if proofs overwhelm the main paper) and classify
   inherited claims (`proved`, `conditional`, `computational`, `false route`) so
   old ledger phrasing never leaks upward as established theorem status.
2. **Extract the theorem graph & unify/subsume.** Build the true dependency DAG:
   - *Promote* statements with clean standalone hypotheses and independent value
     to Theorems/Propositions; *demote* local plumbing or linear chains of
     one-use lemmas into named proof steps inside one proof (`proof-simplification`
     handles deeper structural/constant compression once chronology is gone).
   - *Subsume and reduce module count:* whenever a general theorem or shared
     principle absorbs older special cases, delete or archive the superseded
     lemmas and merge overlapping proof modules instead of leaving parallel
     versions around. Strip chronological per-iteration tallies.
3. **Rebuild definitions before first use.** Give formal data, domain,
   normalization, degenerate cases, and validity/failure criteria near first use
   instead of campaign nicknames (`packet`, `gate`, `row`, `holonomy`). Apply
   the *deletion test*: if a coined name just shortens a short formula or
   condition list, inline the condition instead. Prefer standard vocabulary.
   Coin a term only for a recurring concept lacking a suitable name. Reserve
   illustrative names for concrete examples. Keep one global name per object.
4. **Audit proof contracts.** For every nontrivial step make explicit what the
   reduction transfers, which finite universe or support is fixed, what certifies
   any quotient, how every failure/minimal-counterexample exit closes, and where
   auxiliary constructions return to the original theorem. Never hide gaps under
   "by transport" or "after repair."
5. **Build the reader path & targeted examples.** Add a concise abstract/status
   opening, reading guide or dependency map for long proofs, notation table when
   symbol-dense, and small concrete examples immediately where conventions or
   counterexample barriers are subtle.
6. **Clean history & synchronize outputs.** Archive false-route archaeology;
   ensure no two active files claim to prove the same result differently; compile
   PDFs with SyncTeX (`latexmk -pdf -synctex=1 main.tex`), update dashboards or
   inventories if tracked, and commit source plus generated outputs together when
   repo policy tracks PDFs.

After removing chronological material, [check the transitions](../expository-research-writing/references/prose-audit.md#before-accepting-a-revision).
At each new junction, explain what the preceding result supplies and which
hypothesis or estimate still needs proof if the connection is unclear.

After consolidation, run the [opening review](../expository-research-writing/SKILL.md#abstract-and-introduction). Rebuild both
openings from the surviving main argument. Remove chronological inventories
and check that moving or deleting lemmas left no term used before its definition.

## Gap-Audit Checklist

Before calling a writeup journal-ready, confirm:

- Every theorem states exact hypotheses, quantifiers, and conclusions; all
  central terms and degenerate cases are defined before first use.
- Every proof branch handles all cases, names the exact closed result or order
  invoked, and transfers back to the original object cleanly.
- One-use chains are collapsed, superseded modules removed/archived, examples
  match formal definitions, and SyncTeX PDFs rebuild without stale warnings.
