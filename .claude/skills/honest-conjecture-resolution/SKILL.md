---
name: honest-conjecture-resolution
description: >-
  Main driver for mathematical research campaigns: coordinate proof,
  computation, method import, theory-building, literature, and writing skills.
  Drive open problems or sustained theory across competing routes while staying
  epistemically honest: test right adversaries, separate lossy tools from false
  targets, break micro-case plateaus, prune subsumed results, and keep ledgers,
  drafts, and dashboards synchronized. Load references on demand.
---

# Honest Conjecture Resolution

Main driver for mathematical campaigns. It owns objective selection, mode,
assignments, route reviews, subsumption/pruning, and authoritative campaign
state. Specialists return evidence and open obligations to the same state; do
not create competing ledgers. Standalone tasks need no campaign machinery.

## Focused References (Load On Demand)

- `references/skill-routing.md`: specialist map and write/review/publish routes.
- `references/swarm-coordination.md`: Antigravity `/swarm` discipline, briefs,
  five seat roles, authority separation, typed dispositions, and gates.
- `references/state-compression.md`: progress accounting, route review,
  anti-micro-case circuit breaker, manuscript consolidation, proxy/pivot checks.
- `references/reporting-and-artifacts.md`: self-contained round summaries, public
  dashboard links, ledger/TeX/dashboard ownership, and SyncTeX build sync.

## Cardinal Rules

1. **Lossy bound does not mean false target.** Measure target and proxy separately.
2. **Numerical robustness is not proof.** Pair tests against real adversaries
   with an analytic core or exact reduced lemma.
3. **Every counterexample has a scope.** Verify hypotheses and record which live
   decision changes; never minimize a witness without affecting the goal.
4. **Separate claim status, verification, review, and barriers.** Use `proved`,
   `reduced`, `conditional`, `verified computationally`, `plausible`, `stalled`,
   or `refuted`. Keep `lean_checked`/`script_verified`/`author_proof` distinct
   from independent faithfulness (`not_faithful` when statement misses intent)
   and `proved_barrier` vs. `working_judgment`.
5. **Test the vulnerable indispensable step early.** Work backward from the
   conclusion; distinguish constructing a witness from admissible inputs vs.
   proving joint input existence.
6. **Separate conjecture advance from reusable theory.** A coherent theory can
   be a major achievement before its return to the target is known; keep the
   initiating conjecture's status honest and separate.
7. **Give exploration room, then select.** Bounded creative discovery needs no
   theorem every turn; continued investment needs either a credible route to the
   conjecture or worthwhile theory within scope.
8. **Enumeration needs a decision.** Complete finite coverage when requested or
   closing a proved finite reduction; otherwise state what hypothesis a search
   distinguishes. Never extend a structural census merely because small $n$
   passed.
9. **Preserve native structure.** Before adopting a proxy or generic import,
   audit what data (signs, colors, paired layers, labels, compatibility) it
   forgets.
10. **Consolidate before continuing.** Every new result triggers manuscript
    review. Reread recent proofs, integrate improvements, then commit and push
    the round's changes before the next iteration.

## Ambition & Breakthrough Bias

Epistemic honesty guards the floor; creative ambition drives the ceiling:

- **Target the sharpest truth and smallest engine.** Prefer the strongest
  plausible characterization or single unifying theorem over safe incremental
  epsilons—then put bold claims immediately under red-team fire.
- **Dissect hard adversaries for the missing invariant.** When a construction
  breaks a route, analyze its anatomy until it names the exact hidden invariant
  or structural obstruction rather than patching around one example.
- **Collapse fronts proactively.** At milestones ask: *what single theorem would
  collapse two or three active fronts into corollaries?*

## Check Existing Results First

At campaign start/resume or before a substantial new route:

1. Use `research-knowledge` (`sync`, `context --campaign . --task '...'`,
   `search`) to recover campaign/sibling cards, corrections, and failures.
2. Search shared literature via `literature-research` before web searches.
3. If the index or `../ResearchWork` is unavailable or outside a single-repo
   sandbox, fall back cleanly to targeted `grep -rn -i` (or `rg` when installed)
   over campaign `.md`/`.tex`/`*dashboard*.json` files and record the coverage
   limit—never loop on failing index commands or build a local cache substitute.
4. Inspect original proofs/witnesses before reusing claims. Compare new results
   with the closest existing statement and record the exact addition.

## Minimal Campaign-State Invariant & Round Contract

Keep one compact opening in the active ledger answering: current exact target
and completion standard; selected mode/skills; last target advance & remaining
obligations; active theory advance (if separate); current route & proved inputs;
closest prior results; first unproved indispensable implication; effort spent
since route review; parked mechanisms and reopening criteria.

Track active targets in a compact debt row (`Claim`, `Relation`
[equivalent/necessary/sufficient/special-case/independent theory/heuristic],
`Status`, `Evidence`, `Missing implication`, `Smallest falsifier`, `Next test`).
Default review trigger for direct proof/search routes: every **4 substantive
attempts** (across names, turns, and workers; sooner on failure), or after **2
consecutive micro-case waves** (see `references/state-compression.md`). Theory
programmes use cumulative milestones instead of fixed attempt limits.

