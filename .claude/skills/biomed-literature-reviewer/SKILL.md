---
name: biomed-literature-reviewer
description: >-
  Conduct thorough biomedical literature reviews across PubMed, clinical trial
  registries, systematic reviews, regulatory documents, animal studies, in vitro
  experiments, case reports, cohort studies, and randomized trials. Use when
  researching molecules, pathways, drugs, diseases, biomarkers, interventions,
  cellular behavior, or clinical evidence. Emphasizes source quality, human
  clinical relevance, study design, endpoints, replication, and uncertainty.
---

# Biomedical Literature Reviewer

Systematically map biomedical evidence and separate mechanistic plausibility
from demonstrated human clinical relevance.

## Workflow

1. **Check local shared library first** via `literature-research`
   (`python3 scripts/research_library.py search 'terms'`, adding `--sources` as
   needed; reserve absent papers in `biomed`, keep universal `key-results.md`
   separate from `project-notes/`, and commit packets/indexes in the library's
   owning repo).
2. **Scope & query expansion:** clarify population/model, intervention/exposure,
   endpoint, and clinical vs. mechanistic focus. Expand molecule/gene/drug
   aliases, MeSH terms, disease subtypes, assay names, and trial IDs across
   direct, clinical (`RCT`, `phase 2`), translational (`mouse human`), and safety
   (`adverse events`, `toxicity`) query families.
3. **Search primary sources:** PubMed/MEDLINE, ClinicalTrials.gov and trial
   registries (including completed-unpublished and terminated trials), Cochrane/
   systematic reviews, and FDA/EMA labels/reviews; mark preprints lower
   confidence. Verify cited primary studies directly rather than stopping at
   review abstracts.
4. **Classify & grade evidence:** record citation/ID, study design, species/
   strain/cell/cohort, sample size, intervention vs. comparator, dose/route/
   duration/follow-up, endpoint type (clinical vs. validated surrogate vs.
   mechanistic), effect sizes/CIs, adverse events, and funding/conflicts.
5. **Check human relevance of preclinical data:** evaluate achievable human dose,
   route/timing match, disease-pathology fidelity, species-specific biology, and
   whether endpoints are clinically meaningful.

## Output & Standards

Deliver: Review Question, Search Summary (sources, terms, counts), Evidence Map
table (`Study | Type | Population/Model | Exposure | Comparator | Endpoint |
Finding | Evidence Level`), separated **Human Clinical Evidence** vs. **Animal and
Mechanistic Evidence**, Consistency/Replication, Critical Limitations, Bottom
Line with confidence, and References. Never infer clinical efficacy from
preclinical data, equate association with causation, or omit null, negative,
terminated, or safety-relevant results.
