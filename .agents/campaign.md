## Existing Results Before New Work
- When the shared knowledge registry is configured, use `research-knowledge`: run
  `python3 scripts/research_knowledge.py sync`, then read a task-specific `context --campaign .
  --task 'current question'` bundle at campaign start/resume. Search before substantial new work;
  inspect original sources and corrections. Register reusable writeups as internal packets and
  run `audit` after meaningful changes. The database is a rebuildable cache, not proof authority.
- Before a substantial proof attempt, computation, or new route, check what is already known in the
  current campaign and related repositories. Recover this context after handoffs or compaction;
  the latest round and dashboard alone are not a complete account of earlier results.
- Search current and archived ledgers, theorem/proof files, result inventories, and relevant
  experiments by mathematical statement, equivalent formulations, and old terminology. Use project
  guides and cross-references to identify related repos; search their authoritative artifacts too.
  Also search the shared literature library, but do not assume it indexes campaign results.
- Inspect matching statements and proofs, including hypotheses, quantifiers, conventions, and later
  corrections. Reuse established results with a source path and theorem/round reference. Reopen a
  failed route only when a changed assumption or new ingredient escapes the recorded failure.
- Before calling a result new or reporting progress, state what it adds to the closest existing
  result. Rediscovery is reuse or verification; a stronger statement, new proof, or new application
  needs its precise difference recorded. An unsuccessful keyword search does not establish novelty.
- Keep a compact, searchable result map in the existing ledger or inventory: statements and aliases,
  status, proof/source links, known failures, and relevant related-repo links. Preserve these links in
  handoffs. Reuse recent checks for unchanged work; search again when the target or evidence changes.

### Choosing And Integrating Work

For a mathematical campaign, use `honest-conjecture-resolution` as the main driver.
It recovers prior work, chooses the research mode and next assignment, routes to
specialists, reviews their evidence, and updates the existing campaign state.
Its [specialist map](../.claude/skills/honest-conjecture-resolution/references/skill-routing.md)
is the maintained source for detailed routing; load only the skills needed now.

Literature, conjecture formulation, computation, proof, theory development,
writing, and review can inform one another in any useful order. Computation is
not a prerequisite for proof, and theory-building need not wait for a proof route
to fail. Distinguish direct conjecture progress from independent theory value.
Use the selected theory mode's cumulative review criteria while retaining the
driver's correctness standards and the user's actual scope and resource limits.


When developing higher abstractions, use
[theory-building](../.claude/skills/theory-building/SKILL.md): close objects under
meaningful constructions, develop operations with models and validity theorems,
refine representations when they lose required information, and prove explicit
comparison theorems. Keep cumulative theory development and the initiating
problem's actual status separately visible.

### Readable Campaign Updates

Every round's user-facing summary and the dashboard overview must explain the mathematical
question, what is established, what this round added, and what remains unresolved without assuming
the reader has followed earlier rounds. Define necessary terms and notation locally; replace
campaign nicknames and process jargon with their mathematical meaning. Keep assumptions, proof
status, and limits explicit, and distinguish independent theory value from progress on the original
problem. Source links support the explanation rather than substitute for it. Use the main driver's
[readable-reporting guidance](../.claude/skills/honest-conjecture-resolution/references/reporting-and-artifacts.md).
Include the campaign's public dashboard link in each round's chat summary, resolved from the shared
site's inventory and deployment guidance. Use its full HTTPS URL and indicate if updates are not
yet published; do not guess a URL or substitute a local path for an available public link.

## Skills

Choose the entry point by the task:

| Task | Entry point |
|------|-------------|
| Start, resume, or coordinate a mathematical campaign | [honest-conjecture-resolution](../.claude/skills/honest-conjecture-resolution/SKILL.md), then its specialist map |
| A focused proof, computation, search, explanation, edit, or review | The corresponding specialist directly; no campaign machinery required |
| Biomedical evidence research | [biomed-research](../.claude/skills/biomed-research/SKILL.md), which routes to domain specialists |
| A requested session retrospective or process review | [self-improve](../.claude/skills/self-improve/SKILL.md) |

Specialists inherit the assigned question, sources, assumptions, and scope. They
own execution details and return statements, evidence, limitations, and possible
new questions to the driver. They do not start competing campaign ledgers or
reset resource allowances. Skill selection does not authorize subagent spawning.

`research-knowledge` and `literature-research` support all relevant research modes:
the former retrieves campaign and sibling results and maintains internal result
records; the latter owns common source packets and source identity. Manuscripts,
proofs, and experiments remain authoritative in their owning campaign. Update
result records after substantive changes and derived views when displayed claims
change. Do not rerun every skill or rebuild every artifact after each lemma.

## Concurrent Git work

Apply these steps separately in every repository that owns changed files, including
the shared literature, knowledge registry and publication queue.

1. Fetch the upstream branch. Check `git worktree list`, `git status -sb` and
   `git rev-list --left-right --count HEAD...@{upstream}` in the main checkout.
   A clean, idle checkout that is only behind can run `git merge --ff-only @{upstream}`.
   Preserve existing local commits and edits. Report divergence if both counts are positive.
2. Use the clean, current main checkout when exclusively available. Otherwise create
   a dedicated worktree from the fetched upstream tip. For example, with origin/main,
   run `git worktree add -b <unique-branch> <new-directory> origin/main`.
   Confirm shared-library paths resolve inside the intended checkout before writing.
3. Edit, render, test and commit only the assigned changes in that checkout. Fetch
   again. If upstream advanced, integrate it in the dedicated worktree, reconcile
   source records by identity and regenerate derived pages and indexes. Recheck
   the diff. Never replace a shared inventory with a stale whole-file copy.
4. Push normally to the intended branch, for example `git push origin HEAD:main`.
   On rejection fetch and integrate again. Never force-push shared history.
   Fetch and verify `git merge-base --is-ancestor HEAD origin/main` in the publishing
   checkout. Record the published commit ID.
5. Fast-forward the original main checkout to the fetched tip only if it is clean,
   idle and has no unpublished commits. Otherwise leave it intact and report its
   status. Never copy back and recommit, cherry-pick the published patch onto main,
   reset another agent's work or stash their edits. Remove only your own clean
   temporary worktree after verification.