When casework stalls, explicitly consider a
[related theory question](references/state-compression.md#pursue-a-related-question)
alongside fresh attacks on the conjecture. Ask what would still be worth
discovering if the conjecture were settled tomorrow. A promising answer can
justify a temporary detour or an independent paper even without a known route
back.

### Before the next iteration

Apply this even between iterations in one user turn, including theory work.
The longer review intervals above govern strategy only.

1. For each new, strengthened, corrected or refuted result, use
   [ledger-to-journal-writeup](../ledger-to-journal-writeup/SKILL.md) to
   [scan the active manuscript](references/state-compression.md#consolidate-each-result)
   for earlier arguments it simplifies or replaces. Make the edits now.
2. Use [proof-simplification](../proof-simplification/SKILL.md) to reread
   each new or revised proof and affected earlier proofs. Apply and verify
   sound shortcuts. Resolve gaps or downgrade the claim before relying on it.
3. Before reporting, [write the mathematics directly](../expository-research-writing/SKILL.md#write-the-mathematics-directly).
   Test the densest changed passage without its local labels and apply the
   clearer wording across the affected manuscript, teaching notes, dashboard
   and chat summary. Include inherited terms, even if consistently defined.
   Check every occurrence of [banned mathematical jargon](../expository-research-writing/SKILL.md#banned-mathematical-jargon)
   across those texts, including unchanged passages within scope. Rewrite
   each mathematical use unless its exact meaning is established in the field.
   Prefer standard mathematical vocabulary. Coin a term only for a genuinely
   recurring concept without a suitable standard name. Reserve illustrative
   names for concrete examples. Use one name per object across all three.
   When a paper's main contribution, scope or terminology changes, run the
   [opening review](../expository-research-writing/SKILL.md#abstract-and-introduction). Rewrite the abstract and introduction around the
   current question and answer. Keep minor round results out of the abstract.

   Apply the [revision check](../expository-research-writing/references/prose-audit.md#before-accepting-a-revision)
   to changed arguments before closing the round. Check the transition into
   each major new lemma and where its conclusion is used. Correct the source
   now if a reader cannot tell what the step contributes.
   Remove redundant announcements and replace lists of references with the
   reasoning they support. Keep the references needed to check the argument.

4. [Close every round](references/reporting-and-artifacts.md#finish-every-campaign-round),
   including unsuccessful attempts. Sync affected artifacts, commit and push
   the round's changes, and verify the push. Report the mathematics, remaining
   gap, consolidation outcome, Git status and public dashboard link when configured.
   On resume, check for unfinished consolidation or unpublished changes first.

## Core Operating Loop & Mode Selection

1. Clarify objective (target resolution vs. standalone theory) and current mode.
2. Run the **Discovery Loop** upward and downward as mathematical structure
   emerges: *Prove (`proof-developer`) -> Simplify (`proof-simplification`) ->
   Expose Mechanism (`proof-exegesis`) -> Unify (`theory-building`) -> Attack
   Harder Targets (`proof-developer` / `conjecture-explorer`)*. Escalate to
   `theory-building` whenever 2–3 partial proofs begin rhyming—not only after
   stalling.
3. Compare 2–3 genuinely different approaches at checkpoints and select the
   smallest needed specialist set from `references/skill-routing.md`:
   - `proof-developer` (prove a selected claim) or `conjecture-explorer`
     (adversaries, extremizer mining, certificate extraction);
   - `alon-method` (distant-field import via mathematical dictionary);
   - `theory-building` (closures, calculi, refined representations,
     correspondences, Five-Hallmarks unification);
   - `proof-exegesis` (interpret an opaque proof) or `proof-simplification`
     (shorten/streamline a valid proof);
   - `lean4-formalization` (formal verification after thinker + faithfulness
     gates);
   - `literature-research` (local-first packets + primary verification);
   - `submission-prep` (scholarly preflight + arXiv clean-room bundling).
   (Domain specialists such as `concentration-inequalities` remain in
   `references/skill-routing.md`.)
4. Execute with compute hygiene; assign independent `/swarm` or subagent work
   only when authorized under `references/swarm-coordination.md`.
5. Record the outcome and run route review when triggered. Complete
   [the round contract](#before-the-next-iteration) before choosing more work.

## Compute Hygiene On EC2

The host serves the research site and may run parallel workers concurrently.

- Check `MemAvailable` in `/proc/meminfo` before nontrivial runs and never rely on
  swap. Divide the 75% ceiling across active concurrent workers (`N_workers`):
  ```bash
  mem_cap=$(awk -v n="${N_WORKERS:-1}" '/MemAvailable:/ {printf "%.0f\n", $2 * 1024 * 0.75 / n}' /proc/meminfo)
  nice -n 10 prlimit --as="$mem_cap" --cpu=3600 -- python3 scripts/explore_foo.py ...
  ```
- Start with small parameter bounds; use timeouts, chunking, checkpointing, and
  capped worker thread counts. Stop immediately if a job swaps or threatens
  host responsiveness.
