---
name: conjecture-explorer
description: >-
  Explore and test mathematical conjectures computationally before or alongside
  proofs. Designs decision-relevant experiments, extracts algebraic/dual proof
  certificates, dissects worst-case extremizers, searches for counterexamples,
  and sharpens bounds within strict compute/memory caps.
---

# Conjecture Explorer

Use computation to change the next mathematical decision—not just to confirm
small cases. Inside a campaign, `honest-conjecture-resolution` owns strategy
selection and route limits.

## 1. Design Decision-Relevant Experiments

Before coding (`explore_<topic>.py`, run via `python3`), state exact
quantifiers, tested class, and what both `pass` and `fail` change. Reconsider
if both outcomes merely trigger a bigger sweep.

| Purpose | Experiment | What it proves |
|---|---|---|
| Refute a universal claim | Targeted multi-axis adversaries & boundary cases | One verified witness refutes the exact claim; passing never proves it |
| Find an existence witness | Structured construction / bounded solver | Verified witness proves existence under checked hypotheses |
| Distinguish mechanisms | Inputs where candidate rules predict opposite outcomes | Separates rival explanations or rules out false proxies |
| Solve a finite reduction | Complete symmetry-reduced exact enumeration | Finite theorem, only with verified exhaustive coverage |
| Sharpen asymptotics | Parameterized extremizing families | Growth heuristics; conjecture the sharp threshold for proof |

Test cheap necessary conditions and exact invariants first. Distinguish
heuristics/timeouts/memory caps (`unknown`) from refutation (`false`) and avoid
testing only fixed auxiliary data when the target permits reselection.

## 2. Certificate Mining & Extremizer Anatomy

Push experiments beyond yes/no answers so computation feeds directly into proof:

- **Mine explicit certificates.** Use LP/SDP duals, Farkas multipliers,
  sum-of-squares decompositions, integer kernels, Groebner ideals, or minimal
  SAT UNSAT cores to extract structural identities or inequalities that become
  the human proof.
- **Dissect extremizers.** Optimize directly for worst-case tightness rather than
  sampling blindly; inspect tight instances' supports, spectra, symmetries, and
  tight constraints to see *what structure* forces the bound.
- **Sharpen loose conjectures.** Measure actual target vs. bound separately; if a
  conjecture holds with persistent slack on hard adversaries, search for the
  stronger/exact true statement to hand to `proof-developer` or
  `theory-building`.

## 3. Code & EC2 Resource Discipline

Keep `explore_<topic>.py` readable, record random seeds and coverage bounds,
validate on trivial positive/negative/degenerate cases first, and replay
decisive witnesses through an independent formulation before relying on them.

Check `MemAvailable` in `/proc/meminfo` before nontrivial runs and divide the 75%
ceiling across concurrent active workers (`N_workers`; never rely on swap):

```bash
mem_cap=$(awk -v n="${N_WORKERS:-1}" '/MemAvailable:/ {printf "%.0f\n", $2 * 1024 * 0.75 / n}' /proc/meminfo)
nice -n 10 prlimit --as="$mem_cap" --cpu=3600 -- python3 explore_<topic>.py ...
```

Scale conservatively (sample limits, chunking, checkpointing, symmetry
reduction, capped worker threads). Stop once the mathematical decision closes,
preserve reproducible command/range/checksums, and hand promising mechanisms to
`proof-developer` or negative mechanisms cleanly to the ledger.
