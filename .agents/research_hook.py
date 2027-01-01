"""Antigravity reminders. Keep only local Git metadata, never chat or file contents."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
QUEUE = (ROOT / ".agents/rules/publication.md").is_file()


def git(*args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", *args], cwd=ROOT, timeout=4,
        stderr=subprocess.DEVNULL,
    ).decode(errors="surrogateescape").rstrip("\n")


def relevant(path):
    name = Path(path).name
    return (name.endswith((".tex", ".bib", ".pdf")) or
            ("dashboard" in name and name.endswith((".json", ".html"))) or
            (QUEUE and path in ("site.json", "index.html")))


def snapshot():
    dirty = {}
    for entry in git("status", "--porcelain=v1", "--no-renames", "-zuall").split("\0"):
        path = entry[3:]
        if not entry or not relevant(path):
            continue
        try:
            stat = (ROOT / path).lstat()
            dirty[path] = [entry[:2], stat.st_mtime_ns, stat.st_size]
        except FileNotFoundError:
            dirty[path] = [entry[:2]]
    return {"head": git("rev-parse", "--verify", "HEAD"), "dirty": dirty}


def review(before, after):
    dirty = {p for p, stamp in after["dirty"].items() if before["dirty"].get(p) != stamp}
    committed = set()
    if before["head"] != after["head"]:
        paths = git("diff", "--no-renames", "--name-only", "-z", before["head"], after["head"])
        committed = {p for p in paths.split("\0") if relevant(p)}
    changed = dirty | committed
    checks = []
    if any("dashboard" in Path(p).name and p.endswith(".json")
           and str(Path(p).with_suffix(".html")) not in changed for p in changed):
        checks.append("Dashboard JSON changed without matching HTML. Re-render and check the output.")
    if QUEUE and "site.json" in changed and "index.html" not in changed:
        checks.append("Site inventory changed without index.html. Check publication rules, render and verify links.")
    if any(p.endswith((".tex", ".bib")) for p in changed) and not any(p.endswith(".pdf") for p in changed):
        checks.append("Manuscript sources changed without a PDF change. Check the main build with SyncTeX and tracked PDFs.")
    if dirty:
        checks.append("Research files changed and remain uncommitted.")
    if committed:
        try:
            ahead = git("rev-list", "--count", "@{upstream}.." + after["head"])
            if int(ahead):
                checks.append("The new HEAD is absent from the local upstream ref. Verify publication of scoped commits.")
        except subprocess.CalledProcessError:
            checks.append("Upstream status is unavailable. Verify scoped commits if required.")
    if not checks:
        return {}
    return {"decision": "continue", "reason": " ".join(checks) +
            " Check only your own changes within the user's scope. For campaign rounds verify consolidation, "
            "proof simplification, scoped commit/push and dashboard link. Respect explicit limits. "
            "Report any blocker or unchanged output. Never include unrelated work or force a push."}


def hook(event):
    kind = event.get("hookEventName")
    conversation = event.get("conversationId")
    if not conversation or kind not in ("PreInvocation", "Stop"):
        return {}
    if kind == "PreInvocation" and event.get("invocationNum", 0) != 0:
        return {}
    cache = Path.home() / ".cache" / "research-hooks"
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    state = cache / hashlib.sha256(f"{ROOT}\0{conversation}".encode()).hexdigest()
    seen = state.with_suffix(".seen")
    if kind == "Stop":
        if not event.get("fullyIdle") or not state.exists():
            return {}
        before = json.loads(state.read_text())
        state.unlink(missing_ok=True)
        if (event.get("continuationActive") or event.get("executionNum", 0)
                or event.get("terminationReason") != "NO_TOOL_CALL"):
            return {}
        return review(before, snapshot())
    start = snapshot()
    with tempfile.NamedTemporaryFile(mode="w", dir=cache, delete=False) as tmp:
        json.dump(start, tmp)
    os.replace(tmp.name, state)
    message = ("Follow AGENTS.md. For campaigns use honest-conjecture-resolution, check earlier and sibling results "
               "and search shared literature before the web. Apply matching .agents/rules before editing. "
               "Each round simplify proofs, consolidate, rebuild, commit/push scoped work, verify and give a "
               "self-contained update with the public dashboard link.")
    if QUEUE:
        message += " Check publication.md for paper consolidation and site changes."
    digest = hashlib.sha256(message.encode()).hexdigest()
    if seen.exists() and seen.read_text() == digest:
        return {}
    seen.write_text(digest)
    return {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}


if __name__ == "__main__":
    try:
        print(json.dumps(hook(json.load(sys.stdin))))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"Research hook skipped ({type(error).__name__})", file=sys.stderr)
        print("{}")
