---
name: biomed-research
description: >-
  Umbrella skill for biomedical and medicine research sessions. Load at the
  beginning of a session involving diseases, drugs, supplements, molecules,
  pathways, biomarkers, clinical trials, animal studies, in vitro experiments,
  case reports, longitudinal studies, or translational claims. Routes work to
  specialized skills for literature review, study appraisal, evidence synthesis,
  and clinical translation checks while emphasizing rigorous source quality,
  human clinical relevance, safety, and uncertainty.
---

# Biomedical Research Umbrella

Route biomedical and clinical research tasks to the smallest specialized skill
set while enforcing strict separation of preclinical vs. human clinical
evidence. Always check local extracted literature first via `literature-research`
(`python3 scripts/research_library.py search 'terms'`); store new durable
packets under the `biomed` library section and never build a separate repo-local
cache.

## Routing

| User need | Load |
|---|---|
| Broad search / map evidence on X | `biomed-literature-reviewer` |
| Critically appraise one paper or trial | `biomed-study-appraiser` |
| Compare/reconcile multiple studies | `biomed-evidence-synthesizer` |
| Check human clinical translation / efficacy | `clinical-translational-checker` |
| Molecule/mechanism claimed to treat disease Y | `biomed-literature-reviewer` + `clinical-translational-checker` |

## Shared Evidence Standards

- **Separate evidence tiers explicitly:** guideline/RCT human clinical outcomes;
  human observational or biomarker data; animal models; ex vivo / organoid / *in
  vitro* / computational assays; reviews/speculation.
- **Audit core validity factors:** design & controls, sample size/power/attrition,
  clinical vs. surrogate/exploratory endpoint, dose/route/timing/duration/
  follow-up, model/species fidelity, adverse events/toxicity/interactions,
  unpublished or terminated trials, replication, and sponsor conflicts.
- **Cautious evidence labels:** `Clinically established`, `Clinically supported
  but incomplete`, `Preliminary human evidence`, `Human association only`,
  `Mechanistically plausible but clinically unproven`, `Animal-only`, `In vitro
  only`, `Mixed or inconclusive`, `Unsupported`, `Contradicted by stronger
  evidence`. Never claim clinical efficacy from animal/*in vitro* data or treat
  unvalidated biomarker changes as clinical benefit.

## Safety Boundary

Biomedical research analysis is not medical advice. For personal diagnosis,
treatment, dosing, or medication changes, direct the user to a licensed
clinician while still delivering rigorous evidence review as requested.
