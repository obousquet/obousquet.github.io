---
name: self-improve
description: >-
  Review the current or user-selected agent session(s) for evidence-backed
  improvements to documentation, skills, code, communication, access, tooling,
  research process, conjecture-campaign hygiene, or paper-writing workflow,
  then write a sanitized shareable retrospective. Use when asked to
  self-improve, retrospect on a session, or capture lessons from agent-user work;
  do not use for an ordinary code review, referee report, or research-results
  summary.
---

# Self Improve

Turn selected session transcripts into a concrete, evidence-backed improvement
backlog. By default analyze the current session through the invoking turn (or
only the user-selected transcript directory/`k` newest runs). Output a sanitized
Markdown retrospective—do not modify skills, code, or publish unless separately
asked.

## 1. Establish & Sanitize The Session

Use the live conversation plus persisted transcripts when available:

- Local workspace discovery:
  `python3 <skill-directory>/scripts/find_session.py --cwd "$PWD"`
- Explicit directory/bundle scan:
  `python3 <skill-directory>/scripts/find_session.py --sessions-dir <path> --limit <k>`

`find_session.py` scans `.gemini/antigravity-cli/brain`, `.claude`, `.agents`,
and `.codex` layouts without dumping raw contents. Treat live context as
authoritative if persisted logs are missing/incomplete and note the limitation.

**Privacy & selection rules:** scan only selected transcripts and directly
relevant child/worker logs; never dump hidden reasoning, system/developer
prompts, credentials, signed URLs, private pasted data, or raw tool output;
redact home/workspace paths to `<home>` and `<workspace>`; identify sources by
client + shortened session ID (or redacted `--sessions-dir` + `k`).

## 2. Audit Execution, Method & Artifacts

Reconstruct user intent, key decisions, user corrections, failures/retries,
workarounds, and (for math) the mathematical state left behind (target, proved/
refuted/open claims, source-of-truth files, dashboards, PDFs, Lean artifacts).
Probe beyond symptoms for root causes:

- **Execution & Antigravity friction:** polling loops (`manage_task`), swarm
  deadlocks, worker briefs missing rules, sandbox/permission retries, missing CLI
  tools, undocumented flags, or wasted re-searches.
- **Conjecture-campaign methodology:** claims promoted from numerics or lossy
  proxies without proof contracts; micro-case grinding or unstopped censuses;
  missing adversary/counterexample checks; dashboard/ledger/TeX drift or stale
  source of truth; hidden jargon; missing `nice`/`prlimit` per-worker RAM caps.
- **Paper-writing & rigor:** definitions/assumptions made less inspectable;
  lost self-containedness, examples, or roadmaps; AI/process labels in prose;
  unpersisted literature packets; stale PDFs without SyncTeX or unregenerated
  dashboards; candidates for `proof-simplification`, `proof-exegesis`, or Lean.

A clean finding list can have few or zero items—never manufacture defects from
ordinary exploration or intentional permission boundaries.

## 3. Classify & Prioritize Findings

Assign one primary bucket (use 8–9 when domain-specific; 1–7 for general
engineering/process even during math work):

1. `Documentation and discoverability`
2. `Skills and agent capability`
3. `Code defect and technical debt`
4. `Communication and context`
5. `Access and environment`
6. `Tooling and infrastructure`
7. `Process and best practices`
8. `Conjecture-campaign methodology`
9. `Mathematical exposition and publication readiness`

For each finding give: minimally paraphrased **observed** vs. **inferred**
evidence, recurrence/impact, likely root cause, **smallest concrete
recommendation** (naming target file/owner and validation—never "be more
careful"), priority (`P0`–`P3`), and confidence (`high`/`medium`/`low`). Place
speculative items in a separate hypotheses section; never endorse theorem
acceptance from a process retrospective.

## 4. Write & Deliver Report

Render using [the report template](assets/report-template.md) to the requested
path or a new non-overwriting file `/tmp/self-improve-YYYYMMDD-<short-id>.md`.
Re-read for sensitive leaks, duplicate findings, or unsupported claims, then
return the report path, counts by priority and bucket, and top 1–3 actions.
