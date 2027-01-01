# Research workspace

## Choose the task

- For a mathematical campaign, read [campaign workflow](.agents/campaign.md) and use
  [honest-conjecture-resolution](.claude/skills/honest-conjecture-resolution/SKILL.md)
  and its [specialist map](.claude/skills/honest-conjecture-resolution/references/skill-routing.md).
  For focused tasks use the relevant specialist directly. Use `biomed-research` for
  biomedical evidence and `self-improve` for requested retrospectives.
  Skill selection does not authorize spawning agents.
- On campaign start or resume, use `research-knowledge` when configured. Run
  `python3 scripts/research_knowledge.py sync` and read a `context --campaign . --task 'question'` bundle.
  Before new work or novelty claims, search current and archived results and related
  sibling repositories. Check original proofs, assumptions and corrections. Record
  the precise difference, update reusable results and run `audit` after substantive changes.

## Apply the relevant rules even if your client does not load them automatically

- Before mathematical writing, including chat, read [writing rules](.agents/rules/writing.md).
  Use one standard name per object. Check every potentially misleading term in context.
  Define terms before use and give the question before the contribution.
- For LaTeX or dashboard changes, read [build rules](.agents/rules/build.md). Use SyncTeX, keep tracked PDFs current and regenerate HTML with every dashboard manifest change.
- Before numerical work beyond a trivial toy run, read [computation rules](.agents/rules/computation.md). Check MemAvailable and cap each worker with prlimit --as at 75% of it divided by concurrent workers.

## Publishing shared work

Fetch before editing and before pushing. Use one commit history for each change.
If another agent owns the main checkout or it is dirty, publish from a separate
worktree based on the latest remote tip. Never repeat the commit on local main.
Follow [concurrent Git work](.agents/campaign.md#concurrent-git-work) and report
any checkout that cannot fast-forward safely.

## Finish each campaign round before starting another

- Follow the [round contract](.claude/skills/honest-conjecture-resolution/SKILL.md#before-the-next-iteration).
  Scan the manuscript for changed results. Consolidate superseded arguments with
  `ledger-to-journal-writeup` and reread new and affected proofs with `proof-simplification`.
  Commit and push scoped round changes and verify the remote each round.
- Give a self-contained dashboard overview and chat summary covering the question,
  established results, this round's contribution and unresolved issues. Distinguish
  independent theory from progress on the conjecture. Include the verified public
  dashboard URL from the shared inventory in chat and disclose unpublished changes.

## Shared Literature

Before any web search for prior work, search the common extracted literature
with `python3 scripts/research_library.py search 'terms'`. It searches titles,
identifiers, succinct result extractions, merged summaries, and project notes;
add `--sources` for full extracted text, or `--limit 0` for every hit.
Local result statements may be more useful than abstracts or web snippets.
Browse for gaps, verification, or updates after checking the local results.

Resolve the shared location from `.research-library.json`; all subjects share
one library. Use the `literature-research` skill to reuse or reserve a canonical
packet before downloading or extracting. Never start another repo-local cache.
Keep different source versions and project interpretations, and link to common
results. Existing `literature/` and `references/` links are compatibility views.
Commit source packets and refreshed indexes in the library's owning repository;
project symlinks do not stage their target files. Preserve restricted views.
