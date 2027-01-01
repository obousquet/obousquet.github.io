---
trigger: glob
globs: "*.py, **/*.py, *.sage, **/*.sage, *.ipynb, **/*.ipynb"
description: "Exploration scripts and memory limits for numerical work."
---

## Code for Exploration
- Exploration scripts use Python. Run with `python3 <script>` (and use `grep -rn` if `rg` is not installed).
- These scripts are quick-and-dirty by nature — correctness matters more than style.
- When writing exploration code, prioritize clarity of the mathematical logic over software engineering polish.
- Print results in a way that makes patterns visible (tables, sorted output, counterexample reports).
- For any numerical computation beyond a trivial toy run, check `MemAvailable` in `/proc/meminfo`
  before launch and cap address space with `prlimit --as` at no more than 75% of that value divided
  across concurrent active workers (`N_workers`). Do not count swap as usable memory and do not rely
  on swap to finish a computation.
- Run heavy diagnostics at lower priority, for example:
  ```bash
  mem_cap=$(awk -v n="${N_WORKERS:-1}" '/MemAvailable:/ {printf "%.0f\n", $2 * 1024 * 0.75 / n}' /proc/meminfo)
  nice -n 10 prlimit --as="$mem_cap" --cpu=3600 -- python3 <script>
  ```
- If the capped run is too small for the intended search, reduce parameters, chunk/checkpoint the
  computation, or ask before using a larger RAM fraction.
