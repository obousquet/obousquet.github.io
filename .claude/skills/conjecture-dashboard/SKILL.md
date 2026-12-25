---
name: conjecture-dashboard
description: >-
  Maintain and render a tree-shaped HTML dashboard for a conjecture campaign.
  Use when a project has multiple live routes, ledgers, side drafts, or
  verifier scripts and needs an at-a-glance status view with links to the
  source-of-truth files.
---

# Conjecture Dashboard

Build a compact visual navigation surface over an authored JSON manifest
(`dashboard.json` or `*dashboard*.json`) rendered by
`scripts/render_conjecture_dashboard.py`. The manifest is the route-tree source
of truth, never a replacement for the ledger or proofs. For full field names,
see [manifest schema](references/manifest-schema.md).

## Core Contract & Views

- **Multi-view output:** the renderer builds **Tree** and **Board** (Front ×
  Status) tabs, instant `/` search, conditional **Dependencies** (when
  `depends_on` is set) and **Graveyard** (when `refuted`/`closed`/`death_cause`
  exist) tabs, plus top **Critical Paths & Bottlenecks** / **Barriers &
  Milestones** panels when configured.
- **Keep granularity at theorems and active cruxes.** Never pad the tree with
  micro-lemmas or routine helper negations.
- **Visual & status grammar:** solid left borders mark settled nodes (`proved`,
  `refuted`, `closed`, `tool`, `verification`, `historical`); dashed borders
  mark unsettled nodes (`active`, `stalled`, `draft`). Keep `verification`
  (`author_proof`, `script_verified`, `lean_checked`) strictly separate from
  `review` (`not_faithful` when a formal statement misses intent) and `status`.
- **Reconcile hypotheses honestly:** display required input hypotheses on proved
  construction leaves; never let a conditional assembly read as an
  unconditional existence proof, nor let a special subfamily appear equivalent
  to the unrestricted conjecture. Link shared dependencies to one owner.

## Language, Math & Markdown Hygiene

Follow [reporting and artifact guidance](../honest-conjecture-resolution/references/reporting-and-artifacts.md)
across `goal`, `honest_assessment`, `latest_progress`, and changed nodes:

- Rewrite summaries in place as concise **current-state** prose—never stacked
  append-only logs or per-iteration chronological tallies.
- Prune or archive superseded nodes whenever a stronger unifying theorem
  absorbs them.
- Introduce objects, hypotheses, and symbols before relying on them, and use
  informative titles (e.g. *"Coloring acyclic graphs"*) instead of undefined
  process labels (`gate`, `package`, `odometer`, `proof spine`).
- Use LaTeX delimiters (`$...$`, `$$...$$`, `\(...\)`, `\[...\]`) for math in
  manifest descriptions and Markdown preview files—never wrap math assertions
  in backticks (which suppress MathJax) or fenced code blocks unless showing
  literal code. Tables in Markdown previews should wrap cleanly across viewport
  width.

## Rendering & Maintenance Workflow

1. Check prior claims, corrections, and freshness via `research-knowledge`
   before promoting claims; search via `literature-research` when external
   papers affect routes and link canonical packets or shared indexes.
2. Put durable mathematical changes in the TeX/ledger first, then update
   `dashboard.json` only when displayed claims or route statuses change.
3. Validate integrity and render HTML:
   ```bash
   python3 scripts/render_conjecture_dashboard.py --check dashboard.json
   python3 scripts/render_conjecture_dashboard.py --bump-version --touch <id> dashboard.json dashboard.html
   ```
   Use `--strict` on `--check` to catch missing post-mortems or stale `OPEN:`
   labels; skip `--bump-version` on render-only refreshes.
4. Keep tracked `dashboard.json` and `dashboard.html` committed together, ignore
   generated `*.md.html` side previews in `.gitignore`, link `dashboard.html`
   from the repo/site index, and include the campaign's full public HTTPS URL
   in round summaries per `reporting-and-artifacts.md`.

## Dashboard audio

Generate or refresh a recording only on explicit user request. From the campaign
root, use the dashboard's version number and a saved Mistral voice ID:

```bash
python3 dashboard2speech.py dashboard.json dashboard_spoken.txt \
  --version 12 --voice-id YOUR_VOICE_ID
```

In workspaces that use the shared tools directly, run the script from the
ResearchTools checkout with the same campaign paths. This command uses the
Mistral SDK and `MISTRAL_API_KEY` to generate and attach a versioned MP3.
Preserve the existing `audio` attachment during ordinary dashboard updates,
including when the dashboard version advances.

## Mathematical vocabulary

- Prefer standard mathematical vocabulary whenever it fits the definition. Coin a term only
  for a genuinely recurring concept that lacks a suitable standard name. State one-off conditions
  directly. Reserve illustrative names for concrete examples. Use one name per object throughout
  papers, dashboards, and round summaries.
Check headings, nodes and summaries for competing names before defining terms.

Check all displayed text for [banned mathematical jargon](../expository-research-writing/SKILL.md#banned-mathematical-jargon),
including titles, captions and glossary entries. Remove unsupported uses
before adding definitions or links.

Before rendering, [write the mathematics directly](../expository-research-writing/SKILL.md#write-the-mathematics-directly).
Read the opening and changed nodes with definition links closed. Rewrite
any sentence that requires translating a chain of local terms to identify
the objects and the claim. Check headings, tables and linked text too.
A glossary entry or a successful renderer check cannot settle this question.

## Campaign rounds

Reconcile the tree with the driver's [consolidated manuscript](../honest-conjecture-resolution/references/state-compression.md#consolidate-each-result).
Merge superseded nodes, preserve sharper exceptions and redirect proof links.
During a theory detour explain the side question's independent value and keep
the original conjecture and its exact obstacle visible. Distinguish proved
applications from possible future uses. Skip unchanged views. Return changed
sources and rendered HTML to the driver for the
[round commit and push](../honest-conjecture-resolution/references/reporting-and-artifacts.md#finish-every-campaign-round).
