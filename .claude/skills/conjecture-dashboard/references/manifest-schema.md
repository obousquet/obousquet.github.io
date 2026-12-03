# Conjecture Dashboard Manifest Schema

Reference schema for `dashboard.json` (or `*dashboard*.json`), rendered by
`scripts/render_conjecture_dashboard.py`.

## Top-Level Fields

- `title`, `description` (preferred over legacy `subtitle`): campaign heading
  and short overview.
- `version` (monotonic integer) and `updated` (optional date stamp): used for
  navigation staleness via `version - updated_version`, never as mathematical
  progress.
- `goal`, `honest_assessment`, `latest_progress` (preferred over legacy
  `goal_assessment`): self-contained executive overview distinguishing target
  progress, independent reusable theory, decision-changing learning, and
  supporting verification.
- `navigation`: optional list `{label, href, description}` of top topic cards
  (`.md` links rewrite automatically to generated HTML previews preserving
  `#fragment` anchors).
- `proof_costs` (optional Markdown table) and `proof_costs_title` (default
  `"Benchmark proof costs"`).
- `reading_guide` and `reading_guide_title` (default `"Definitions by topic and
  how to read the results"`): collapsible glossary split on `###` headings.
- `barriers`: optional obstructions `[{id, label, description, authority, links}]`
  with `authority` in `{proved_barrier, working_judgment}`.
- `milestones`: optional bounded outcomes
  `[{id, owner, title, outcome, conclusion, claims, date}]` with `outcome` in
  `{confirmed, refuted, done, inconclusive, parked, abandoned}`.
- `nodes`: top-level route tree.

## Node Fields

- `id` (enables `#node-<id>`, DAG links, and `--touch <id>`), `label`,
  `children`.
- `kind`: `classification`, `problem`, `route`, `reduction`, `conjecture`,
  `counterexample`, `lemma`, `tool`, or `archive` (`route` only for an actual
  proof approach).
- `status`: keep vocabulary compact (`active`, `stalled`, `proved`, `refuted`,
  `draft`, `tool`, `verification`, `historical`, `closed`).
- `aims_at`: optional direction on top-level fronts (`prove`, `refute`,
  `classify`, `theory`, `library`).
- `verification` vs. `review` (always keep orthogonal):
  - `verification`: `unverified`, `author_proof`, `script_verified`,
    `lean_checked`.
  - `review`: `unreviewed`, `independent_audit`, `human_reviewed`,
    `not_faithful`, `judgment` (`lean_checked` proving a vacuous encoding stays
    `not_faithful`).
- `depends_on`: upstream node `id`s; computes reverse `Used by` links and
  highlights descendants tainted by `refuted` or `not_faithful` prerequisites.
- `critical_path`: optional `{target, chain, hard_link}` on routes/problems
  with `hard_link = {id, label, why_hard, attempts_died}`.
- `death_cause` (`counterexample`, `barrier`, `proxy_loss`,
  `vacuous_or_misstated`, `missing_input`, `superseded`) and `killed_by` on
  `refuted`/`closed` nodes.
- `corrections`: `[{date, note}]` rendered above description.
- `updated_version`: integer campaign `version` when node materially changed.
- `method_role`: `exact reformulation`, `native invariant`, `census`, `proxy`,
  `local test`, `global compatibility`, `side import`, `counterexample search`,
  `tombstone`, or `publication consolidation` (tag active `census`/`proxy`/
  `local test` leaves with ledger stop rules or compatibility gates).
- `description` (legacy aliases `summary`, `summary_md`, `summary_file`),
  `description_md`, `description_file`, `links` (`{label, href}`; `1–3`
  inline, longer groups auto-collapsed).

## Dashboard audio

Optional `audio` object with `file` (an adjacent MP3 filename) and `version` (the recorded dashboard version as an integer). Preserve it when updating the briefing.
