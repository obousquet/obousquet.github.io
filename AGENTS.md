# Research workspace

## Shared Literature

Before any web search for prior work, search the common extracted literature
with `python3 scripts/research_library.py search 'terms'`. It searches titles,
identifiers, succinct result extractions, merged summaries, and project notes;
add `--sources` for full extracted text, or `--limit 0` for every hit.
Local result statements may be more useful than abstracts or web snippets.
Browse for gaps, verification, or updates after checking the local results.

Resolve the shared location from `.research-library.json`; all subjects share
one library. Use the `shared-literature` skill to reuse or reserve a canonical
packet before downloading or extracting. Never start another repo-local cache.
Keep different source versions and project interpretations, and link to common
results. Existing `literature/` and `references/` links are compatibility views.
Commit source packets and refreshed indexes in the library's owning repository;
project symlinks do not stage their target files. Preserve restricted views.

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
Its [specialist map](.claude/skills/honest-conjecture-resolution/references/skill-routing.md)
is the maintained source for detailed routing; load only the skills needed now.

Literature, conjecture formulation, computation, proof, theory development,
writing, and review can inform one another in any useful order. Computation is
not a prerequisite for proof, and theory-building need not wait for a proof route
to fail. Distinguish direct conjecture progress from independent theory value.
Use the selected theory mode's cumulative review criteria while retaining the
driver's correctness standards and the user's actual scope and resource limits.


When developing higher abstractions, use the driver's
[three-process workflow](.claude/skills/honest-conjecture-resolution/references/abstraction-development.md):
close objects under meaningful constructions, develop operations with models and
validity theorems, and refine representations when they lose required information.
Choose and combine these processes according to the mathematical question; they
are not consecutive gates. Keep cumulative theory development and the initiating
problem's actual status separately visible.

### Readable Campaign Updates

Every round's user-facing summary and the dashboard overview must explain the mathematical
question, what is established, what this round added, and what remains unresolved without assuming
the reader has followed earlier rounds. Define necessary terms and notation locally; replace
campaign nicknames and process jargon with their mathematical meaning. Keep assumptions, proof
status, and limits explicit, and distinguish independent theory value from progress on the original
problem. Source links support the explanation rather than substitute for it. Use the main driver's
[readable-reporting guidance](.claude/skills/honest-conjecture-resolution/references/readable-reporting.md).
Include the campaign's public dashboard link in each round's chat summary, resolved from the shared
site's inventory and deployment guidance. Use its full HTTPS URL and indicate if updates are not
yet published; do not guess a URL or substitute a local path for an available public link.

## Skills

Choose the entry point by the task:

| Task | Entry point |
|------|-------------|
| Start, resume, or coordinate a mathematical campaign | [honest-conjecture-resolution](.claude/skills/honest-conjecture-resolution/SKILL.md), then its specialist map |
| A focused proof, computation, search, explanation, edit, or review | The corresponding specialist directly; no campaign machinery required |
| Biomedical evidence research | [biomed-research](.claude/skills/biomed-research/SKILL.md), which routes to domain specialists |
| A requested session retrospective or process review | [self-improve](.claude/skills/self-improve/SKILL.md) |

Specialists inherit the assigned question, sources, assumptions, and scope. They
own execution details and return statements, evidence, limitations, and possible
new questions to the driver. They do not start competing campaign ledgers or
reset resource allowances. Skill selection does not authorize subagent spawning.

`research-knowledge` and `shared-literature` support all relevant research modes:
the former retrieves campaign and sibling results and maintains internal result
records; the latter owns common source packets and source identity. Manuscripts,
proofs, and experiments remain authoritative in their owning campaign. Update
result records after substantive changes and derived views when displayed claims
change. Do not rerun every skill or rebuild every artifact after each lemma.

## Mathematical campaign rounds

- Before the next campaign iteration, follow the driver's
  [round contract](.claude/skills/honest-conjecture-resolution/SKILL.md#before-the-next-iteration).
  Scan the manuscript for each changed result, consolidate superseded material
  with `ledger-to-journal-writeup`, and reread new and affected proofs with
  `proof-simplification`. Commit and push each round's scoped changes and verify
  the remote, including when several rounds run in one turn.

## Mathematical vocabulary

- Prefer standard mathematical vocabulary whenever it fits the definition. Coin a term only
  for a genuinely recurring concept that lacks a suitable standard name. State one-off conditions
  directly. Reserve illustrative names for concrete examples. Use one name per object throughout
  papers, dashboards, and round summaries.
- **Banned mathematical jargon.** Do not use *price*, *marked*, *shore*, *charged*,
  *repair*, *pay*, *payment*, *retained*, *descent*, *boundary* or *choice* (including inflections
  and compounds) to name or describe mathematical objects, quantities or operations
  unless the exact use has a precise, established meaning in the relevant field.
  Check the object and operation in each occurrence. A topological boundary is
  standard. If “boundary” means the largest parameter covered by a proof,
  give that parameter and the inequality instead. A local definition, repeated use or a glossary entry cannot create an exception.
  [Check every occurrence](.claude/skills/expository-research-writing/SKILL.md#banned-mathematical-jargon)
  in the assigned text, including headings, figures, dashboards and chat summaries.

- Before delivering exposition, including pedagogical notes,
  [write the mathematics directly](.claude/skills/expository-research-writing/SKILL.md#write-the-mathematics-directly).
  Rewrite the densest passage without local labels, even familiar words that
  have been defined and reused. Carry clearer wording throughout the assigned text.

### Abstracts and Introductions
- [Review each opening independently](.claude/skills/expository-research-writing/SKILL.md#abstract-and-introduction).
  Frame the research question and its significance before giving results.
  Lead the abstract toward one central contribution. Move lists of secondary results to the body.
- Begin the introduction with the problem and motivation before the specialized setup.
  Define each mathematical term and symbol before relying on it. Assume the reader may
  have skipped the abstract. Explain the previous limitation and how the main result changes it.

- [Check for formulaic prose](.claude/skills/expository-research-writing/references/prose-audit.md).
  Replace empty praise, repeated previews and claims of obviousness with the
  actual comparison or inference. Before accepting a major definition or lemma,
  hide its statement and check whether the preceding text makes its purpose
  clear. Explain any missing link in the source when editing. Never infer
  authorship from prose statistics.

### Writing proofs
- Explain why the decisive step works and what suggested it. Use a small example
  that exercises the step. In [proofs, examples and remarks](.claude/skills/expository-research-writing/references/proofs-and-examples.md),
  distinguish a failed argument from a false conclusion. Support claims of necessity.
