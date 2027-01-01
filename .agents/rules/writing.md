---
trigger: glob
globs: "*.tex, **/*.tex, *.md, **/*.md, *dashboard*.json, **/*dashboard*.json, *dashboard*.html, **/*dashboard*.html, site.json, **/site.json"
description: "Mathematical exposition in papers, notes and public summaries."
---

Apply to mathematical exposition, including text embedded in data files. Skip unrelated tooling and metadata.

## Writing Principles

### Clarity and Precision
- Every definition must be formal, precise, and unambiguous.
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
  [Check every occurrence](../../.claude/skills/expository-research-writing/SKILL.md#banned-mathematical-jargon)
  in the assigned text, including headings, figures, dashboards and chat summaries.
- Before delivering exposition, including pedagogical notes,
  [write the mathematics directly](../../.claude/skills/expository-research-writing/SKILL.md#write-the-mathematics-directly).
  Rewrite the densest passage without local labels, even familiar words that
  have been defined and reused. Carry clearer wording throughout the assigned text.
- Notation must be introduced before use and remain consistent throughout.
- Avoid vague language in mathematical statements. When intuition is given, it supplements — never replaces — formal content.

### Abstracts and Introductions
- [Review each opening independently](../../.claude/skills/expository-research-writing/SKILL.md#abstract-and-introduction).
  Frame the research question and its significance before giving results.
  Lead the abstract toward one central contribution. Move lists of secondary results to the body.
- Begin the introduction with the problem and motivation before the specialized setup.
  Define each mathematical term and symbol before relying on it. Assume the reader may
  have skipped the abstract. Explain the previous limitation and how the main result changes it.

- [Check for formulaic prose](../../.claude/skills/expository-research-writing/references/prose-audit.md).
  Replace empty praise, repeated previews and claims of obviousness with the
  actual comparison or inference. Before accepting a major definition or lemma,
  hide its statement and check whether the preceding text makes its purpose
  clear. Explain any missing link in the source when editing. Never infer
  authorship from prose statistics.

### Self-Containedness
- The paper should be readable without requiring external references for core concepts.
- Define all key terms, even standard ones, if they are central to the arguments.
- Include a notation table or glossary when the symbol load is high.

### Proofs
- Proofs must be comprehensive, rigorous, and complete — no gaps, no hand-waving.
- Every step must be justified. Cite the exact lemma, definition, or prior result used.
- For long proofs, provide a proof sketch or roadmap before diving into details.
- Explain why the decisive step works and what suggested it. Use a small example
  that exercises the step. In [proofs, examples and remarks](../../.claude/skills/expository-research-writing/references/proofs-and-examples.md),
  distinguish a failed argument from a false conclusion. Support claims of necessity.
- When a proof has multiple cases, handle all of them explicitly.

### Examples and Intuition
- Add concrete examples generously, especially after definitions and before or after theorems.
- Examples should start simple (small n, low dimension, special cases) and build up.
- Use examples to build intuition for why a result is true, why assumptions are necessary, or what happens at boundary cases.
- Remarks connecting different parts of the paper are valuable — they help the reader see the bigger picture.

### Readability and Flow
- The paper should have a clear narrative arc: motivation, setup, results, connections.
- Transitions between sections should be smooth — explain what comes next and why.
- Balance density with accessibility: main text carries the story, appendices carry the technical weight.
- Use progressive complexity: state simplified versions of results first when it aids understanding.
