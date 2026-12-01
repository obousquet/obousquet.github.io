---
name: clinical-translational-checker
description: >-
  Check whether biomedical claims based on animal studies, cell experiments,
  molecular mechanisms, or biomarkers have credible human clinical support. Use
  when evaluating translational relevance, clinical trials, dose realism,
  endpoints, safety, regulatory status, and whether evidence is animal-only,
  preliminary human, or clinically established.
---

# Clinical Translational Checker

Determine whether a compelling biological mechanism, animal finding, or biomarker
association has actually crossed into credible human clinical support.

## Workflow

1. **Formalize the exact claim** (`[exposure/mechanism]` -> `[outcome]` in
   `[human context]` at `[dose/timing/duration]`) and type (efficacy, safety,
   diagnostic/prognostic biomarker, causation, pathway).
2. **Locate the highest supported tier** (1 = guideline/regulatory clinical use;
   2 = replicated powered clinical-endpoint RCTs; 3 = limited human trials;
   4 = human observational; 5 = human biomarker/surrogate; 6 = animal; 7 = *in
   vitro*/ex vivo/computational; 8 = speculation), recording absent, negative,
   unpublished, or terminated higher-tier studies.
3. **Audit clinical trials & regulatory records:** phase, design, target vs.
   actual enrollment, status, results availability (flag completed-unpublished
   trials), primary/secondary clinical endpoints, comparators/blinding, and
   safety monitoring.
4. **Evaluate translation barriers:** human-achievable dose vs.
   supraphysiologic exposure, route, timing (prevention vs. treatment), clinical
   benefit vs. unvalidated surrogate/assay artifact, disease-model fidelity,
   species differences (receptors, PK/metabolism, immunity, lifespan), safety
   margins/interactions, and independent replication.
5. **Assign rating:** `Clinically established`, `Clinically supported but
   incomplete`, `Preliminary human evidence`, `Human association only`,
   `Mechanistic/animal evidence only`, `In vitro evidence only`, `Unsupported`,
   or `Contradicted by stronger clinical evidence`.

## Output & Standards

Return Precise Claim, Translation Rating, Highest Evidence Tier, Human Clinical
Evidence, Preclinical/Mechanistic Evidence, Translation Barriers table (`Dose`,
`Route/timing`, `Endpoint`, `Model/species`, `Safety`, `Replication`), Trial &
Regulatory Status, and clear Bottom Line on what can and cannot be claimed.
Never inflate animal/*in vitro* elegance or biomarker shifts into clinical
efficacy.
