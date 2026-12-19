# Readable Campaign Reporting And Artifact Discipline

Use this reference for round summaries, dashboard overviews, and synchronizing
ledgers, drafts, scripts, literature packets, and PDF builds.

## Source-Of-Truth Roles

- **TeX / side draft:** durable definitions, examples, theorems, proofs, and
  counterexamples.
- **Ledger:** active target, debt table, parked mechanisms with reopening rules,
  and next decisive tests. Update by replacement, never append-only `Update/Now`
  sedimentation; remove closed debt from open lists.
- **Dashboard (`*dashboard*.json` -> HTML):** theorem/crux-level navigation view;
  link to authoritative proofs rather than duplicating the ledger.
- **Scripts:** reproducible verifiers/diagnostics (label role: verifier vs.
  scratch; preserve entry points).
- **Literature packets:** canonical shared packets via `literature-research`
  plus internal packets via `research-knowledge`.
- **Skills:** generic reusable methods only—no project names or campaign state.

## Self-Contained Round Reports & Dashboard Overviews

Every round summary and dashboard executive overview (`goal`, `honest_assessment`,
`latest_progress`) must be intelligible to a mathematician who has not read
earlier rounds:

First [write the mathematics directly](../../expository-research-writing/SKILL.md#write-the-mathematics-directly).
In a summary, replace vague descriptions of actions with the exact result.
For instance, “the repair cost fell” leaves the reader guessing. If proved,
say “we reduced the number of entries that must change from six to four.”
Distinguish a better upper bound from an exact minimum.

Then compare the definitions behind the names in the draft and
the latest round. Where they agree, choose one standard term and use it
consistently, including in headings and tables. Keep historical aliases in
the searchable ledger. Where hypotheses differ, state the distinction.
Write one-off conditions out directly and keep example names local to their
examples. A new term needs a recurring mathematical use beyond its definition.

1. **Explain the math before naming it.** State the objects, question, and
   essential hypotheses plainly first; define campaign-specific symbols/terms at
   first use or replace private process labels (`gate`, `package`, `odometer`)
   with their mathematical meaning.
2. **State what changed and its limits.** Distinguish proof, conditional
   reduction, finite computation (exact range/exhaustive vs. sampled), and
   refutation. If the main problem did not advance, say so cleanly; explain
   independent theory value on its own merits.
3. **Put prose before links.** Links verify provenance; readers should grasp the
   result and remaining gap without opening another file.
4. **Link the public dashboard.** Include a descriptive HTTPS link (e.g.
   `[Campaign dashboard](https://...)`) resolved from the site's inventory or
   deployment config (never guessed or replaced by a `file://` path when a
   public URL is configured; state clearly if local updates are not yet
   published).

*Contrast — opaque:* "R18 closes the forest gate; C3 kills extension package."  
*Readable:* "We ask which finite graphs are 2-colorable. Beyond paths, we
proved every acyclic graph is 2-colorable (2-coloring each component by distance
parity from a root), while a triangle needs 3 colors; the open question is
whether excluding all odd cycles characterizes 2-colorability [proof link]."

## Finish Every Campaign Round

The driver owns this step once per iteration, including rounds with only a
negative finding or a cleanup. Respect explicit user limits such as local-only
work. Standalone reviews and read-only assignments do not trigger publication.

1. After [consolidation](state-compression.md#consolidate-each-result), update
   the ledger in place and repair affected result records, inventories and links.
   Rebuild changed TeX targets with `latexmk -pdf -synctex=1 main.tex` even for
   proof-only edits. Check references and the rendered proof. Leave SyncTeX
   files untracked. Use `conjecture-dashboard` when displayed content or links
   change. Validate and regenerate HTML for changed manifests or included text.
2. In each owning repository inspect the branch, upstream, outstanding commits,
   working tree and staged diff. Stage only this round's changes, including
   tracked PDFs with source and dashboard HTML with its inputs. Keep shared
   packets and indexes in their owning repository. Review the exact diff and
   commit it. Preserve unrelated work, including previously staged edits.
3. Push each round commit to its intended branch and verify the remote branch
   contains it. Avoid empty commits and retries of already published work.
   If a push would publish unrelated commits, the destination is ambiguous,
   or a push fails, preserve the local work and report the specific blocker
   and any unpushed commit. Never force-push or discard concurrent changes.
4. In chat, after the mathematical summary and dashboard link, briefly say
   what was simplified or retired, or why a candidate was retained. Give the
   commit and verified push status per changed repository or say there were
   no changes. Keep this operational detail out of the dashboard and paper.
