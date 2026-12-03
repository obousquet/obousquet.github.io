#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote, urlsplit
from typing import Any, Callable


STATUS_LABELS = {
    "open": "Open",
    "active": "Active",
    "stalled": "Stalled",
    "proved": "Proved",
    "refuted": "Refuted",
    "draft": "Draft",
    "tool": "Tool",
    "verification": "Verification",
    "historical": "Historical",
    "closed": "Closed",
}


KIND_LABELS = {
    "classification": "Classification",
    "problem": "Problem",
    "route": "Route",
    "reduction": "Reduction",
    "conjecture": "Conjecture",
    "counterexample": "Counterexample",
    "lemma": "Lemma",
    "tool": "Tool",
    "archive": "Archive",
    "verification": "Verification",
}


STATUS_ORDER = ["open", "active", "stalled", "proved", "refuted", "draft", "tool", "verification", "historical", "closed"]
SETTLED_STATUSES = {"proved", "refuted", "closed"}
CONJECTURAL_STATUSES = {"open", "active", "draft", "stalled"}

VERIFICATION_LABELS = {
    "unverified": "Unverified",
    "author_proof": "Author proof",
    "script_verified": "Script verified",
    "lean_checked": "Lean checked",
}

REVIEW_LABELS = {
    "unreviewed": "Unreviewed",
    "independent_audit": "Independent audit",
    "human_reviewed": "Human reviewed",
    "not_faithful": "Not faithful",
    "judgment": "Judgment",
}

AIMS_AT_LABELS = {
    "prove": "Aims: Prove",
    "refute": "Aims: Refute",
    "classify": "Aims: Classify",
    "theory": "Aims: Theory",
    "library": "Aims: Library",
}

DEATH_CAUSE_LABELS = {
    "counterexample": "Counterexample",
    "barrier": "Barrier / obstruction",
    "proxy_loss": "Proxy loss",
    "vacuous_or_misstated": "Vacuous / misstated",
    "missing_input": "Missing input",
    "superseded": "Superseded",
}

BARRIER_AUTHORITY_LABELS = {
    "proved_barrier": "Proved barrier",
    "working_judgment": "Working judgment",
}

MILESTONE_OUTCOME_LABELS = {
    "confirmed": "Confirmed",
    "refuted": "Refuted",
    "done": "Done",
    "inconclusive": "Inconclusive",
    "parked": "Parked",
    "abandoned": "Abandoned",
}

BOARD_BUCKETS = [
    ("active", "Active"),
    ("open", "Open"),
    ("proved", "Proved"),
    ("refuted", "Refuted"),
    ("stalled", "Stalled"),
    ("other", "Other"),
]

KIND_ORDER = [
    "classification",
    "problem",
    "route",
    "reduction",
    "conjecture",
    "counterexample",
    "lemma",
    "tool",
    "archive",
    "verification",
]
AUTO_OPEN_STATUSES = {"active", "current"}
COLLAPSE_LINKS_AFTER = 3

V2_SECTION_KEYS = (
    "problem",
    "problem_file",
    "results",
    "results_file",
    "open_questions",
    "open_questions_file",
    "latest_round",
    "latest_round_file",
    "glossary",
    "glossary_file",
    "scorecard",
    "scorecard_file",
)

V2_STATUS_LABELS = {
    **STATUS_LABELS,
    "partial": "Partial results",
    "theory_active": "Active theory",
    "archived": "Archived",
}

V2_PRIORITY_LABELS = {
    "primary": "Primary target",
    "high": "High priority",
    "secondary": "Secondary question",
    "obstruction": "Known obstruction",
    "ruled_out": "Ruled out",
    "open": "Open direction",
}

V2_HALLMARK_STAGES = {
    "none": "None",
    "wrapper": "Wrapper",
    "scoped": "Scoped",
    "unified": "Unified",
    "breakthrough": "Breakthrough",
}

V2_HALLMARK_STAGE_ORDER = ("none", "wrapper", "scoped", "unified", "breakthrough")

V2_HALLMARK_STAGE_DESCRIPTIONS = {
    "none": "Not yet identified",
    "wrapper": "Notation or interface repackages hypotheses or restates the open core",
    "scoped": "Genuine object, engine, or law proved on a delimited regime (excluded regime named explicitly)",
    "unified": "Single engine or structure subsumes earlier ad hoc modules (reducing net proof debt) with a simpler native residual",
    "breakthrough": "Settles a stubborn open target or proves a broad structural theorem beyond motivating examples",
}


def is_v2_manifest(manifest: dict[str, Any]) -> bool:
    if not isinstance(manifest, dict):
        return False
    if manifest.get("schema_version") == 2:
        return True
    return any(key in manifest for key in V2_SECTION_KEYS)


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value))


def render_audio_link(manifest: dict[str, Any]) -> str:
    audio = manifest.get("audio")
    if not isinstance(audio, dict):
        return ""
    filename, version = audio.get("file"), audio.get("version")
    if (not isinstance(filename, str) or not filename.endswith(".mp3")
            or "/" in filename or "\\" in filename or type(version) is not int or version < 0):
        return ""
    return f'<p><a href="{quote(filename, safe="")}">Listen to dashboard version {version} (MP3)</a></p>'


def clean_generated_html(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.splitlines()) + "\n"


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"dashboard manifest not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("dashboard manifest must be a JSON object")
    if is_v2_manifest(data):
        return data
    nodes = data.get("nodes")
    if nodes is None or not isinstance(nodes, list):
        raise ValueError("dashboard manifest must contain a top-level 'nodes' list")
    return data


def chip(text: str, cls: str) -> str:
    return f'<span class="chip {cls}">{esc(text)}</span>'


def is_leaf(node: Any) -> bool:
    if not isinstance(node, dict):
        return False
    children = node.get("children") or []
    return not any(isinstance(child, dict) for child in children)


def leaf_counts(nodes: Any) -> tuple[dict[str, int], dict[str, int], int]:
    status_counts: dict[str, int] = {}
    kind_counts: dict[str, int] = {}
    total = 0

    def visit(node: Any) -> None:
        nonlocal total
        if not isinstance(node, dict):
            return
        children = [child for child in (node.get("children") or []) if isinstance(child, dict)]
        if children:
            for child in children:
                visit(child)
            return
        total += 1
        status = str(node.get("status", "open")).strip().lower() or "open"
        kind = str(node.get("kind", "")).strip().lower()
        status_counts[status] = status_counts.get(status, 0) + 1
        if kind:
            kind_counts[kind] = kind_counts.get(kind, 0) + 1

    for node in nodes or []:
        visit(node)
    return status_counts, kind_counts, total


def format_updated(manifest: dict[str, Any], manifest_path: Path | None = None) -> str:
    if manifest_path is not None:
        try:
            mtime = manifest_path.stat().st_mtime
        except OSError:
            pass
        else:
            return datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    updated_at = str(manifest.get("updated_at", "")).strip()
    if updated_at:
        return updated_at
    updated = str(manifest.get("updated", "")).strip()
    if updated:
        return updated
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def math_from_code_span(text: str) -> str | None:
    raw = html.unescape(text).strip()
    if not raw or "$" in raw:
        return None
    if raw.startswith(("{", "[")) or any(quote in raw for quote in ('"', "'")):
        return None
    if any(
        token in raw
        for token in (
            ".py",
            ".tex",
            ".md",
            ".json",
            ".html",
            ".pdf",
            "/",
            "--",
            "uv ",
            "git ",
            "python ",
            "latexmk",
            "dashboard",
            "updated_version",
        )
    ):
        return None
    if re.fullmatch(r"[-a-z0-9_]+", raw):
        return None

    has_relation = re.search(
        r"(<=|>=|!=|->|=>|→|⇒|\\(?:le|ge|ne|to|Rightarrow|Leftarrow|subseteq?|supseteq?|in|notin)\b|[A-Za-z0-9)\]}]\s*[=<>]\s*[A-Za-z0-9({\\[])",
        raw,
    )
    if not has_relation:
        return None

    converted = raw
    replacements = [
        ("<=", r" \le "),
        (">=", r" \ge "),
        ("!=", r" \ne "),
        ("=>", r" \Rightarrow "),
        ("->", r" \to "),
        ("→", r" \to "),
        ("⇒", r" \Rightarrow "),
    ]
    for old, new in replacements:
        converted = converted.replace(old, new)
    converted = re.sub(r"(?<=\S)<(?=\S)", r" \\lt ", converted)
    converted = re.sub(r"(?<=\S)>(?=\S)", r" \\gt ", converted)
    converted = re.sub(r"\s<\s", r" \\lt ", converted)
    converted = re.sub(r"\s>\s", r" \\gt ", converted)
    converted = re.sub(r"\s+", " ", converted).strip()
    return f"\\({html.escape(converted)}\\)"


def render_inline_markdown(
    text: str,
    force_inline_math: bool = False,
    coerce_math_code: bool = False,
    link_resolver: Callable[[str], str] | None = None,
) -> str:
    if not text:
        return ""

    escaped = html.escape(text)
    math_spans: list[tuple[str, str]] = []
    code_spans: list[str] = []
    links: list[tuple[str, str]] = []

    def stash_math(match: re.Match[str], wrapper: str) -> str:
        math_spans.append((wrapper, match.group(1)))
        return f"\u0001{len(math_spans) - 1}\u0001"

    def stash_code(match: re.Match[str]) -> str:
        code_spans.append(match.group(1))
        return f"\u0000{len(code_spans) - 1}\u0000"

    def stash_link(match: re.Match[str]) -> str:
        links.append((match.group(1), match.group(2)))
        return f"\u0002{len(links) - 1}\u0002"

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", stash_link, escaped)
    wrapper = "\\({}\\)" if force_inline_math else "\\[{}\\]"
    escaped = re.sub(r"\$\$(.+?)\$\$", lambda m: stash_math(m, wrapper), escaped, flags=re.S)
    escaped = re.sub(r"\\\[(.+?)\\\]", lambda m: stash_math(m, wrapper), escaped, flags=re.S)
    escaped = re.sub(r"\\\((.+?)\\\)", lambda m: stash_math(m, "\\({}\\)"), escaped, flags=re.S)
    escaped = re.sub(r"(?<!\\)\$(?!\s)(.+?)(?<!\s)\$(?!\$)", lambda m: stash_math(m, "\\({}\\)"), escaped, flags=re.S)
    escaped = re.sub(r"`([^`\n]+)`", stash_code, escaped)
    escaped = re.sub(r"\*\*([^*\n]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(r"__(.+?)__", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"_(.+?)_", r"<em>\1</em>", escaped)

    def restore_code(match: re.Match[str]) -> str:
        idx = int(match.group(1))
        if coerce_math_code:
            math = math_from_code_span(code_spans[idx])
            if math is not None:
                return math
        return f"<code>{code_spans[idx]}</code>"

    escaped = re.sub(r"\u0000(\d+)\u0000", restore_code, escaped)
    def restore_math(match: re.Match[str]) -> str:
        wrapper, body = math_spans[int(match.group(1))]
        return wrapper.format(body)

    escaped = re.sub(r"\u0001(\d+)\u0001", restore_math, escaped)
    def restore_link(match: re.Match[str]) -> str:
        label, href = links[int(match.group(1))]
        raw_href = html.unescape(href)
        resolved_href = link_resolver(raw_href) if link_resolver is not None else raw_href
        rendered_label = render_inline_markdown(
            html.unescape(label),
            force_inline_math=force_inline_math,
            coerce_math_code=coerce_math_code,
            link_resolver=link_resolver,
        )
        return f'<a href="{html.escape(resolved_href, quote=True)}">{rendered_label}</a>'

    escaped = re.sub(r"\u0002(\d+)\u0002", restore_link, escaped)
    return escaped


def render_markdown(text: str, link_resolver: Callable[[str], str] | None = None) -> str:
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    blocks: list[str] = []
    i = 0
    heading_ids: set[str] = set()

    def render_inline(text: str) -> str:
        return render_inline_markdown(text, coerce_math_code=True, link_resolver=link_resolver)

    def is_list_item(line: str) -> bool:
        return bool(re.match(r"^\s*(?:[-*+]|[0-9]+[.)])\s+", line))

    def split_table_row(line: str) -> list[str]:
        stripped = line.strip()
        if stripped.startswith("|"):
            stripped = stripped[1:]
        if stripped.endswith("|"):
            stripped = stripped[:-1]

        cells: list[str] = []
        cell: list[str] = []
        code_ticks = 0
        dollar_math = ""
        slash_math = ""
        index = 0
        while index < len(stripped):
            char = stripped[index]

            if char == "`" and not dollar_math and not slash_math:
                run_end = index + 1
                while run_end < len(stripped) and stripped[run_end] == "`":
                    run_end += 1
                run_length = run_end - index
                if code_ticks == 0:
                    code_ticks = run_length
                elif code_ticks == run_length:
                    code_ticks = 0
                cell.append(stripped[index:run_end])
                index = run_end
                continue

            if char == "\\" and not code_ticks and index + 1 < len(stripped):
                marker = stripped[index + 1]
                if not dollar_math:
                    if not slash_math and marker in "([":
                        slash_math = ")" if marker == "(" else "]"
                    elif slash_math and marker == slash_math:
                        slash_math = ""
                cell.append(stripped[index:index + 2])
                index += 2
                continue

            if char == "$" and not code_ticks and not slash_math:
                delimiter = "$$" if stripped.startswith("$$", index) else "$"
                if not dollar_math:
                    dollar_math = delimiter
                elif dollar_math == delimiter:
                    dollar_math = ""
                cell.append(delimiter)
                index += len(delimiter)
                continue

            if char == "|" and not code_ticks and not dollar_math and not slash_math:
                cells.append("".join(cell).strip())
                cell = []
                index += 1
                continue

            cell.append(char)
            index += 1

        cells.append("".join(cell).strip())
        return cells

    def is_table_separator(line: str) -> bool:
        cells = split_table_row(line)
        if len(cells) < 2:
            return False
        return all(re.fullmatch(r":?-{2,}:?", cell.strip()) for cell in cells)

    def table_alignments(separator: str) -> list[str | None]:
        alignments: list[str | None] = []
        for cell in split_table_row(separator):
            cell = cell.strip()
            if cell.startswith(":") and cell.endswith(":"):
                alignments.append("center")
            elif cell.endswith(":"):
                alignments.append("right")
            elif cell.startswith(":"):
                alignments.append("left")
            else:
                alignments.append(None)
        return alignments

    def render_table_cell(tag: str, text: str, align: str | None) -> str:
        style = f' style="text-align: {align}"' if align else ""
        return f"<{tag}{style}>{render_inline(text)}</{tag}>"

    def render_table(header: list[str], separator: str, rows: list[list[str]]) -> str:
        alignments = table_alignments(separator)

        def align_at(index: int) -> str | None:
            return alignments[index] if index < len(alignments) else None

        width = max([len(header), len(alignments), *(len(row) for row in rows)] or [0])
        header = header + [""] * (width - len(header))
        normalized_rows = [row + [""] * (width - len(row)) for row in rows]
        head = "".join(render_table_cell("th", cell, align_at(index)) for index, cell in enumerate(header))
        body = "".join(
            "<tr>" + "".join(render_table_cell("td", cell, align_at(index)) for index, cell in enumerate(row)) + "</tr>"
            for row in normalized_rows
        )
        return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            fence = stripped[:3]
            i += 1
            code_lines: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith(fence):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            code_text = "\n".join(code_lines)
            blocks.append(f'<pre><code>{html.escape(code_text)}</code></pre>')
            continue

        # Preserve repository ledger redirects without permitting arbitrary HTML.
        if re.fullmatch(r'(?:<a id="[\w-]+"></a>\s*)+', stripped):
            blocks.append(stripped)
            i += 1
            continue
        if stripped in ("<details>", "</details>"):
            blocks.append(stripped)
            i += 1
            continue
        summary = re.fullmatch(r"<summary>([^<>]*)</summary>", stripped)
        if summary:
            blocks.append(f"<summary>{render_inline(summary.group(1))}</summary>")
            i += 1
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            rendered_heading = render_inline(heading.group(2).strip())
            plain_heading = html.unescape(re.sub(r"<[^>]*>", "", rendered_heading))
            base_id = re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", plain_heading.lower()).strip()) or "section"
            heading_id, suffix = base_id, 0
            while heading_id in heading_ids:
                suffix += 1
                heading_id = f"{base_id}-{suffix}"
            heading_ids.add(heading_id)
            blocks.append(f'<h{level} id="{html.escape(heading_id, quote=True)}">{rendered_heading}</h{level}>')
            i += 1
            continue

        if re.match(r"^\s*(?:---|\*\*\*|___)\s*$", stripped):
            blocks.append("<hr>")
            i += 1
            continue

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip()[1:].lstrip())
                i += 1
            blocks.append(f'<blockquote><p>{render_inline(" ".join(quote_lines).strip())}</p></blockquote>')
            continue

        if "|" in stripped and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
            header = split_table_row(stripped)
            separator = lines[i + 1]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines):
                row = lines[i]
                row_stripped = row.strip()
                if not row_stripped or "|" not in row_stripped:
                    break
                if row_stripped.startswith("```") or re.match(r"^(#{1,6})\s+", row_stripped):
                    break
                rows.append(split_table_row(row_stripped))
                i += 1
            blocks.append(render_table(header, separator, rows))
            continue

        if is_list_item(stripped):
            ordered = bool(re.match(r"^\s*[0-9]+[.)]\s+", stripped))
            tag = "ol" if ordered else "ul"
            items: list[str] = []
            while i < len(lines) and is_list_item(lines[i]):
                item_ordered = bool(re.match(r"^\s*[0-9]+[.)]\s+", lines[i]))
                if item_ordered != ordered:
                    break
                item_lines = [re.sub(r"^\s*(?:[-*+]|[0-9]+[.)])\s+", "", lines[i]).strip()]
                i += 1
                while i < len(lines):
                    continuation = lines[i]
                    continuation_stripped = continuation.strip()
                    if not continuation_stripped or is_list_item(continuation):
                        break
                    if len(continuation) == len(continuation.lstrip()):
                        break
                    if continuation_stripped.startswith(("```", ">")):
                        break
                    if re.match(r"^(#{1,6})\s+", continuation_stripped):
                        break
                    item_lines.append(continuation_stripped)
                    i += 1
                items.append(f"<li>{render_inline(' '.join(item_lines))}</li>")
                if i < len(lines) and not lines[i].strip():
                    break
            blocks.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            continue

        para_lines = [stripped]
        i += 1
        while i < len(lines):
            next_line = lines[i]
            next_stripped = next_line.strip()
            if not next_stripped or next_stripped.startswith("```") or next_stripped.startswith(">"):
                break
            if re.match(r"^(#{1,6})\s+", next_stripped) or re.match(r"^\s*(?:---|\*\*\*|___)\s*$", next_stripped) or is_list_item(next_line):
                break
            para_lines.append(next_stripped)
            i += 1
        blocks.append(f"<p>{render_inline(' '.join(para_lines).strip())}</p>")

    return "".join(blocks)


def render_source_file(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".md", ".markdown"}:
        return f'<div class="markdown">{render_markdown(text)}</div>'
    return f'<pre class="plain-source">{html.escape(text)}</pre>'


def markdown_preview_path(path: Path) -> Path:
    return path.with_name(path.name + ".html")


def render_markdown_preview_page(source_label: str, markdown_text: str) -> str:
    title = f"Markdown preview: {source_label}"
    rendered = render_markdown(markdown_text)
    return clean_generated_html(
        "\n".join(
        [
            "<!doctype html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f"<title>{html.escape(title)}</title>",
            """
<style>
  :root {
    color-scheme: light;
    --bg: #f8fafc;
    --panel: #ffffff;
    --text: #17212b;
    --muted: #4b5c6e;
    --line: #e2e8f0;
    --accent: #114b8b;
  }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: var(--bg);
    color: var(--text);
  }
  main {
    width: 100%;
    max-width: none;
    box-sizing: border-box;
    margin: 0;
    padding: 28px clamp(10px, 2vw, 28px) 48px;
  }
  .frame {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: clamp(20px, 3vw, 36px);
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
  }
  .crumbs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 16px;
    font-size: 0.92rem;
  }
  .crumbs a {
    color: var(--accent);
    text-decoration: none;
    background: #eef3f8;
    border: 1px solid #d6e0ea;
    border-radius: 999px;
    padding: 0.22rem 0.55rem;
  }
  .crumbs a:hover { text-decoration: underline; }
  .source {
    color: var(--muted);
    font-size: 0.92rem;
    margin-bottom: 14px;
  }
  .markdown {
    display: grid;
    gap: 10px;
    min-width: 0;
    color: var(--text);
    font-size: 1.02rem;
    line-height: 1.65;
  }
  .markdown > * { margin: 0; min-width: 0; }
  .markdown mjx-container[display="true"] {
    min-width: 0 !important;
    max-width: 100%;
    overflow-x: auto;
    overflow-y: hidden;
  }
  .markdown h1,
  .markdown h2,
  .markdown h3,
  .markdown h4,
  .markdown h5,
  .markdown h6 {
    font-family: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Georgia, serif;
    line-height: 1.25;
    margin-top: 0.8rem;
  }
  .markdown ul,
  .markdown ol { margin: 0.25rem 0 0.25rem 1.25rem; padding: 0; }
  .markdown .table-wrap {
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    margin: 0.25rem 0;
  }
  .markdown table {
    width: 100%;
    min-width: 100%;
    table-layout: auto;
    border-collapse: collapse;
    font-size: 0.92rem;
  }
  .markdown th,
  .markdown td {
    min-width: 7.5rem;
    border: 1px solid var(--line);
    padding: 0.42rem 0.55rem;
    text-align: left;
    vertical-align: top;
    overflow-wrap: break-word;
    word-break: normal;
    hyphens: auto;
  }
  .markdown th {
    background: #eef3f8;
    font-weight: 700;
  }
  .markdown tbody tr:nth-child(even) {
    background: #fbfcfe;
  }
  .markdown blockquote {
    margin: 0;
    padding: 0.4rem 0.8rem;
    border-left: 3px solid var(--line);
    background: #fbfcfe;
    color: var(--muted);
  }
  .markdown pre,
  .markdown code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  }
  .markdown pre {
    overflow: auto;
    padding: 0.75rem 0.9rem;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #fbfcfe;
    font-size: 0.92rem;
    line-height: 1.45;
  }
  .markdown code {
    padding: 0.05rem 0.25rem;
    border-radius: 4px;
    background: #eef3f8;
  }
  .markdown a { color: var(--accent); }
</style>
            """,
            """
<script>
window.MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']] },
  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }
};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
            """,
            "</head><body><main><section class=\"frame\">",
            f'<div class="crumbs"><a href="{html.escape(Path(source_label).name)}">raw source</a></div>',
            f'<div class="source">{html.escape(source_label)}</div>',
            f'<div class="markdown">{rendered}</div>',
            "</section></main></body></html>",
        ]
        )
    )


def ensure_markdown_preview(source_path: Path, repo_root: Path, preview_cache: dict[Path, str]) -> str:
    source_path = source_path.resolve()
    repo_root = repo_root.resolve()
    if source_path in preview_cache:
        return preview_cache[source_path]
    if not source_path.exists():
        return source_path.as_posix()
    preview_path = markdown_preview_path(source_path)
    source_rel = source_path.relative_to(repo_root)
    preview_rel = preview_path.relative_to(repo_root)
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    preview_path.write_text(render_markdown_preview_page(source_rel.as_posix(), source_path.read_text(encoding="utf-8")), encoding="utf-8")
    preview_href = preview_rel.as_posix()
    preview_cache[source_path] = preview_href
    return preview_href


def resolve_readable_href(
    raw_href: str,
    repo_root: Path,
    preview_cache: dict[Path, str],
    manifest_dir: Path | None = None,
) -> str:
    parsed = urlsplit(raw_href)
    if parsed.scheme or parsed.netloc or not parsed.path.lower().endswith((".md", ".markdown")):
        return raw_href
    resolved_root = repo_root.resolve()
    base_dir = (manifest_dir or resolved_root).resolve()
    candidates = [base_dir / Path(parsed.path)]
    if resolved_root != base_dir:
        candidates.append(resolved_root / Path(parsed.path))
    for cand in candidates:
        source_path = cand.resolve()
        try:
            source_path.relative_to(resolved_root)
        except ValueError:
            continue
        if source_path.is_file():
            ensure_markdown_preview(source_path, resolved_root, preview_cache)
            preview_path = markdown_preview_path(source_path)
            rel_href = Path(os.path.relpath(preview_path, base_dir)).as_posix()
            return parsed._replace(path=rel_href).geturl()
    return raw_href


def resolve_link_href(raw_href: str, repo_root: Path, preview_cache: dict[Path, str]) -> str:
    return resolve_readable_href(raw_href, repo_root, preview_cache)


def resolve_node_file(rel_path: Any, repo_root: Path) -> Path:
    path = Path(str(rel_path))
    if path.exists():
        return path
    candidate = repo_root / str(rel_path)
    return candidate if candidate.exists() else path


def render_links(links: Any, repo_root: Path, preview_cache: dict[Path, str]) -> str:
    if not links:
        return ""
    items = []
    for link in links:
        if not isinstance(link, dict):
            continue
        label = esc(link.get("label", link.get("href", "")))
        raw_href = str(link.get("href", "#"))
        href = resolve_link_href(raw_href, repo_root, preview_cache)
        items.append(f'<a class="link" href="{esc(href)}">{label}</a>')
    if not items:
        return ""
    links_html = '<div class="links">' + "".join(items) + "</div>"
    if len(items) <= COLLAPSE_LINKS_AFTER:
        return links_html
    return (
        '<details class="link-details">'
        f'<summary>Links <span class="link-count">{len(items)}</span></summary>'
        f"{links_html}"
        "</details>"
    )


def render_optional_file(node: dict[str, Any], key: str) -> str:
    rel = node.get(key)
    if not rel:
        return ""
    path = Path(str(rel))
    if not path.exists():
        return f'<p class="summary"><em>Missing file:</em> {esc(rel)}</p>'
    return render_source_file(path)


def normalized_status(node: dict[str, Any]) -> str:
    return str(node.get("status", "open")).strip().lower() or "open"


def sanitize_dom_id(raw_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", raw_id).strip("-")
    return cleaned or "item"


def normalize_corrections(raw: Any) -> list[dict[str, str]]:
    if not isinstance(raw, list):
        return []
    out: list[dict[str, str]] = []
    for item in raw:
        if isinstance(item, dict):
            note = str(item.get("note") or item.get("text") or item.get("message") or "").strip()
            if not note:
                continue
            out.append({"date": str(item.get("date") or "").strip(), "note": note})
        elif isinstance(item, str) and item.strip():
            out.append({"date": "", "note": item.strip()})
    return out


def board_bucket_for_status(status: str) -> str:
    if status in {"active", "current"}:
        return "active"
    if status in {"open", "proved", "refuted", "stalled"}:
        return status
    return "other"


def index_nodes(nodes: Any) -> dict[str, Any]:
    """Build node metadata, dependency reverse maps, taint sets, and specialized slices."""
    entries: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    by_obj_id: dict[int, dict[str, Any]] = {}
    duplicate_ids: list[str] = []
    used_dom_ids: set[str] = set()

    def alloc_dom_id(node_id: str, seq: int) -> str:
        base = f"node-{sanitize_dom_id(node_id)}" if node_id else f"node-auto-{seq}"
        candidate = base
        suffix = 2
        while candidate in used_dom_ids:
            candidate = f"{base}-{suffix}"
            suffix += 1
        used_dom_ids.add(candidate)
        return candidate

    def visit(
        node: Any,
        level: int,
        front_label: str,
        front_dom_id: str,
        ancestors: list[str],
    ) -> None:
        if not isinstance(node, dict):
            return
        node_id = str(node.get("id") or "").strip()
        label = str(node.get("label") or "Untitled")
        status = normalized_status(node)
        kind = str(node.get("kind") or "").strip().lower()
        verification = str(node.get("verification") or "").strip().lower()
        review = str(node.get("review") or "").strip().lower()
        aims_at = str(node.get("aims_at") or "").strip().lower()
        death_cause = str(node.get("death_cause") or "").strip().lower()
        killed_by = str(node.get("killed_by") or "").strip()
        method_role = str(node.get("method_role") or node.get("method") or "").strip()
        raw_deps = node.get("depends_on")
        depends_on = (
            [str(dep).strip() for dep in raw_deps if str(dep).strip()]
            if isinstance(raw_deps, list)
            else []
        )
        corrections = normalize_corrections(node.get("corrections"))
        summary_text = str(
            node.get("description")
            or node.get("summary")
            or node.get("description_md")
            or node.get("summary_md")
            or ""
        )
        dom_id = alloc_dom_id(node_id, len(entries) + 1)
        cur_front_label = label if level == 0 else front_label
        cur_front_dom_id = dom_id if level == 0 else front_dom_id
        search_parts = [
            node_id,
            label,
            status,
            kind,
            verification,
            review,
            aims_at,
            method_role,
            death_cause,
            killed_by,
            summary_text,
            " ".join(c["note"] for c in corrections),
            " ".join(depends_on),
        ]
        search_blob = re.sub(r"\s+", " ", " ".join(p for p in search_parts if p)).strip().lower()
        entry: dict[str, Any] = {
            "node": node,
            "id": node_id,
            "dom_id": dom_id,
            "label": label,
            "status": status,
            "kind": kind,
            "verification": verification,
            "review": review,
            "aims_at": aims_at,
            "death_cause": death_cause,
            "killed_by": killed_by,
            "method_role": method_role,
            "depends_on": depends_on,
            "corrections": corrections,
            "summary_text": summary_text,
            "search_blob": search_blob,
            "front_label": cur_front_label,
            "front_dom_id": cur_front_dom_id,
            "ancestor_dom_ids": list(ancestors),
            "is_leaf": is_leaf(node),
            "depth": level,
            "tainted_by": [],
        }
        entries.append(entry)
        by_obj_id[id(node)] = entry
        if node_id:
            if node_id in by_id:
                if node_id not in duplicate_ids:
                    duplicate_ids.append(node_id)
            else:
                by_id[node_id] = entry
        for child in node.get("children") or []:
            visit(child, level + 1, cur_front_label, cur_front_dom_id, [*ancestors, dom_id])

    for top in nodes or []:
        visit(top, 0, "", "", [])

    used_by: dict[str, list[str]] = {}
    used_by_entries: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        for dep in entry["depends_on"]:
            if dep in by_id:
                if entry["id"] and entry["id"] not in used_by.setdefault(dep, []):
                    used_by[dep].append(entry["id"])
                if entry not in used_by_entries.setdefault(dep, []):
                    used_by_entries[dep].append(entry)

    tainted_by_map: dict[str, list[str]] = {}
    for entry in entries:
        seen = {entry["id"]} if entry["id"] else set()
        queue = list(entry["depends_on"])
        taint: list[str] = []
        while queue:
            dep_id = queue.pop(0)
            if dep_id in seen:
                continue
            seen.add(dep_id)
            dep_entry = by_id.get(dep_id)
            if not dep_entry:
                continue
            if dep_entry["status"] == "refuted" or dep_entry["review"] == "not_faithful":
                taint.append(dep_id)
            for up in dep_entry["depends_on"]:
                if up not in seen:
                    queue.append(up)
        entry["tainted_by"] = taint
        if entry["id"] and entry["id"] not in tainted_by_map:
            tainted_by_map[entry["id"]] = taint

    return {
        "entries": entries,
        "by_id": by_id,
        "by_obj_id": by_obj_id,
        "duplicate_ids": duplicate_ids,
        "used_by": used_by,
        "used_by_entries": used_by_entries,
        "tainted_by": tainted_by_map,
        "has_deps": any(bool(e["depends_on"]) for e in entries),
        "graveyard_entries": [
            e for e in entries if e["status"] in {"refuted", "closed"} or bool(e["death_cause"])
        ],
        "critical_entries": [
            e
            for e in entries
            if isinstance(e["node"].get("critical_path"), dict) and bool(e["node"].get("critical_path"))
        ],
    }


def downstream_count(entry_id: str, used_by: dict[str, list[str]]) -> int:
    seen = {entry_id}
    queue = list(used_by.get(entry_id, []))
    count = 0
    while queue:
        nxt = queue.pop(0)
        if nxt in seen:
            continue
        seen.add(nxt)
        count += 1
        for child_id in used_by.get(nxt, []):
            if child_id not in seen:
                queue.append(child_id)
    return count


def lint_manifest(
    manifest: dict[str, Any],
    repo_root: Path | None = None,
    manifest_dir: Path | None = None,
) -> dict[str, list[str]]:
    """Validate structural integrity, dependency health, and status hygiene."""
    if is_v2_manifest(manifest):
        return lint_v2_manifest(manifest, repo_root=repo_root, manifest_dir=manifest_dir)
    errors: list[str] = []
    warnings: list[str] = []
    index = index_nodes(manifest.get("nodes") or [])
    entries = index["entries"]
    by_id = index["by_id"]

    for dup_id in index["duplicate_ids"]:
        errors.append(f"Duplicate node id: {dup_id}")

    for entry in entries:
        node_ref = entry["id"] or entry["label"]
        for dep in entry["depends_on"]:
            if dep not in by_id:
                errors.append(f"Node {node_ref!r} depends_on unknown id: {dep}")

    # 3-color DFS cycle detection across depends_on edges.
    color: dict[str, int] = {}
    stack: list[str] = []
    reported_cycles: set[tuple[str, ...]] = set()

    def dfs_cycle(nid: str) -> None:
        color[nid] = 1
        stack.append(nid)
        for dep in by_id[nid]["depends_on"]:
            if dep not in by_id:
                continue
            state = color.get(dep, 0)
            if state == 1:
                cycle = stack[stack.index(dep):] + [dep]
                sig = tuple(sorted(set(cycle[:-1])))
                if sig not in reported_cycles:
                    reported_cycles.add(sig)
                    errors.append(f"Dependency cycle detected: {' -> '.join(cycle)}")
            elif state == 0:
                dfs_cycle(dep)
        stack.pop()
        color[nid] = 2

    for nid in by_id:
        if color.get(nid, 0) == 0:
            dfs_cycle(nid)

    for entry in index["critical_entries"]:
        node_ref = entry["id"] or entry["label"]
        cp = entry["node"]["critical_path"]
        hl = cp.get("hard_link")
        if isinstance(hl, dict):
            hl_id = str(hl.get("id") or "").strip()
            if hl_id and hl_id not in by_id:
                errors.append(f"Critical path on {node_ref!r} references unknown hard_link id: {hl_id}")
        elif isinstance(hl, str) and hl.strip() and hl.strip() not in by_id:
            errors.append(f"Critical path on {node_ref!r} references unknown hard_link id: {hl.strip()}")
        chain = cp.get("chain")
        if isinstance(chain, list):
            for item in chain:
                if isinstance(item, str) and item.strip():
                    if item.strip() not in by_id:
                        errors.append(
                            f"Critical path chain on {node_ref!r} references unknown id: {item.strip()}"
                        )
                elif isinstance(item, dict):
                    cid = str(item.get("id") or "").strip()
                    if cid and cid not in by_id:
                        errors.append(f"Critical path chain on {node_ref!r} references unknown id: {cid}")

    for entry in entries:
        node_ref = entry["id"] or entry["label"]
        if entry["status"] == "proved" and entry["tainted_by"]:
            errors.append(
                f"Proved node {node_ref!r} transitively depends on refuted or not_faithful node(s): "
                + ", ".join(entry["tainted_by"])
            )

        if entry["verification"] and entry["verification"] not in VERIFICATION_LABELS:
            warnings.append(f"Node {node_ref!r} has unknown verification value: {entry['verification']}")
        if entry["review"] and entry["review"] not in REVIEW_LABELS:
            warnings.append(f"Node {node_ref!r} has unknown review value: {entry['review']}")
        if entry["aims_at"] and entry["aims_at"] not in AIMS_AT_LABELS:
            warnings.append(f"Node {node_ref!r} has unknown aims_at value: {entry['aims_at']}")
        if entry["death_cause"] and entry["death_cause"] not in DEATH_CAUSE_LABELS:
            warnings.append(f"Node {node_ref!r} has unknown death_cause value: {entry['death_cause']}")

        if entry["status"] == "proved":
            if entry["review"] == "not_faithful":
                warnings.append(f"Proved node {node_ref!r} is marked review=not_faithful")
            for text in (entry["label"], entry["summary_text"]):
                if not text:
                    continue
                if re.match(r"^\s*(?:OPEN|CONJECTURE|TARGET)\b\s*:", text, flags=re.I) or re.search(
                    r"\b(?:not yet proved|not checked)\b", text, flags=re.I
                ):
                    warnings.append(f"Proved node {node_ref!r} still carries open/conjecture phrasing")
                    break

        if entry["status"] == "refuted" and not entry["death_cause"] and not entry["killed_by"]:
            warnings.append(f"Refuted node {node_ref!r} has neither death_cause nor killed_by")

    for barrier in manifest.get("barriers") or []:
        if not isinstance(barrier, dict):
            continue
        b_ref = str(barrier.get("id") or barrier.get("label") or "barrier")
        auth = str(barrier.get("authority") or "").strip().lower()
        if auth and auth not in BARRIER_AUTHORITY_LABELS:
            warnings.append(f"Barrier {b_ref!r} has unknown authority value: {auth}")

    for milestone in manifest.get("milestones") or []:
        if not isinstance(milestone, dict):
            continue
        m_ref = str(milestone.get("id") or milestone.get("title") or "milestone")
        outcome = str(milestone.get("outcome") or "").strip().lower()
        if outcome and outcome not in MILESTONE_OUTCOME_LABELS:
            warnings.append(f"Milestone {m_ref!r} has unknown outcome value: {outcome}")

    return {"errors": errors, "warnings": warnings}


def should_open_node(node: dict[str, Any]) -> bool:
    explicit_open = node.get("open")
    if isinstance(explicit_open, bool):
        return explicit_open
    if normalized_status(node) in AUTO_OPEN_STATUSES:
        return True
    children = node.get("children") or []
    return any(isinstance(child, dict) and should_open_node(child) for child in children)


def jump_pill(label: str, dom_id: str, extra_cls: str = "") -> str:
    cls = f"jump-pill {extra_cls}".strip()
    return f'<a class="{cls}" href="#{esc(dom_id)}" data-jump-node="{esc(dom_id)}">{label}</a>'


def render_verification_and_review_chips(verification: str, review: str) -> str:
    parts: list[str] = []
    if verification:
        v_label = VERIFICATION_LABELS.get(verification, verification.replace("_", " ").capitalize())
        parts.append(chip(v_label, f"chip-verification verification-{sanitize_dom_id(verification)}"))
    if review:
        r_label = REVIEW_LABELS.get(review, review.replace("_", " ").capitalize())
        parts.append(chip(r_label, f"chip-review review-{sanitize_dom_id(review)}"))
    return "".join(parts)


def render_node(
    node: dict[str, Any],
    repo_root: Path,
    preview_cache: dict[Path, str],
    level: int = 0,
    index: dict[str, Any] | None = None,
) -> str:
    if index is None:
        index = index_nodes([node])
    entry = index["by_obj_id"].get(id(node))
    if entry is None:
        entry = index_nodes([node])["entries"][0]

    label = render_inline_markdown(entry["label"])
    status = entry["status"]
    kind = entry["kind"]
    verification = entry["verification"]
    review = entry["review"]
    aims_at = entry["aims_at"]
    updated_version = str(
        node.get("updated_version", node.get("last_updated_version", node.get("updated", "")))
    ).strip()
    method_role = entry["method_role"]
    summary = str(node.get("description", node.get("summary", "")))
    summary_md = node.get("description_md", node.get("summary_md"))
    summary_file = node.get("description_file", node.get("summary_file"))
    open_attr = " open" if should_open_node(node) else ""
    classes = ["node", f"status-{status}"]
    if kind:
        classes.append(f"kind-{kind}")
    if review == "not_faithful":
        classes.append("node-not-faithful")
    if entry["tainted_by"]:
        classes.append("node-tainted")

    attrs = [
        f'id="{esc(entry["dom_id"])}"',
        f'class="{" ".join(classes)}"',
        f'data-node-id="{esc(entry["id"])}"',
        f'data-status="{esc(status)}"',
        f'data-verification="{esc(verification)}"',
        f'data-review="{esc(review)}"',
        f'data-aims="{esc(aims_at)}"',
        f'data-search="{esc(entry["search_blob"])}"',
    ]
    pieces = [f'<details {" ".join(attrs)}{open_attr}>']
    id_badge = f'<code class="node-id">{esc(entry["id"])}</code>' if entry["id"] else ""
    aims_chip = (
        chip(AIMS_AT_LABELS.get(aims_at, f"Aims: {aims_at}"), f"chip-aims aims-{sanitize_dom_id(aims_at)}")
        if aims_at
        else ""
    )
    pieces.append(
        "<summary>"
        f"{id_badge}"
        f'<span class="node-label">{label}</span>'
        f'{chip(STATUS_LABELS.get(status, status.capitalize()), f"chip-status status-{status}")}'
        + (chip(KIND_LABELS.get(kind, kind.capitalize()), f"chip-kind kind-{kind}") if kind else "")
        + aims_chip
        + render_verification_and_review_chips(verification, review)
        + (chip(method_role, "chip-method") if method_role else "")
        + (chip(f"Touched v{updated_version}", "chip-meta") if updated_version else "")
        + "</summary>"
    )

    if entry["tainted_by"]:
        taint_links = []
        for tid in entry["tainted_by"]:
            target = index["by_id"].get(tid)
            if target:
                taint_links.append(jump_pill(f"<code>{esc(tid)}</code> ({esc(target['status'])})", target["dom_id"], "pill-taint"))
            else:
                taint_links.append(f"<code>{esc(tid)}</code>")
        pieces.append(
            '<div class="callout callout-taint">'
            "<strong>Upstream warning:</strong> depends on refuted or non-faithful node(s): "
            + " ".join(taint_links)
            + "</div>"
        )

    if entry["corrections"]:
        corr_items = []
        for corr in entry["corrections"]:
            date_html = f'<span class="corr-date">{esc(corr["date"])}</span> ' if corr["date"] else ""
            corr_items.append(
                f"<li>{date_html}<span>{render_inline_markdown(corr['note'], force_inline_math=True)}</span></li>"
            )
        pieces.append(
            '<div class="callout callout-correction">'
            "<strong>Corrections &amp; clarifications</strong>"
            f'<ul>{"".join(corr_items)}</ul>'
            "</div>"
        )

    if summary_md:
        pieces.append(f'<div class="markdown summary-markdown">{render_markdown(str(summary_md))}</div>')
    elif summary_file:
        file_path = resolve_node_file(summary_file, repo_root)
        if file_path.exists():
            pieces.append(render_source_file(file_path))
        else:
            pieces.append(f'<p class="summary"><em>Missing file:</em> {esc(summary_file)}</p>')
    elif summary:
        pieces.append(f'<div class="markdown summary-markdown">{render_inline_markdown(summary)}</div>')

    pieces.append(render_links(node.get("links"), repo_root, preview_cache))

    for content_key in ("content_file", "content_md"):
        content = node.get(content_key)
        if not content:
            continue
        if content_key == "content_file":
            content_path = resolve_node_file(content, repo_root)
            if content_path.exists():
                pieces.append(render_source_file(content_path))
            else:
                pieces.append(f'<p class="summary"><em>Missing file:</em> {esc(content)}</p>')
        else:
            pieces.append(f'<div class="markdown">{render_markdown(str(content))}</div>')

    if entry["death_cause"] or entry["killed_by"]:
        cause_chip = (
            chip(
                DEATH_CAUSE_LABELS.get(entry["death_cause"], entry["death_cause"].replace("_", " ").capitalize()),
                f"chip-cause cause-{sanitize_dom_id(entry['death_cause'])}",
            )
            if entry["death_cause"]
            else ""
        )
        killed_html = (
            f'<span class="killed-by"><strong>Killed by:</strong> {render_inline_markdown(entry["killed_by"], force_inline_math=True)}</span>'
            if entry["killed_by"]
            else ""
        )
        pieces.append(f'<div class="postmortem">{cause_chip}{killed_html}</div>')

    used_entries = index["used_by_entries"].get(entry["id"], []) if entry["id"] else []
    if entry["depends_on"] or used_entries:
        dep_rows: list[str] = []
        if entry["depends_on"]:
            up_pills = []
            for dep_id in entry["depends_on"]:
                dep_entry = index["by_id"].get(dep_id)
                if dep_entry:
                    up_pills.append(
                        jump_pill(
                            f'<code>{esc(dep_id)}</code> {render_inline_markdown(dep_entry["label"], force_inline_math=True)}',
                            dep_entry["dom_id"],
                            f'pill-status-{dep_entry["status"]}',
                        )
                    )
                else:
                    up_pills.append(f'<span class="jump-pill pill-missing"><code>{esc(dep_id)}</code> (missing)</span>')
            dep_rows.append(f'<div class="dep-row"><span class="dep-kicker">Depends on</span>{"".join(up_pills)}</div>')
        if used_entries:
            down_pills = []
            for child_entry in used_entries:
                tag = f'<code>{esc(child_entry["id"])}</code> ' if child_entry["id"] else ""
                down_pills.append(
                    jump_pill(
                        f'{tag}{render_inline_markdown(child_entry["label"], force_inline_math=True)}',
                        child_entry["dom_id"],
                        f'pill-status-{child_entry["status"]}',
                    )
                )
            dep_rows.append(f'<div class="dep-row"><span class="dep-kicker">Used by</span>{"".join(down_pills)}</div>')
        pieces.append(f'<div class="dep-strip">{"".join(dep_rows)}</div>')

    children = node.get("children") or []
    if children:
        pieces.append('<div class="children">')
        for child in children:
            if isinstance(child, dict):
                pieces.append(render_node(child, repo_root, preview_cache, level + 1, index=index))
        pieces.append("</div>")
    pieces.append("</details>")
    return "\n".join(pieces)


def render_how_to_read() -> str:
    rows = [
        (
            "Solid vs. dashed border",
            "Solid left border marks settled nodes (Proved, Refuted, Closed, Tool, Verification, Historical); dashed left border marks open, active, stalled, or draft branches.",
        ),
        (
            "Verification",
            "Records proof or check strength (Author proof, Script verified, Lean checked) separately from claim status.",
        ),
        (
            "Independent review",
            "Tracks faithfulness to the intended mathematics and independent reading (Independent audit, Human reviewed, Not faithful, Judgment) separately from mechanical checks.",
        ),
        (
            "Aiming direction",
            "Aims: Prove / Refute / Classify / Theory / Library states which direction a front works on. Leaf counts are inventory, not probabilities.",
        ),
        (
            "Barriers &amp; Graveyard",
            "Known obstructions separate Proved barrier from Working judgment; refuted or closed approaches keep their recorded cause of death.",
        ),
    ]
    trs = "".join(f"<tr><th scope=\"row\">{k}</th><td>{v}</td></tr>" for k, v in rows)
    return (
        '<details class="how-to-read">'
        "<summary>How to read this dashboard</summary>"
        f'<div class="table-wrap"><table><tbody>{trs}</tbody></table></div>'
        "</details>"
    )


def render_critical_paths(index: dict[str, Any], repo_root: Path, preview_cache: dict[Path, str]) -> str:
    crit_entries = index["critical_entries"]
    if not crit_entries:
        return ""
    by_id = index["by_id"]
    cards: list[str] = []
    for entry in crit_entries:
        cp = entry["node"]["critical_path"]
        aims_at = entry["aims_at"]
        aims_chip = (
            chip(AIMS_AT_LABELS.get(aims_at, f"Aims: {aims_at}"), f"chip-aims aims-{sanitize_dom_id(aims_at)}")
            if aims_at
            else ""
        )
        front_id_html = f'<code class="node-id">{esc(entry["id"])}</code>' if entry["id"] else ""
        head = (
            '<div class="critical-head">'
            f'<div class="critical-title">{front_id_html}<a class="critical-front" href="#{esc(entry["dom_id"])}" data-jump-node="{esc(entry["dom_id"])}">{render_inline_markdown(entry["label"], force_inline_math=True)}</a></div>'
            f'<div class="critical-chips">{chip(STATUS_LABELS.get(entry["status"], entry["status"].capitalize()), f"chip-status status-{entry["status"]}")}{aims_chip}</div>'
            "</div>"
        )
        target_html = ""
        if cp.get("target"):
            target_html = (
                '<p class="critical-target"><strong>Target:</strong> '
                f'<span class="critical-inline">{render_inline_markdown(str(cp["target"]), force_inline_math=True)}</span></p>'
            )
        chain_html = ""
        chain = cp.get("chain")
        if isinstance(chain, list) and chain:
            steps: list[str] = []
            for item in chain:
                step_id = ""
                step_label = ""
                step_status = "open"
                if isinstance(item, str):
                    step_id = item.strip()
                elif isinstance(item, dict):
                    step_id = str(item.get("id") or "").strip()
                    step_label = str(item.get("label") or "").strip()
                    step_status = str(item.get("status") or "").strip().lower() or "open"
                ref = by_id.get(step_id) if step_id else None
                if ref:
                    disp_label = step_label or ref["label"]
                    disp_status = ref["status"] if isinstance(item, str) or not (isinstance(item, dict) and item.get("status")) else step_status
                    text_html = f'<code>{esc(step_id)}</code> {render_inline_markdown(disp_label, force_inline_math=True)}'
                    steps.append(
                        f'<a class="chain-pill status-{esc(disp_status)}" href="#{esc(ref["dom_id"])}" data-jump-node="{esc(ref["dom_id"])}">{text_html}</a>'
                    )
                else:
                    disp = f"<code>{esc(step_id)}</code> {render_inline_markdown(step_label, force_inline_math=True)}" if step_id and step_label else (f"<code>{esc(step_id)}</code>" if step_id else render_inline_markdown(step_label or "Step", force_inline_math=True))
                    steps.append(f'<span class="chain-pill status-{esc(step_status)}">{disp}</span>')
            chain_html = '<div class="critical-chain" aria-label="Critical path chain">' + '<span class="chain-arrow" aria-hidden="true">&rarr;</span>'.join(steps) + "</div>"

        hard_html = ""
        hl = cp.get("hard_link")
        if hl:
            hl_id = ""
            hl_label = ""
            why_hard = ""
            attempts = []
            if isinstance(hl, str):
                hl_id = hl.strip()
            elif isinstance(hl, dict):
                hl_id = str(hl.get("id") or "").strip()
                hl_label = str(hl.get("label") or "").strip()
                why_hard = str(hl.get("why_hard") or "").strip()
                if isinstance(hl.get("attempts_died"), list):
                    attempts = hl["attempts_died"]
            hl_ref = by_id.get(hl_id) if hl_id else None
            if hl_ref:
                hl_title = hl_label or hl_ref["label"]
                hl_link = (
                    f'<a class="hard-link-node" href="#{esc(hl_ref["dom_id"])}" data-jump-node="{esc(hl_ref["dom_id"])}">'
                    f'<code>{esc(hl_id)}</code> {render_inline_markdown(hl_title, force_inline_math=True)}</a> '
                    + chip(STATUS_LABELS.get(hl_ref["status"], hl_ref["status"].capitalize()), f'chip-status status-{hl_ref["status"]}')
                )
            else:
                text = hl_label or hl_id or "Open bottleneck"
                id_part = f"<code>{esc(hl_id)}</code> " if hl_id and hl_label else ""
                hl_link = f'<span class="hard-link-node">{id_part}{render_inline_markdown(text, force_inline_math=True)}</span>'
            why_html = (
                f'<div class="hard-link-why critical-inline">{render_inline_markdown(why_hard, force_inline_math=True)}</div>'
                if why_hard
                else ""
            )
            attempts_html = ""
            if attempts:
                li_items: list[str] = []
                for att in attempts:
                    if not isinstance(att, dict):
                        continue
                    mech = str(att.get("mechanism") or "Attempt").strip()
                    cause = str(att.get("cause") or "").strip()
                    note = str(att.get("note") or "").strip()
                    raw_link = att.get("link")
                    link_html = ""
                    if isinstance(raw_link, dict) and raw_link.get("href"):
                        href = resolve_link_href(str(raw_link["href"]), repo_root, preview_cache)
                        l_label = esc(raw_link.get("label", raw_link["href"]))
                        link_html = f' <a class="link" href="{esc(href)}">{l_label}</a>'
                    elif isinstance(raw_link, str) and raw_link.strip():
                        href = resolve_link_href(raw_link.strip(), repo_root, preview_cache)
                        link_html = f' <a class="link" href="{esc(href)}">{esc(raw_link.strip())}</a>'
                    cause_chip = (
                        chip(DEATH_CAUSE_LABELS.get(cause.lower(), cause), f"chip-cause cause-{sanitize_dom_id(cause.lower())}")
                        if cause
                        else ""
                    )
                    note_html = f" — {render_inline_markdown(note, force_inline_math=True)}" if note else ""
                    li_items.append(
                        f"<li><strong>{render_inline_markdown(mech, force_inline_math=True)}</strong> {cause_chip}{note_html}{link_html}</li>"
                    )
                if li_items:
                    attempts_html = (
                        '<details class="attempts-died">'
                        f"<summary>Failed attempts ({len(li_items)})</summary>"
                        f'<ul class="attempts-list">{"".join(li_items)}</ul>'
                        "</details>"
                    )
            hard_html = (
                '<div class="hard-link-box">'
                f'<div class="hard-link-head"><span class="hard-link-kicker">Hard link</span>{hl_link}</div>'
                f"{why_html}{attempts_html}"
                "</div>"
            )

        cards.append(f'<article class="critical-card">{head}{target_html}{chain_html}{hard_html}</article>')

    return (
        '<section class="critical-strip" aria-label="Critical paths">'
        "<h2>Critical Paths &amp; Bottlenecks</h2>"
        f'<div class="critical-grid">{"".join(cards)}</div>'
        "</section>"
    )


def render_barriers_and_milestones(
    manifest: dict[str, Any],
    index: dict[str, Any],
    repo_root: Path,
    preview_cache: dict[Path, str],
) -> str:
    barriers = [b for b in (manifest.get("barriers") or []) if isinstance(b, dict)]
    milestones = [m for m in (manifest.get("milestones") or []) if isinstance(m, dict)]
    if not barriers and not milestones:
        return ""
    blocks: list[str] = []
    if barriers:
        items: list[str] = []
        for b in barriers:
            bid = str(b.get("id") or "").strip()
            blabel = str(b.get("label") or bid or "Barrier")
            auth = str(b.get("authority") or "").strip().lower()
            auth_chip = (
                chip(
                    BARRIER_AUTHORITY_LABELS.get(auth, auth.replace("_", " ").capitalize()),
                    f"chip-authority authority-{sanitize_dom_id(auth)}",
                )
                if auth
                else ""
            )
            id_html = f'<code class="node-id">{esc(bid)}</code>' if bid else ""
            desc = str(b.get("description") or "").strip()
            desc_html = f'<div class="markdown summary-markdown">{render_markdown(desc)}</div>' if desc else ""
            links_html = render_links(b.get("links"), repo_root, preview_cache)
            items.append(
                '<article class="barrier-card">'
                f'<div class="barrier-head">{id_html}<strong>{render_inline_markdown(blabel, force_inline_math=True)}</strong>{auth_chip}</div>'
                f"{desc_html}{links_html}"
                "</article>"
            )
        blocks.append(
            '<details class="meta-panel barriers-panel">'
            f"<summary>Known Barriers &amp; Obstructions ({len(barriers)})</summary>"
            f'<div class="barrier-grid">{"".join(items)}</div>'
            "</details>"
        )
    if milestones:
        by_id = index["by_id"]
        rows_html: list[str] = []
        for m in milestones:
            mid = str(m.get("id") or "").strip()
            owner = str(m.get("owner") or "").strip()
            title = str(m.get("title") or "").strip()
            outcome = str(m.get("outcome") or "").strip().lower()
            conclusion = str(m.get("conclusion") or "").strip()
            date = str(m.get("date") or "").strip()
            claims = m.get("claims") if isinstance(m.get("claims"), list) else []
            claim_links: list[str] = []
            for raw_cid in claims:
                cid = str(raw_cid).strip()
                if not cid:
                    continue
                target = by_id.get(cid)
                if target:
                    claim_links.append(jump_pill(f"<code>{esc(cid)}</code>", target["dom_id"], f'pill-status-{target["status"]}'))
                else:
                    claim_links.append(f"<code>{esc(cid)}</code>")
            out_chip = (
                chip(
                    MILESTONE_OUTCOME_LABELS.get(outcome, outcome.capitalize()),
                    f"chip-outcome outcome-{sanitize_dom_id(outcome)}",
                )
                if outcome
                else ""
            )
            rows_html.append(
                "<tr>"
                f"<td><code>{esc(mid)}</code></td>"
                f"<td>{esc(owner)}</td>"
                f"<td>{render_inline_markdown(title, force_inline_math=True)}</td>"
                f"<td>{out_chip}</td>"
                f"<td>{render_inline_markdown(conclusion, force_inline_math=True)}</td>"
                f"<td>{' '.join(claim_links)}</td>"
                f"<td>{esc(date)}</td>"
                "</tr>"
            )
        blocks.append(
            '<details class="meta-panel milestones-panel">'
            f"<summary>Recent Milestones ({len(milestones)})</summary>"
            '<div class="table-wrap"><table class="milestones-table">'
            "<thead><tr><th>ID</th><th>Owner</th><th>Milestone</th><th>Outcome</th><th>One-line finding</th><th>Claims</th><th>Date</th></tr></thead>"
            f'<tbody>{"".join(rows_html)}</tbody></table></div>'
            "</details>"
        )
    return f'<section class="meta-panels" aria-label="Barriers and milestones">{"".join(blocks)}</section>'


def render_toolbar(index: dict[str, Any]) -> str:
    entries = index["entries"]
    tabs = [
        '<button type="button" class="tab-btn" role="tab" id="tab-tree" data-tab="tree" aria-selected="true" aria-controls="view-tree">Tree</button>',
        '<button type="button" class="tab-btn" role="tab" id="tab-board" data-tab="board" aria-selected="false" aria-controls="view-board">Board</button>',
    ]
    if index["has_deps"]:
        tabs.append(
            '<button type="button" class="tab-btn" role="tab" id="tab-deps" data-tab="deps" aria-selected="false" aria-controls="view-deps">Dependencies</button>'
        )
    if index["graveyard_entries"]:
        tabs.append(
            f'<button type="button" class="tab-btn" role="tab" id="tab-graveyard" data-tab="graveyard" aria-selected="false" aria-controls="view-graveyard">Graveyard ({len(index["graveyard_entries"])})</button>'
        )

    filter_options = ['<option value="">All statuses</option>']
    for key in STATUS_ORDER:
        filter_options.append(f'<option value="status:{esc(key)}">{esc(STATUS_LABELS[key])}</option>')
    if any(e["review"] == "not_faithful" for e in entries):
        filter_options.append('<option value="review:not_faithful">Not faithful</option>')
    if any(e["verification"] == "lean_checked" for e in entries):
        filter_options.append('<option value="verification:lean_checked">Lean checked</option>')

    return (
        '<section class="dash-toolbar" aria-label="Dashboard view controls">'
        f'<div class="tab-bar" role="tablist" aria-label="Dashboard views">{"".join(tabs)}</div>'
        '<div class="toolbar-controls">'
        '<input type="search" id="dash-search" class="dash-search" placeholder="Filter nodes… (press /)" aria-label="Filter dashboard nodes" autocomplete="off">'
        f'<select id="dash-filter" class="dash-filter" aria-label="Filter by status or review">{"".join(filter_options)}</select>'
        '<span id="dash-match-count" class="match-count" aria-live="polite"></span>'
        '<button type="button" class="btn-tool" id="btn-expand-all">Expand all</button>'
        '<button type="button" class="btn-tool" id="btn-collapse-all">Collapse all</button>'
        "</div>"
        "</section>"
    )


def render_board_view(nodes: Any, index: dict[str, Any]) -> str:
    top_nodes = [n for n in (nodes or []) if isinstance(n, dict)]
    if not top_nodes:
        return (
            '<section id="view-board" class="tab-panel board-panel" role="tabpanel" aria-labelledby="tab-board" aria-label="Board view" hidden>'
            '<p class="empty-section">No nodes to display.</p>'
            "</section>"
        )
    entries = index["entries"]
    leaf_entries = [e for e in entries if e["is_leaf"]]

    # Aggregate leaf counts per top-level front.
    counts_by_front: dict[str, dict[str, int]] = {}
    totals: dict[str, int] = {b: 0 for b, _ in BOARD_BUCKETS}
    totals["total"] = 0
    front_order: list[tuple[str, str]] = []
    for top in top_nodes:
        t_entry = index["by_obj_id"][id(top)]
        fdom = t_entry["dom_id"]
        flabel = t_entry["label"]
        front_order.append((fdom, flabel))
        counts_by_front[fdom] = {b: 0 for b, _ in BOARD_BUCKETS}
        counts_by_front[fdom]["total"] = 0
    for leaf in leaf_entries:
        fdom = leaf["front_dom_id"]
        bucket = board_bucket_for_status(leaf["status"])
        if fdom in counts_by_front:
            counts_by_front[fdom][bucket] += 1
            counts_by_front[fdom]["total"] += 1
        totals[bucket] += 1
        totals["total"] += 1

    def cell_html(fdom: str, bucket: str, count: int) -> str:
        if count == 0:
            return '<td class="num-zero">0</td>'
        return (
            f'<td><button type="button" class="board-cell-btn" data-board-front="{esc(fdom)}" '
            f'data-board-status="{esc(bucket)}">{count}</button></td>'
        )

    rows_html: list[str] = []
    for fdom, flabel in front_order:
        row_counts = counts_by_front[fdom]
        cells = "".join(cell_html(fdom, b, row_counts[b]) for b, _ in BOARD_BUCKETS)
        total_cell = cell_html(fdom, "", row_counts["total"])
        rows_html.append(
            f'<tr><th scope="row"><a class="board-front-link" href="#{esc(fdom)}" data-jump-node="{esc(fdom)}">'
            f'{render_inline_markdown(flabel, force_inline_math=True)}</a></th>{cells}{total_cell}</tr>'
        )
    total_cells = "".join(cell_html("", b, totals[b]) for b, _ in BOARD_BUCKETS)
    total_row = f'<tr class="board-total-row"><th scope="row">All fronts</th>{total_cells}{cell_html("", "", totals["total"])}</tr>'
    headers = "".join(f"<th>{label}</th>" for _, label in BOARD_BUCKETS)
    matrix_html = (
        '<div class="table-wrap"><table class="board-matrix">'
        f"<thead><tr><th>Front</th>{headers}<th>Total</th></tr></thead>"
        f'<tbody>{"".join(rows_html)}{total_row}</tbody>'
        "</table></div>"
    )

    cards_html: list[str] = []
    for leaf in leaf_entries:
        bucket = board_bucket_for_status(leaf["status"])
        id_badge = f'<code class="node-id">{esc(leaf["id"])}</code>' if leaf["id"] else ""
        cards_html.append(
            f'<article class="board-card status-{esc(leaf["status"])}" '
            f'data-front="{esc(leaf["front_dom_id"])}" data-bucket="{esc(bucket)}" '
            f'data-status="{esc(leaf["status"])}" data-verification="{esc(leaf["verification"])}" '
            f'data-review="{esc(leaf["review"])}" data-search="{esc(leaf["search_blob"])}">'
            '<div class="board-card-top">'
            f'<span class="board-card-front">{render_inline_markdown(leaf["front_label"], force_inline_math=True)}</span>'
            f'{chip(STATUS_LABELS.get(leaf["status"], leaf["status"].capitalize()), f"chip-status status-{leaf["status"]}")}'
            "</div>"
            f'<div class="board-card-title">{id_badge}<a href="#{esc(leaf["dom_id"])}" data-jump-node="{esc(leaf["dom_id"])}">{render_inline_markdown(leaf["label"], force_inline_math=True)}</a></div>'
            f'<div class="board-card-chips">{render_verification_and_review_chips(leaf["verification"], leaf["review"])}</div>'
            "</article>"
        )

    return (
        '<section id="view-board" class="tab-panel board-panel" role="tabpanel" aria-labelledby="tab-board" aria-label="Board view" hidden>'
        f"{matrix_html}"
        '<div class="board-drill-bar">'
        f'<span id="board-filter-label">Showing all leaf items ({len(leaf_entries)})</span>'
        '<button type="button" class="btn-tool" id="board-reset" hidden>Show all</button>'
        "</div>"
        f'<div class="board-cards" id="board-cards">{"".join(cards_html)}</div>'
        "</section>"
    )


def render_deps_view(index: dict[str, Any]) -> str:
    if not index["has_deps"]:
        return ""
    entries = index["entries"]
    by_id = index["by_id"]
    used_by = index["used_by"]
    used_by_entries = index["used_by_entries"]

    tainted_important = [
        e for e in entries if e["tainted_by"] and e["status"] in {"active", "current", "proved", "open"}
    ]
    taint_banner = ""
    if tainted_important:
        items = []
        for e in tainted_important:
            id_part = f'<code>{esc(e["id"])}</code> ' if e["id"] else ""
            taint_list = ", ".join(f"<code>{esc(tid)}</code>" for tid in e["tainted_by"])
            items.append(
                f'<li>{jump_pill(id_part + render_inline_markdown(e["label"], force_inline_math=True), e["dom_id"])} '
                f'({esc(STATUS_LABELS.get(e["status"], e["status"]))}) &larr; {taint_list}</li>'
            )
        taint_banner = (
            '<div class="callout callout-taint">'
            f"<strong>Active / proved nodes with tainted prerequisites ({len(tainted_important)}):</strong>"
            f'<ul>{"".join(items)}</ul>'
            "</div>"
        )

    cards: list[str] = []
    for e in entries:
        down = used_by_entries.get(e["id"], []) if e["id"] else []
        if not e["depends_on"] and not down:
            continue
        up_items = []
        for dep_id in e["depends_on"]:
            dep = by_id.get(dep_id)
            if dep:
                up_items.append(
                    jump_pill(
                        f'<code>{esc(dep_id)}</code> {render_inline_markdown(dep["label"], force_inline_math=True)}',
                        dep["dom_id"],
                        f'pill-status-{dep["status"]}',
                    )
                )
            else:
                up_items.append(f'<span class="jump-pill pill-missing"><code>{esc(dep_id)}</code> (missing)</span>')

        down_items = []
        for de in down:
            tag = f'<code>{esc(de["id"])}</code> ' if de["id"] else ""
            down_items.append(
                jump_pill(
                    f'{tag}{render_inline_markdown(de["label"], force_inline_math=True)}',
                    de["dom_id"],
                    f'pill-status-{de["status"]}',
                )
            )
        trans_count = downstream_count(e["id"], used_by) if e["id"] else len(down)
        trans_label = f" ({trans_count} total downstream)" if trans_count > len(down) else ""
        id_badge = f'<code class="node-id">{esc(e["id"])}</code>' if e["id"] else ""
        taint_note = (
            f'<div class="dep-taint-note">Upstream taint: {", ".join(esc(t) for t in e["tainted_by"])}</div>'
            if e["tainted_by"]
            else ""
        )
        cards.append(
            f'<article class="dep-card status-{esc(e["status"])}" '
            f'data-status="{esc(e["status"])}" data-verification="{esc(e["verification"])}" '
            f'data-review="{esc(e["review"])}" data-search="{esc(e["search_blob"])}">'
            '<div class="dep-card-head">'
            f'<div class="dep-card-title">{id_badge}<a href="#{esc(e["dom_id"])}" data-jump-node="{esc(e["dom_id"])}">{render_inline_markdown(e["label"], force_inline_math=True)}</a></div>'
            f'<div class="dep-card-chips">{chip(STATUS_LABELS.get(e["status"], e["status"].capitalize()), f"chip-status status-{e["status"]}")}{render_verification_and_review_chips(e["verification"], e["review"])}</div>'
            "</div>"
            f"{taint_note}"
            '<div class="dep-cols">'
            f'<div class="dep-col"><span class="dep-kicker">Depends on ({len(e["depends_on"])})</span><div class="dep-pills">{"".join(up_items) or "<span class=muted-none>None</span>"}</div></div>'
            f'<div class="dep-col"><span class="dep-kicker">Used by ({len(down)}{trans_label})</span><div class="dep-pills">{"".join(down_items) or "<span class=muted-none>None</span>"}</div></div>'
            "</div>"
            "</article>"
        )

    return (
        '<section id="view-deps" class="tab-panel deps-panel" role="tabpanel" aria-labelledby="tab-deps" aria-label="Dependencies view" hidden>'
        f"{taint_banner}"
        f'<div class="deps-grid">{"".join(cards)}</div>'
        "</section>"
    )


def render_graveyard_view(index: dict[str, Any], repo_root: Path, preview_cache: dict[Path, str]) -> str:
    grave_entries = index["graveyard_entries"]
    if not grave_entries:
        return ""
    used_by_entries = index["used_by_entries"]

    causes_present: list[str] = []
    has_unspecified = False
    fronts_present: list[tuple[str, str]] = []
    seen_fronts: set[str] = set()
    for e in grave_entries:
        c = e["death_cause"]
        if c:
            if c not in causes_present:
                causes_present.append(c)
        else:
            has_unspecified = True
        if e["front_dom_id"] not in seen_fronts:
            seen_fronts.add(e["front_dom_id"])
            fronts_present.append((e["front_dom_id"], e["front_label"]))

    cause_pills = ['<button type="button" class="cause-pill" data-grave-cause="" aria-pressed="true">All</button>']
    for c in causes_present:
        c_label = DEATH_CAUSE_LABELS.get(c, c.replace("_", " ").capitalize())
        cause_pills.append(
            f'<button type="button" class="cause-pill" data-grave-cause="{esc(c)}" aria-pressed="false">{esc(c_label)}</button>'
        )
    if has_unspecified:
        cause_pills.append(
            '<button type="button" class="cause-pill" data-grave-cause="_none" aria-pressed="false">Unspecified</button>'
        )

    front_opts = ['<option value="">All fronts</option>'] + [
        f'<option value="{esc(fdom)}">{esc(flabel)}</option>' for fdom, flabel in fronts_present
    ]

    cards: list[str] = []
    for e in grave_entries:
        c_key = e["death_cause"] or "_none"
        cause_chip = (
            chip(
                DEATH_CAUSE_LABELS.get(e["death_cause"], e["death_cause"].replace("_", " ").capitalize()),
                f"chip-cause cause-{sanitize_dom_id(e['death_cause'])}",
            )
            if e["death_cause"]
            else ""
        )
        id_badge = f'<code class="node-id">{esc(e["id"])}</code>' if e["id"] else ""
        killed_html = (
            f'<div class="killed-by"><strong>Killed by:</strong> {render_inline_markdown(e["killed_by"], force_inline_math=True)}</div>'
            if e["killed_by"]
            else ""
        )
        desc_html = (
            f'<div class="markdown summary-markdown">{render_markdown(e["summary_text"])}</div>'
            if e["summary_text"]
            else ""
        )
        links_html = render_links(e["node"].get("links"), repo_root, preview_cache)
        down = used_by_entries.get(e["id"], []) if e["id"] else []
        blast_html = ""
        if down:
            down_pills = []
            for de in down:
                tag = f'<code>{esc(de["id"])}</code> ' if de["id"] else ""
                down_pills.append(
                    jump_pill(
                        f'{tag}{render_inline_markdown(de["label"], force_inline_math=True)}',
                        de["dom_id"],
                        f'pill-status-{de["status"]}',
                    )
                )
            blast_html = f'<div class="dep-row"><span class="dep-kicker">Used by</span>{"".join(down_pills)}</div>'

        cards.append(
            f'<article class="grave-card status-{esc(e["status"])}" '
            f'data-grave-cause="{esc(c_key)}" data-front="{esc(e["front_dom_id"])}" '
            f'data-status="{esc(e["status"])}" data-verification="{esc(e["verification"])}" '
            f'data-review="{esc(e["review"])}" data-search="{esc(e["search_blob"])}">'
            '<div class="grave-card-head">'
            f'<span class="board-card-front">{render_inline_markdown(e["front_label"], force_inline_math=True)}</span>'
            f'<div class="grave-chips">{chip(STATUS_LABELS.get(e["status"], e["status"].capitalize()), f"chip-status status-{e["status"]}")}{cause_chip}</div>'
            "</div>"
            f'<div class="grave-card-title">{id_badge}<a href="#{esc(e["dom_id"])}" data-jump-node="{esc(e["dom_id"])}">{render_inline_markdown(e["label"], force_inline_math=True)}</a></div>'
            f"{killed_html}{desc_html}{links_html}{blast_html}"
            "</article>"
        )

    return (
        '<section id="view-graveyard" class="tab-panel graveyard-panel" role="tabpanel" aria-labelledby="tab-graveyard" aria-label="Graveyard view" hidden>'
        '<div class="grave-filters">'
        f'<div class="cause-pills" role="group" aria-label="Filter by cause of death">{"".join(cause_pills)}</div>'
        f'<select id="grave-front-filter" class="dash-filter" aria-label="Filter graveyard by front">{"".join(front_opts)}</select>'
        "</div>"
        f'<div class="grave-grid" id="grave-grid">{"".join(cards)}</div>'
        "</section>"
    )


def render_legend() -> str:
    parts = ['<div class="legend-group"><div class="legend-title">Status</div><div class="legend">']
    for key in STATUS_ORDER:
        parts.append(chip(STATUS_LABELS[key], f"chip-status status-{key}"))
    parts.append("</div></div>")
    parts.append('<div class="legend-group"><div class="legend-title">Kinds</div><div class="legend">')
    for key in KIND_ORDER:
        parts.append(chip(KIND_LABELS[key], f"chip-kind kind-{key}"))
    parts.append("</div></div>")
    return "".join(parts)


def render_leaf_summary(nodes: Any) -> str:
    status_counts, kind_counts, total = leaf_counts(nodes)
    pieces = [
        '<div class="leaf-summary">',
        f'<div class="leaf-summary-title">Leaf count: <strong>{total}</strong></div>',
    ]
    if kind_counts:
        pieces.append('<div class="leaf-summary-row">Kinds')
        for key in KIND_ORDER:
            count = kind_counts.get(key, 0)
            if count:
                pieces.append(chip(f"{KIND_LABELS[key]} {count}", f"chip-kind kind-{key}"))
        pieces.append("</div>")
    if status_counts:
        pieces.append('<div class="leaf-summary-row">Statuses')
        for key in STATUS_ORDER:
            count = status_counts.get(key, 0)
            if count:
                pieces.append(chip(f"{STATUS_LABELS[key]} {count}", f"chip-status status-{key}"))
        pieces.append("</div>")
    pieces.append("</div>")
    return "".join(pieces)


def manifest_markdown_field(manifest: dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = manifest.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def render_proof_costs(manifest: dict[str, Any]) -> str:
    costs = manifest_markdown_field(manifest, "proof_costs")
    if not costs:
        return ""
    title = esc(str(manifest.get("proof_costs_title") or "Benchmark proof costs").strip() or "Benchmark proof costs")
    return (
        '<section class="briefing-card" id="proof-costs" aria-labelledby="proof-costs-heading">'
        f'<h2 id="proof-costs-heading">{title}</h2>'
        f'<div class="markdown">{render_markdown(costs)}</div></section>'
    )


def render_navigation(manifest: dict[str, Any], repo_root: Path, preview_cache: dict[Path, str]) -> str:
    items: list[str] = []
    for link in manifest.get("navigation") or []:
        if not isinstance(link, dict):
            continue
        label = str(link.get("label") or "").strip()
        raw_href = str(link.get("href") or "").strip()
        if not label or not raw_href:
            continue
        href = resolve_readable_href(raw_href, repo_root, preview_cache)
        desc = str(link.get("description") or "").strip()
        desc_span = f"<span>{render_inline_markdown(desc)}</span>" if desc else ""
        items.append(
            f'<a class="topic-link" href="{esc(href)}">'
            f"<strong>{render_inline_markdown(label)}</strong>{desc_span}</a>"
        )
    if not items:
        return ""
    return '<nav class="topic-index" aria-label="Where to start">' + "".join(items) + "</nav>"


def render_reading_guide(manifest: dict[str, Any]) -> str:
    guide = manifest_markdown_field(manifest, "reading_guide")
    if not guide:
        return ""
    guide_title = esc(
        str(manifest.get("reading_guide_title") or "Definitions by topic and how to read the results").strip()
        or "Definitions by topic and how to read the results"
    )
    rendered = render_markdown(guide)
    sections = re.split(r"(<h3\b[^>]*>.*?</h3>)", rendered, flags=re.DOTALL)
    topics = [sections[0]] if sections[0].strip() else []
    for index in range(1, len(sections), 2):
        heading = sections[index]
        body_html = sections[index + 1] if index + 1 < len(sections) else ""
        anchor = re.search(r'\bid="([^"]+)"', heading)
        title = re.sub(r"^<h3\b[^>]*>|</h3>$", "", heading)
        topic_id = f' id="{anchor[1]}"' if anchor else ""
        topics.append(
            f'<details class="definition-topic"{topic_id}>'
            f"<summary>{title}</summary>{body_html}</details>"
        )
    return (
        '<details class="reading-guide" id="reading-guide">'
        f"<summary>{guide_title}</summary>"
        '<p class="guide-tip">Choose a topic to expand its definitions.</p>'
        f'<div class="markdown">{"".join(topics)}</div>'
        "</details>"
    )


def legacy_briefing_text(manifest: dict[str, Any]) -> tuple[str, str, str]:
    goal_text = manifest_markdown_field(manifest, "goal", "current_goal")
    assessment_text = manifest_markdown_field(manifest, "honest_assessment", "assessment", "current_assessment")
    goal_assessment = manifest.get("goal_assessment")
    if isinstance(goal_assessment, str) and goal_assessment.strip():
        assessment_text = goal_assessment.strip()
    elif isinstance(goal_assessment, dict):
        goal_text = manifest_markdown_field(goal_assessment, "goal", "target") or goal_text
        assessment_text = (
            manifest_markdown_field(goal_assessment, "assessment", "honest_assessment", "status")
            or assessment_text
        )
    latest_progress = manifest_markdown_field(manifest, "latest_progress", "latest_significant_progress")
    return goal_text, assessment_text, latest_progress


def render_top_sections(manifest: dict[str, Any]) -> str:
    goal_text, assessment_text, latest_progress = legacy_briefing_text(manifest)

    def render_body(text: str) -> str:
        if not text:
            return '<p class="empty-section">Not yet filled in.</p>'
        return f'<div class="markdown briefing-markdown">{render_markdown(text)}</div>'

    return "\n".join(
        [
            '<section class="briefing-grid" aria-label="Campaign summary">',
            '<article class="briefing-card briefing-goal">',
            "<h2>Goal And Honest Assessment</h2>",
            render_body("\n\n".join(part for part in (goal_text, assessment_text) if part)),
            "</article>",
            '<article class="briefing-card briefing-progress">',
            "<h2>Latest Significant Progress</h2>",
            render_body(latest_progress),
            "</article>",
            "</section>",
        ]
    )


V2_TELEMETRY_PATTERNS = (
    re.compile(r"\bsnapshot\s+[0-9a-f]{6,}\b", re.I),
    re.compile(r"\+\d+L\s+active\s+core\b", re.I),
    re.compile(r"\b(?:TODO|TBD)\b"),
)

V2_STANDARD_ACRONYMS = frozenset(
    {
        "PDF", "HTML", "JSON", "YAML", "URL", "URI", "UTC", "CSV", "SVG", "PNG", "JPG",
        "TEX", "BIB", "API", "CLI", "DOI", "UTF", "ASCII", "CSS", "DOM", "XSS",
        "HTTP", "HTTPS", "WIP", "TODO", "TBD",
        "COLT", "STOC", "FOCS", "SODA", "ICML", "IEEE", "AMS", "ACM", "SIAM",
        "PAC", "LP", "ILP", "SDP", "PSD", "SAT", "CSP", "NP", "EXP", "PSPACE",
        "DAG", "BFS", "DFS", "SVD", "PCA", "FFT", "ODE", "PDE", "IID",
        "RHS", "LHS", "WLOG", "IFF",
        "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII",
        "NSF", "ERC",
    }
)


def _v2_plain_slug_source(text: str) -> str:
    cleaned = text.strip()
    cleaned = re.sub(r"\$\$|\$|\\\(|\\\)|\\\[|\\\]", " ", cleaned)
    cleaned = re.sub(
        r"\\(?:mathrm|mathcal|mathbb|mathfrak|mathbf|mathsf|operatorname|text|emph|textbf|textit)\b",
        " ",
        cleaned,
    )
    cleaned = cleaned.replace("{", " ").replace("}", " ").replace("\\", " ")
    return cleaned.lower()


def _v2_slugify_def_id(
    raw_id: str,
    term: str,
    symbol: str,
    used_ids: set[str],
    duplicate_warnings: list[str],
    where: str,
) -> str:
    explicit = raw_id.strip()
    if explicit:
        trimmed = explicit[4:] if explicit.lower().startswith("def-") else explicit
        slug = sanitize_dom_id(trimmed)
    else:
        source = term or symbol or "term"
        plain = re.sub(r"[^a-z0-9_-]+", "-", _v2_plain_slug_source(source)).strip("-")
        slug = sanitize_dom_id(plain or "term")
    base_id = f"def-{slug}"
    if explicit and base_id in used_ids:
        duplicate_warnings.append(f"Duplicate explicit definition id {base_id!r} in {where}; disambiguating.")
    cand = base_id
    suffix = 2
    while cand in used_ids:
        cand = f"{base_id}-{suffix}"
        suffix += 1
    used_ids.add(cand)
    return cand


def _v2_normalize_definitions(
    raw_items: Any,
    used_ids: set[str],
    duplicate_warnings: list[str],
    where: str,
    mdir: Path,
    rroot: Path,
    errors: list[str],
) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    if not isinstance(raw_items, list):
        return out
    for idx, item in enumerate(raw_items):
        if not isinstance(item, dict):
            continue
        term = str(item.get("term") or item.get("name") or "").strip()
        sym = str(item.get("symbol") or "").strip()
        defn = _v2_read_text_field(
            item,
            ("definition", "description", "summary", "body"),
            ("definition_file", "description_file", "file"),
            mdir,
            rroot,
            field_label=f"{where}[{idx}]",
            errors=errors,
        )
        if not (term or sym or defn):
            continue
        raw_id = str(item.get("id") or "").strip()
        def_id = _v2_slugify_def_id(raw_id, term, sym, used_ids, duplicate_warnings, f"{where}[{idx}]")
        out.append({"id": def_id, "term": term, "symbol": sym, "definition": defn})
    return out


def _v2_strip_nonprose(text: str) -> str:
    if not text:
        return ""
    stripped = re.sub(r"```.*?```", " ", text, flags=re.S)
    stripped = re.sub(r"`[^`\n]+`", " ", stripped)
    stripped = re.sub(r"\]\([^)]+\)", "]", stripped)
    stripped = re.sub(r"\$\$.+?\$\$", " ", stripped, flags=re.S)
    stripped = re.sub(r"\\\[.+?\\\]", " ", stripped, flags=re.S)
    stripped = re.sub(r"\\\(.+?\\\)", " ", stripped, flags=re.S)
    stripped = re.sub(r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\$)", " ", stripped)
    return stripped


def _v2_resolve_roots(repo_root: Path | None, manifest_dir: Path | None) -> tuple[Path, Path]:
    if repo_root is None and manifest_dir is None:
        cwd = Path.cwd().resolve()
        return cwd, cwd
    if repo_root is None:
        mdir = manifest_dir.resolve()  # type: ignore[union-attr]
        cwd = Path.cwd().resolve()
        try:
            mdir.relative_to(cwd)
            return cwd, mdir
        except ValueError:
            return mdir, mdir
    rroot = repo_root.resolve()
    mdir = (manifest_dir or rroot).resolve()
    return rroot, mdir


def _v2_resolve_file(raw_path: str, manifest_dir: Path, repo_root: Path) -> Path | None:
    cand_paths = [manifest_dir / raw_path]
    if repo_root != manifest_dir:
        cand_paths.append(repo_root / raw_path)
    for cand in cand_paths:
        resolved = cand.resolve()
        if resolved.is_file():
            return resolved
    return None


def _v2_read_text_field(
    obj: Any,
    inline_keys: tuple[str, ...],
    file_keys: tuple[str, ...],
    manifest_dir: Path,
    repo_root: Path,
    *,
    field_label: str,
    errors: list[str] | None = None,
) -> str:
    if isinstance(obj, str):
        return obj.strip()
    if not isinstance(obj, dict):
        return ""
    for fkey in file_keys:
        fval = obj.get(fkey)
        if isinstance(fval, str) and fval.strip():
            resolved = _v2_resolve_file(fval.strip(), manifest_dir, repo_root)
            if resolved is not None:
                return resolved.read_text(encoding="utf-8").strip()
            if errors is not None:
                errors.append(f"Missing referenced file for {field_label} ({fkey}): {fval.strip()}")
            return ""
    for ikey in inline_keys:
        ival = obj.get(ikey)
        if isinstance(ival, str) and ival.strip():
            return ival.strip()
    return ""


def _v2_normalize_links(raw_links: Any) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    if not isinstance(raw_links, list):
        return out
    for item in raw_links:
        if not isinstance(item, dict):
            continue
        href = str(item.get("href") or "").strip()
        label = str(item.get("label") or item.get("title") or href).strip()
        if not href or not label:
            continue
        out.append(
            {
                "label": label,
                "href": href,
                "kind": str(item.get("kind") or "").strip(),
                "description": str(item.get("description") or "").strip(),
            }
        )
    return out


def _v2_norm_token(value: Any) -> str:
    return re.sub(r"[\s-]+", "_", str(value or "").strip().lower())


def normalize_v2_manifest(
    manifest: dict[str, Any],
    *,
    repo_root: Path | None = None,
    manifest_dir: Path | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Normalize structured/shorthand/external-file v2 sections and collect missing-file errors."""
    rroot, mdir = _v2_resolve_roots(repo_root, manifest_dir)
    errors: list[str] = []

    def read_top_section(
        sec_key: str,
        file_key: str,
        default_title: str,
        inline_keys: tuple[str, ...] = ("summary", "body", "text", "description"),
        file_keys: tuple[str, ...] = ("summary_file", "body_file", "file"),
    ) -> tuple[dict[str, Any], Any, str]:
        raw = manifest.get(sec_key)
        top_file = manifest.get(file_key)
        if isinstance(top_file, str) and top_file.strip():
            resolved = _v2_resolve_file(top_file.strip(), mdir, rroot)
            if resolved is not None:
                text = resolved.read_text(encoding="utf-8").strip()
            else:
                errors.append(f"Missing referenced file for {file_key}: {top_file.strip()}")
                text = ""
            if isinstance(raw, dict):
                return raw, raw.get("title") or default_title, text
            return {}, default_title, text
        if isinstance(raw, str):
            return {}, default_title, raw.strip()
        if isinstance(raw, dict):
            text = _v2_read_text_field(
                raw,
                inline_keys,
                file_keys,
                mdir,
                rroot,
                field_label=sec_key,
                errors=errors,
            )
            return raw, str(raw.get("title") or default_title).strip() or default_title, text
        return {}, default_title, ""

    used_def_ids: set[str] = set()
    def_warnings: list[str] = []

    # 1. Problem & background
    p_raw, p_title, p_summary = read_top_section("problem", "problem_file", "The Problem & Background")
    definitions = _v2_normalize_definitions(
        p_raw.get("definitions") if isinstance(p_raw, dict) else [],
        used_def_ids,
        def_warnings,
        "problem.definitions",
        mdir,
        rroot,
        errors,
    )

    ex_raw = p_raw.get("example") if isinstance(p_raw, dict) else None
    ex_file = p_raw.get("example_file") if isinstance(p_raw, dict) else None
    example: dict[str, str] | None = None
    if isinstance(ex_file, str) and ex_file.strip():
        resolved = _v2_resolve_file(ex_file.strip(), mdir, rroot)
        if resolved is None:
            errors.append(f"Missing referenced file for problem.example_file: {ex_file.strip()}")
        else:
            example = {"title": "Worked example", "body": resolved.read_text(encoding="utf-8").strip()}
    elif isinstance(ex_raw, str) and ex_raw.strip():
        example = {"title": "Worked example", "body": ex_raw.strip()}
    elif isinstance(ex_raw, dict):
        ex_body = _v2_read_text_field(
            ex_raw,
            ("body", "text", "description", "summary"),
            ("body_file", "file"),
            mdir,
            rroot,
            field_label="problem.example",
            errors=errors,
        )
        ex_title = str(ex_raw.get("title") or "Worked example").strip()
        if ex_body:
            example = {"title": ex_title, "body": ex_body}

    problem = {
        "title": p_title,
        "summary": p_summary,
        "definitions": definitions,
        "example": example,
        "links": _v2_normalize_links(p_raw.get("links") if isinstance(p_raw, dict) else []),
    }

    # 2. Results
    r_raw, r_title, r_summary = read_top_section("results", "results_file", "Main Results So Far")
    r_items: list[dict[str, Any]] = []
    for idx, item in enumerate((r_raw.get("items") if isinstance(r_raw, dict) else []) or []):
        if isinstance(item, str) and item.strip():
            r_items.append(
                {
                    "title": f"Result {idx + 1}",
                    "status": "",
                    "verification": "",
                    "statement": item.strip(),
                    "links": [],
                }
            )
            continue
        if not isinstance(item, dict):
            continue
        stmt = _v2_read_text_field(
            item,
            ("statement", "description", "summary", "body"),
            ("statement_file", "description_file", "summary_file", "file"),
            mdir,
            rroot,
            field_label=f"results.items[{idx}]",
            errors=errors,
        )
        r_items.append(
            {
                "title": str(item.get("title") or item.get("label") or f"Result {idx + 1}").strip(),
                "status": _v2_norm_token(item.get("status")),
                "verification": _v2_norm_token(item.get("verification")),
                "statement": stmt,
                "links": _v2_normalize_links(item.get("links")),
            }
        )
    r_table = _v2_read_text_field(
        r_raw,
        ("table",),
        ("table_file",),
        mdir,
        rroot,
        field_label="results.table",
        errors=errors,
    )
    results = {
        "title": r_title,
        "summary": r_summary,
        "items": r_items,
        "table": r_table,
        "links": _v2_normalize_links(r_raw.get("links") if isinstance(r_raw, dict) else []),
    }

    # 3. Open questions
    q_raw, q_title, q_summary = read_top_section("open_questions", "open_questions_file", "Main Open Questions")
    q_items: list[dict[str, Any]] = []
    for idx, item in enumerate((q_raw.get("items") if isinstance(q_raw, dict) else []) or []):
        if isinstance(item, str) and item.strip():
            q_items.append(
                {
                    "title": f"Question {idx + 1}",
                    "priority": "",
                    "description": item.strip(),
                    "links": [],
                }
            )
            continue
        if not isinstance(item, dict):
            continue
        desc = _v2_read_text_field(
            item,
            ("description", "summary", "statement", "body"),
            ("description_file", "summary_file", "statement_file", "file"),
            mdir,
            rroot,
            field_label=f"open_questions.items[{idx}]",
            errors=errors,
        )
        q_items.append(
            {
                "title": str(item.get("title") or item.get("label") or f"Question {idx + 1}").strip(),
                "priority": _v2_norm_token(item.get("priority")),
                "description": desc,
                "links": _v2_normalize_links(item.get("links")),
            }
        )
    open_questions = {
        "title": q_title,
        "summary": q_summary,
        "items": q_items,
        "links": _v2_normalize_links(q_raw.get("links") if isinstance(q_raw, dict) else []),
    }

    # 4. Latest round & active investigation
    l_raw, l_title, l_summary = read_top_section(
        "latest_round",
        "latest_round_file",
        "Latest Round & Active Investigation",
    )
    achieved = _v2_read_text_field(
        l_raw,
        ("achieved",),
        ("achieved_file",),
        mdir,
        rroot,
        field_label="latest_round.achieved",
        errors=errors,
    )
    active_inv = _v2_read_text_field(
        l_raw,
        ("active_investigation", "active", "next"),
        ("active_investigation_file", "active_file"),
        mdir,
        rroot,
        field_label="latest_round.active_investigation",
        errors=errors,
    )
    latest_round = {
        "title": l_title,
        "round": str(l_raw.get("round") or "").strip() if isinstance(l_raw, dict) else "",
        "date": str(l_raw.get("date") or "").strip() if isinstance(l_raw, dict) else "",
        "summary": l_summary,
        "achieved": achieved,
        "active_investigation": active_inv,
        "links": _v2_normalize_links(l_raw.get("links") if isinstance(l_raw, dict) else []),
    }

    # 5. Five-Hallmarks Unification Scorecard (optional)
    raw_sc = manifest.get("scorecard")
    top_sc_file = manifest.get("scorecard_file")
    sc_default_title = "Five-Hallmarks Unification Scorecard"
    sc_title = sc_default_title
    sc_summary = ""
    sc_raw_items: Any = []
    sc_conclusion = ""
    sc_links: list[dict[str, str]] = []
    if isinstance(top_sc_file, str) and top_sc_file.strip():
        resolved = _v2_resolve_file(top_sc_file.strip(), mdir, rroot)
        if resolved is not None:
            sc_summary = resolved.read_text(encoding="utf-8").strip()
        else:
            errors.append(f"Missing referenced file for scorecard_file: {top_sc_file.strip()}")
        if isinstance(raw_sc, dict):
            sc_title = str(raw_sc.get("title") or sc_default_title).strip() or sc_default_title
            sc_raw_items = raw_sc.get("items") if isinstance(raw_sc.get("items"), list) else raw_sc.get("hallmarks")
            sc_conclusion = _v2_read_text_field(
                raw_sc,
                ("conclusion", "diagnosis"),
                ("conclusion_file",),
                mdir,
                rroot,
                field_label="scorecard.conclusion",
                errors=errors,
            )
            sc_links = _v2_normalize_links(raw_sc.get("links"))
    elif isinstance(raw_sc, list):
        sc_raw_items = raw_sc
    elif isinstance(raw_sc, str):
        sc_summary = raw_sc.strip()
    elif isinstance(raw_sc, dict):
        sc_title = str(raw_sc.get("title") or sc_default_title).strip() or sc_default_title
        sc_summary = _v2_read_text_field(
            raw_sc,
            ("summary", "body", "text", "description"),
            ("summary_file", "body_file", "file"),
            mdir,
            rroot,
            field_label="scorecard",
            errors=errors,
        )
        sc_raw_items = raw_sc.get("items") if isinstance(raw_sc.get("items"), list) else raw_sc.get("hallmarks")
        sc_conclusion = _v2_read_text_field(
            raw_sc,
            ("conclusion", "diagnosis"),
            ("conclusion_file",),
            mdir,
            rroot,
            field_label="scorecard.conclusion",
            errors=errors,
        )
        sc_links = _v2_normalize_links(raw_sc.get("links"))

    sc_items: list[dict[str, str]] = []
    for idx, item in enumerate(sc_raw_items if isinstance(sc_raw_items, list) else []):
        if not isinstance(item, dict):
            continue
        hallmark_name = str(item.get("hallmark") or item.get("title") or item.get("name") or f"Hallmark {idx + 1}").strip()
        raw_stage = str(item.get("stage") or "").strip()
        raw_secondary = str(item.get("secondary_stage") or "").strip()
        scope_note = str(item.get("scope") or item.get("stage_note") or "").strip()
        what_changed = _v2_read_text_field(
            item,
            ("what_changed", "achieved", "evidence", "summary"),
            ("what_changed_file", "evidence_file"),
            mdir,
            rroot,
            field_label=f"scorecard.items[{idx}].what_changed",
            errors=errors,
        )
        blocker = _v2_read_text_field(
            item,
            ("blocker", "exact_blocker", "falsifier", "gap"),
            ("blocker_file", "falsifier_file"),
            mdir,
            rroot,
            field_label=f"scorecard.items[{idx}].blocker",
            errors=errors,
        )
        sc_items.append(
            {
                "hallmark": hallmark_name,
                "stage": _v2_norm_token(raw_stage),
                "raw_stage": raw_stage,
                "secondary_stage": _v2_norm_token(raw_secondary),
                "raw_secondary_stage": raw_secondary,
                "scope": scope_note,
                "what_changed": what_changed,
                "blocker": blocker,
            }
        )

    scorecard = {
        "title": sc_title,
        "summary": sc_summary,
        "items": sc_items,
        "conclusion": sc_conclusion,
        "links": sc_links,
    }

    # 6. Technical Terms & Notation (optional glossary)
    raw_g = manifest.get("glossary")
    top_g_file = manifest.get("glossary_file")
    g_default_title = "Technical Terms & Notation"
    g_title = g_default_title
    g_summary = ""
    g_raw_items: Any = []
    g_links: list[dict[str, str]] = []
    if isinstance(top_g_file, str) and top_g_file.strip():
        resolved = _v2_resolve_file(top_g_file.strip(), mdir, rroot)
        if resolved is not None:
            g_summary = resolved.read_text(encoding="utf-8").strip()
        else:
            errors.append(f"Missing referenced file for glossary_file: {top_g_file.strip()}")
        if isinstance(raw_g, dict):
            g_title = str(raw_g.get("title") or g_default_title).strip() or g_default_title
            g_raw_items = raw_g.get("items") if isinstance(raw_g.get("items"), list) else raw_g.get("definitions")
            g_links = _v2_normalize_links(raw_g.get("links"))
    elif isinstance(raw_g, list):
        g_raw_items = raw_g
    elif isinstance(raw_g, str):
        g_summary = raw_g.strip()
    elif isinstance(raw_g, dict):
        g_title = str(raw_g.get("title") or g_default_title).strip() or g_default_title
        g_summary = _v2_read_text_field(
            raw_g,
            ("summary", "body", "text", "description"),
            ("summary_file", "body_file", "file"),
            mdir,
            rroot,
            field_label="glossary",
            errors=errors,
        )
        g_raw_items = raw_g.get("items") if isinstance(raw_g.get("items"), list) else raw_g.get("definitions")
        g_links = _v2_normalize_links(raw_g.get("links"))

    g_items = _v2_normalize_definitions(
        g_raw_items,
        used_def_ids,
        def_warnings,
        "glossary.items",
        mdir,
        rroot,
        errors,
    )
    glossary = {
        "title": g_title,
        "summary": g_summary,
        "items": g_items,
        "links": g_links,
    }

    # 6. References (optional)
    raw_refs = manifest.get("references")
    refs: dict[str, list[dict[str, str]]] = {
        "related_dashboards": [],
        "documents": [],
        "external": [],
        "general": [],
    }
    if isinstance(raw_refs, list):
        refs["general"] = _v2_normalize_links(raw_refs)
    elif isinstance(raw_refs, dict):
        refs["related_dashboards"] = _v2_normalize_links(raw_refs.get("related_dashboards"))
        refs["documents"] = _v2_normalize_links(raw_refs.get("documents"))
        refs["external"] = _v2_normalize_links(raw_refs.get("external"))

    norm = {
        "title": str(manifest.get("title") or "").strip(),
        "subtitle": str(manifest.get("subtitle") or manifest.get("description") or "").strip(),
        "status": _v2_norm_token(manifest.get("status")),
        "version": str(manifest.get("version") or manifest.get("campaign_version") or "").strip(),
        "updated": str(manifest.get("updated") or manifest.get("updated_at") or "").strip(),
        "problem": problem,
        "results": results,
        "open_questions": open_questions,
        "latest_round": latest_round,
        "scorecard": scorecard,
        "glossary": glossary,
        "references": refs,
        "_def_warnings": def_warnings,
    }
    return norm, errors


def _v2_section_nonempty(sec_name: str, sec: dict[str, Any]) -> bool:
    if sec_name == "problem":
        return bool(sec["summary"] or sec["definitions"] or sec["example"] or sec["links"])
    if sec_name == "results":
        return bool(sec["summary"] or sec["items"] or sec["table"] or sec["links"])
    if sec_name == "open_questions":
        return bool(sec["summary"] or sec["items"] or sec["links"])
    if sec_name == "latest_round":
        return bool(sec["summary"] or sec["achieved"] or sec["active_investigation"] or sec["links"])
    if sec_name == "scorecard":
        return bool(sec["summary"] or sec["items"] or sec["conclusion"] or sec["links"])
    if sec_name == "glossary":
        return bool(sec["summary"] or sec["items"] or sec["links"])
    return False


def _v2_check_local_href(raw_href: str, manifest_dir: Path, repo_root: Path) -> bool:
    parsed = urlsplit(raw_href)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return True
    rel = Path(parsed.path)
    if (manifest_dir / rel).exists():
        return True
    if repo_root != manifest_dir and (repo_root / rel).exists():
        return True
    return False


def lint_v2_manifest(
    manifest: dict[str, Any],
    *,
    repo_root: Path | None = None,
    manifest_dir: Path | None = None,
) -> dict[str, list[str]]:
    """Validate structural integrity, referenced files, local links, and prose hygiene for v2."""
    rroot, mdir = _v2_resolve_roots(repo_root, manifest_dir)
    norm, file_errors = normalize_v2_manifest(manifest, repo_root=rroot, manifest_dir=mdir)
    errors: list[str] = list(file_errors)
    warnings: list[str] = list(norm.get("_def_warnings") or [])

    if not norm["title"]:
        errors.append("Manifest must include a non-empty 'title'.")

    core_names = ("problem", "results", "open_questions", "latest_round")
    populated = [name for name in core_names if _v2_section_nonempty(name, norm[name])]
    if not populated:
        errors.append("Dashboard v2 manifest must populate at least one core section (problem, results, open_questions, latest_round).")
    else:
        for name in core_names:
            if name not in populated:
                warnings.append(f"Core section '{name}' is missing or empty.")

    if not norm["problem"]["definitions"] and not norm["glossary"]["items"] and not norm["glossary"]["summary"]:
        warnings.append("No definitions or glossary entries found; define non-standard technical terms and objects.")

    if not norm["updated"]:
        warnings.append("Top-level 'updated' date stamp is missing.")

    if norm["status"] and norm["status"] not in V2_STATUS_LABELS:
        warnings.append(f"Unknown top-level status value: {norm['status']}")

    for idx, item in enumerate(norm["results"]["items"]):
        st = item["status"]
        ver = item["verification"]
        if st and st not in V2_STATUS_LABELS:
            warnings.append(f"Result item {idx + 1} ({item['title']!r}) has unknown status: {st}")
        if ver and ver not in VERIFICATION_LABELS:
            warnings.append(f"Result item {idx + 1} ({item['title']!r}) has unknown verification: {ver}")

    for idx, item in enumerate(norm["open_questions"]["items"]):
        prio = item["priority"]
        if prio and prio not in V2_PRIORITY_LABELS:
            warnings.append(f"Open question {idx + 1} ({item['title']!r}) has unknown priority: {prio}")

    pct_rating_re = re.compile(r"\b\d{1,3}\s*%")
    for idx, item in enumerate(norm["scorecard"]["items"]):
        h_label = item["hallmark"]
        if any(pct_rating_re.search(val) for val in (item["raw_stage"], item["raw_secondary_stage"], item["scope"]) if val):
            warnings.append(
                f"Scorecard item {idx + 1} ({h_label!r}) uses a subjective percentage score; use anchored stages (None, Wrapper, Scoped, Unified, Breakthrough)."
            )
        st = item["stage"]
        if not st:
            warnings.append(f"Scorecard item {idx + 1} ({h_label!r}) is missing an anchored 'stage' value.")
        elif st not in V2_HALLMARK_STAGES:
            warnings.append(f"Scorecard item {idx + 1} ({h_label!r}) has unknown stage: {st}")
        sec_st = item["secondary_stage"]
        if sec_st and sec_st not in V2_HALLMARK_STAGES:
            warnings.append(f"Scorecard item {idx + 1} ({h_label!r}) has unknown secondary_stage: {sec_st}")
        if not item["what_changed"]:
            warnings.append(f"Scorecard item {idx + 1} ({h_label!r}) is missing 'what_changed' evidence.")
        if not item["blocker"]:
            warnings.append(f"Scorecard item {idx + 1} ({h_label!r}) is missing an honest 'blocker' / falsifier.")

    # Collect all links & prose strings for local-link, definition-anchor, acronym, and telemetry checks
    link_sources: list[tuple[str, dict[str, str]]] = []
    for sec in ("problem", "results", "open_questions", "latest_round", "scorecard", "glossary"):
        for lnk in norm[sec]["links"]:
            link_sources.append((f"{sec}.links", lnk))
    for idx, item in enumerate(norm["results"]["items"]):
        for lnk in item["links"]:
            link_sources.append((f"results.items[{idx}].links", lnk))
    for idx, item in enumerate(norm["open_questions"]["items"]):
        for lnk in item["links"]:
            link_sources.append((f"open_questions.items[{idx}].links", lnk))
    for group_name, entries in norm["references"].items():
        for lnk in entries:
            link_sources.append((f"references.{group_name}", lnk))

    for where, lnk in link_sources:
        if not _v2_check_local_href(lnk["href"], mdir, rroot):
            warnings.append(f"Broken relative link in {where}: {lnk['href']}")

    prose_chunks: list[tuple[str, str]] = [
        ("subtitle", norm["subtitle"]),
        ("latest_round.summary", norm["latest_round"]["summary"]),
        ("latest_round.achieved", norm["latest_round"]["achieved"]),
        ("latest_round.active_investigation", norm["latest_round"]["active_investigation"]),
        ("problem.summary", norm["problem"]["summary"]),
        ("results.summary", norm["results"]["summary"]),
        ("results.table", norm["results"]["table"]),
        ("scorecard.summary", norm["scorecard"]["summary"]),
        ("scorecard.conclusion", norm["scorecard"]["conclusion"]),
        ("open_questions.summary", norm["open_questions"]["summary"]),
        ("glossary.summary", norm["glossary"]["summary"]),
    ]
    if norm["problem"]["example"]:
        prose_chunks.append(("problem.example", norm["problem"]["example"]["body"]))
    for idx, item in enumerate(norm["results"]["items"]):
        prose_chunks.append((f"results.items[{idx}]", item["statement"]))
    for idx, item in enumerate(norm["scorecard"]["items"]):
        if item["what_changed"]:
            prose_chunks.append((f"scorecard.items[{idx}].what_changed", item["what_changed"]))
        if item["blocker"]:
            prose_chunks.append((f"scorecard.items[{idx}].blocker", item["blocker"]))
    for idx, item in enumerate(norm["open_questions"]["items"]):
        prose_chunks.append((f"open_questions.items[{idx}]", item["description"]))
    for idx, d in enumerate(norm["problem"]["definitions"]):
        prose_chunks.append((f"problem.definitions[{idx}]", d["definition"]))
    for idx, d in enumerate(norm["glossary"]["items"]):
        prose_chunks.append((f"glossary.items[{idx}]", d["definition"]))

    for where, text in prose_chunks:
        if not text:
            continue
        for pat in V2_TELEMETRY_PATTERNS:
            m = pat.search(text)
            if m:
                warnings.append(f"Raw campaign-telemetry residue ({m.group(0)!r}) in {where}.")
                break

    # Dangling #def-... anchor check
    all_defs = norm["problem"]["definitions"] + norm["glossary"]["items"]
    defined_def_ids = {d["id"] for d in all_defs}
    anchor_chunks: list[tuple[str, str]] = list(prose_chunks)
    for idx, item in enumerate(norm["results"]["items"]):
        anchor_chunks.append((f"results.items[{idx}].title", item["title"]))
    for idx, item in enumerate(norm["scorecard"]["items"]):
        anchor_chunks.append((f"scorecard.items[{idx}].hallmark", item["hallmark"]))
        if item["scope"]:
            anchor_chunks.append((f"scorecard.items[{idx}].scope", item["scope"]))
    for idx, item in enumerate(norm["open_questions"]["items"]):
        anchor_chunks.append((f"open_questions.items[{idx}].title", item["title"]))
    for where, text in anchor_chunks:
        if not text:
            continue
        for m in re.finditer(r"\]\(#(def-[A-Za-z0-9_.-]+)\)", text):
            target_id = m.group(1)
            if target_id not in defined_def_ids:
                warnings.append(f"Dangling definition link '#{target_id}' in {where}.")

    # Unexplained specialist acronym check across main narrative prose
    explained_acronyms: set[str] = set()
    acr_pat = re.compile(r"\b([A-Z]{3,6})\b")
    for d in all_defs:
        for field_val in (d["term"], d["symbol"], d["definition"]):
            explained_acronyms.update(acr_pat.findall(field_val))
    if norm["glossary"]["summary"]:
        explained_acronyms.update(acr_pat.findall(norm["glossary"]["summary"]))

    scan_chunks: list[tuple[str, str]] = [
        ("subtitle", norm["subtitle"]),
        ("latest_round.summary", norm["latest_round"]["summary"]),
        ("latest_round.achieved", norm["latest_round"]["achieved"]),
        ("latest_round.active_investigation", norm["latest_round"]["active_investigation"]),
        ("problem.summary", norm["problem"]["summary"]),
        ("results.summary", norm["results"]["summary"]),
        ("results.table", norm["results"]["table"]),
        ("scorecard.summary", norm["scorecard"]["summary"]),
        ("scorecard.conclusion", norm["scorecard"]["conclusion"]),
        ("open_questions.summary", norm["open_questions"]["summary"]),
    ]
    if norm["problem"]["example"]:
        scan_chunks.append(("problem.example", norm["problem"]["example"]["body"]))
    for idx, item in enumerate(norm["results"]["items"]):
        scan_chunks.append((f"results.items[{idx}]", item["statement"]))
    for idx, item in enumerate(norm["scorecard"]["items"]):
        if item["what_changed"]:
            scan_chunks.append((f"scorecard.items[{idx}].what_changed", item["what_changed"]))
        if item["blocker"]:
            scan_chunks.append((f"scorecard.items[{idx}].blocker", item["blocker"]))
    for idx, item in enumerate(norm["open_questions"]["items"]):
        scan_chunks.append((f"open_questions.items[{idx}]", item["description"]))

    stripped_scan_chunks: list[tuple[str, str]] = []
    for where, text in scan_chunks:
        if not text:
            continue
        cleaned = _v2_strip_nonprose(text)
        stripped_scan_chunks.append((where, cleaned))
        for m in re.finditer(r"\(([A-Z]{3,6})(?:[),;\s=])", cleaned):
            explained_acronyms.add(m.group(1))
        for m in re.finditer(r"\b([A-Z]{3,6})\s*\([^)]{4,}\)", cleaned):
            explained_acronyms.add(m.group(1))

    reported_acronyms: set[str] = set()
    for where, cleaned in stripped_scan_chunks:
        for m in acr_pat.finditer(cleaned):
            tok = m.group(1)
            if tok in V2_STANDARD_ACRONYMS or tok in explained_acronyms or tok in reported_acronyms:
                continue
            reported_acronyms.add(tok)
            warnings.append(
                f"Unexplained specialist acronym {tok!r} in {where}; define it in problem.definitions, glossary, or inline at first use."
            )

    return {"errors": errors, "warnings": warnings}


def render_v2_html(
    manifest: dict[str, Any],
    repo_root: Path | None = None,
    manifest_path: Path | None = None,
) -> str:
    """Render an expository v2 campaign briefing dashboard."""
    resolved_manifest = manifest_path.resolve() if manifest_path is not None else None
    manifest_dir = resolved_manifest.parent if resolved_manifest is not None else None
    rroot, mdir = _v2_resolve_roots(repo_root, manifest_dir)
    preview_cache: dict[Path, str] = {}

    norm, _ = normalize_v2_manifest(manifest, repo_root=rroot, manifest_dir=mdir)

    def resolve_href(raw_href: str) -> str:
        return resolve_readable_href(raw_href, rroot, preview_cache, manifest_dir=mdir)

    def render_prose(text: str) -> str:
        if not text:
            return ""
        return f'<div class="prose markdown">{render_markdown(text, link_resolver=resolve_href)}</div>'

    def render_inline(text: str) -> str:
        return render_inline_markdown(text, force_inline_math=True, link_resolver=resolve_href)

    def render_def_controls(group_id: str) -> str:
        return (
            f'<div class="def-controls" data-def-group="{esc(group_id)}">'
            '<button type="button" class="def-toggle-btn" data-def-action="expand">Expand all</button>'
            '<button type="button" class="def-toggle-btn" data-def-action="collapse">Collapse all</button>'
            "</div>"
        )

    def render_def_list(items: list[dict[str, str]], group_id: str, extra_cls: str = "") -> str:
        li_items = []
        for d in items:
            sym_part = f' <span class="def-sym">({render_inline(d["symbol"])})</span>' if d["symbol"] else ""
            if d["term"]:
                summary_title = f'<span class="def-term">{render_inline(d["term"])}</span>{sym_part}'
            else:
                summary_title = f'<span class="def-term">{render_inline(d["symbol"])}</span>'
            def_body = render_prose(d["definition"]) if d["definition"] else ""
            li_items.append(
                "<li>"
                f'<details class="def-item" id="{esc(d["id"])}">'
                f'<summary class="def-summary">{summary_title}</summary>'
                + (f'<div class="def-body">{def_body}</div>' if def_body else "")
                + "</details></li>"
            )
        cls_attr = f"def-list {extra_cls}".strip()
        return f'<ul class="{esc(cls_attr)}" id="{esc(group_id)}">{"".join(li_items)}</ul>'

    def render_pill_links(links: list[dict[str, str]]) -> str:
        if not links:
            return ""
        items = []
        for lnk in links:
            href = resolve_href(lnk["href"])
            k_tag = f' <span class="link-kind">{esc(lnk["kind"])}</span>' if lnk["kind"] else ""
            items.append(f'<a class="ref-pill" href="{esc(href)}">{render_inline(lnk["label"])}{k_tag}</a>')
        return f'<div class="pill-links">{"".join(items)}</div>'

    toc_entries: list[tuple[str, str]] = []
    sections_html: list[str] = []

    def add_toc(sec_id: str, title_text: str) -> None:
        toc_entries.append((sec_id, f"{len(toc_entries) + 1}. {title_text}"))

    # 1. Latest Round & Active Investigation (first under masthead for quick scanning)
    lr = norm["latest_round"]
    if _v2_section_nonempty("latest_round", lr):
        add_toc("latest-round", "Latest Round")
        eyebrow_parts = [p for p in (lr["round"], lr["date"]) if p]
        eyebrow_html = (
            f'<div class="activity-eyebrow">{esc(" · ".join(eyebrow_parts))}</div>' if eyebrow_parts else ""
        )
        parts = [
            '<section class="section activity-band" id="latest-round">',
            eyebrow_html,
            f"<h2>{esc(lr['title'])}</h2>",
        ]
        if lr["summary"]:
            parts.append(render_prose(lr["summary"]))
        if lr["achieved"]:
            parts.append('<div class="activity-sub"><h3 class="subhead">Achieved in latest round</h3>' + render_prose(lr["achieved"]) + "</div>")
        if lr["active_investigation"]:
            parts.append('<div class="activity-sub"><h3 class="subhead">Active investigation</h3>' + render_prose(lr["active_investigation"]) + "</div>")
        parts.append(render_pill_links(lr["links"]))
        parts.append("</section>")
        sections_html.append("\n".join(p for p in parts if p))

    # 2. Problem & Background
    prob = norm["problem"]
    if _v2_section_nonempty("problem", prob):
        add_toc("problem", "Problem & Background")
        parts = [
            f'<section class="section" id="problem">',
            f"<h2>{esc(prob['title'])}</h2>",
        ]
        if prob["summary"]:
            parts.append(render_prose(prob["summary"]))
        if prob["definitions"]:
            parts.append(
                '<div class="def-head-row">'
                f'<h3 class="subhead">Key definitions <span class="def-count">({len(prob["definitions"])})</span></h3>'
                + render_def_controls("problem-defs")
                + "</div>"
                + render_def_list(prob["definitions"], "problem-defs")
            )
        if prob["example"]:
            ex = prob["example"]
            parts.append(
                '<aside class="callout-example">'
                f'<div class="callout-kicker">{esc(ex["title"] or "Worked example")}</div>'
                f"{render_prose(ex['body'])}"
                "</aside>"
            )
        parts.append(render_pill_links(prob["links"]))
        parts.append("</section>")
        sections_html.append("\n".join(p for p in parts if p))

    # 3. Main Results So Far
    res = norm["results"]
    if _v2_section_nonempty("results", res):
        add_toc("results", "Main Results")
        parts = [
            '<section class="section" id="results">',
            f"<h2>{esc(res['title'])}</h2>",
        ]
        if res["summary"]:
            parts.append(render_prose(res["summary"]))
        if res["items"]:
            cards = []
            for item in res["items"]:
                st = item["status"]
                ver = item["verification"]
                st_cls = f"result-status-{sanitize_dom_id(st)}" if st else "result-status-open"
                badges = []
                if st:
                    badges.append(
                        f'<span class="badge badge-status status-{esc(sanitize_dom_id(st))}">'
                        f'{esc(V2_STATUS_LABELS.get(st, st.replace("_", " ").capitalize()))}</span>'
                    )
                if ver:
                    badges.append(
                        f'<span class="badge badge-ver ver-{esc(sanitize_dom_id(ver))}">'
                        f'{esc(VERIFICATION_LABELS.get(ver, ver.replace("_", " ").capitalize()))}</span>'
                    )
                badges_html = f'<div class="card-badges">{"".join(badges)}</div>' if badges else ""
                cards.append(
                    f'<article class="result-card {st_cls}">'
                    f'<div class="card-head"><h3 class="card-title">{render_inline(item["title"])}</h3>{badges_html}</div>'
                    + (render_prose(item["statement"]) if item["statement"] else "")
                    + render_pill_links(item["links"])
                    + "</article>"
                )
            parts.append(f'<div class="result-list">{"".join(cards)}</div>')
        if res["table"]:
            parts.append('<div class="results-table-block">' + render_prose(res["table"]) + "</div>")
        parts.append(render_pill_links(res["links"]))
        parts.append("</section>")
        sections_html.append("\n".join(p for p in parts if p))

    # 4. Five-Hallmarks Unification Scorecard (optional, for theory-building campaigns)
    sc = norm["scorecard"]
    if _v2_section_nonempty("scorecard", sc):
        add_toc("scorecard", "Hallmarks Scorecard")
        parts = [
            '<section class="section" id="scorecard">',
            f"<h2>{esc(sc['title'])}</h2>",
        ]
        if sc["summary"]:
            parts.append(render_prose(sc["summary"]))
        if sc["items"]:
            scale_pills = [
                f'<span class="badge badge-stage stage-{esc(st)}" title="{esc(V2_HALLMARK_STAGE_DESCRIPTIONS[st])}">'
                f'{esc(V2_HALLMARK_STAGES[st])}</span>'
                for st in V2_HALLMARK_STAGE_ORDER
            ]
            parts.append(
                '<div class="stage-scale" aria-label="Anchored maturity stages">'
                '<span class="stage-scale-label">Anchored stages:</span>'
                + "".join(scale_pills)
                + "</div>"
            )
            rows_html = []
            for item in sc["items"]:
                st = item["stage"]
                sec_st = item["secondary_stage"]
                st_cls = sanitize_dom_id(st) if st in V2_HALLMARK_STAGES else "none"
                st_label = V2_HALLMARK_STAGES.get(st, item["raw_stage"] or "Unset")
                stage_badges = [f'<span class="badge badge-stage stage-{esc(st_cls)}">{esc(st_label)}</span>']
                if sec_st:
                    sec_cls = sanitize_dom_id(sec_st) if sec_st in V2_HALLMARK_STAGES else "none"
                    sec_label = V2_HALLMARK_STAGES.get(sec_st, item["raw_secondary_stage"])
                    stage_badges.append(
                        f'<span class="stage-sep">/</span>'
                        f'<span class="badge badge-stage stage-{esc(sec_cls)}">{esc(sec_label)}</span>'
                    )
                scope_html = f'<div class="stage-scope">{render_inline(item["scope"])}</div>' if item["scope"] else ""
                stage_cell = f'<div class="stage-badges">{"".join(stage_badges)}</div>{scope_html}'
                changed_cell = render_prose(item["what_changed"]) if item["what_changed"] else '<span class="muted-cell">&mdash;</span>'
                blocker_cell = render_prose(item["blocker"]) if item["blocker"] else '<span class="muted-cell">&mdash;</span>'
                rows_html.append(
                    "<tr>"
                    f'<th scope="row" class="hallmark-name">{render_inline(item["hallmark"])}</th>'
                    f'<td class="hallmark-stage">{stage_cell}</td>'
                    f'<td class="hallmark-changed">{changed_cell}</td>'
                    f'<td class="hallmark-blocker">{blocker_cell}</td>'
                    "</tr>"
                )
            parts.append(
                '<div class="table-wrap scorecard-wrap"><table class="scorecard-table">'
                "<thead><tr><th>Hallmark</th><th>Stage</th><th>What Actually Changed</th><th>Exact Blocker / Falsifier</th></tr></thead>"
                f'<tbody>{"".join(rows_html)}</tbody>'
                "</table></div>"
            )
        if sc["conclusion"]:
            parts.append(
                '<aside class="callout-conclusion">'
                '<div class="callout-kicker">Architectural diagnosis</div>'
                f"{render_prose(sc['conclusion'])}"
                "</aside>"
            )
        parts.append(render_pill_links(sc["links"]))
        parts.append("</section>")
        sections_html.append("\n".join(p for p in parts if p))

    # 5. Main Open Questions
    oq = norm["open_questions"]
    if _v2_section_nonempty("open_questions", oq):
        add_toc("open-questions", "Open Questions")
        parts = [
            '<section class="section" id="open-questions">',
            f"<h2>{esc(oq['title'])}</h2>",
        ]
        if oq["summary"]:
            parts.append(render_prose(oq["summary"]))
        if oq["items"]:
            cards = []
            for idx, item in enumerate(oq["items"], start=1):
                prio = item["priority"]
                prio_cls = f"question-prio-{sanitize_dom_id(prio)}" if prio else "question-prio-open"
                prio_badge = (
                    f'<span class="badge badge-prio prio-{esc(sanitize_dom_id(prio))}">'
                    f'{esc(V2_PRIORITY_LABELS.get(prio, prio.replace("_", " ").capitalize()))}</span>'
                    if prio
                    else ""
                )
                cards.append(
                    f'<article class="question-card {prio_cls}">'
                    '<div class="card-head">'
                    f'<h3 class="card-title"><span class="q-num">Q{idx}</span> {render_inline(item["title"])}</h3>'
                    f'{prio_badge}'
                    "</div>"
                    + (render_prose(item["description"]) if item["description"] else "")
                    + render_pill_links(item["links"])
                    + "</article>"
                )
            parts.append(f'<div class="question-list">{"".join(cards)}</div>')
        parts.append(render_pill_links(oq["links"]))
        parts.append("</section>")
        sections_html.append("\n".join(p for p in parts if p))

    # 6. Technical Terms & Notation (optional glossary)
    gl = norm["glossary"]
    if _v2_section_nonempty("glossary", gl):
        add_toc("glossary", "Terms & Notation")
        parts = [
            '<section class="section" id="glossary">',
            f"<h2>{esc(gl['title'])}</h2>",
        ]
        if gl["summary"]:
            parts.append(render_prose(gl["summary"]))
        if gl["items"]:
            parts.append(
                '<div class="def-head-row">'
                f'<span class="def-count">{len(gl["items"])} terms</span>'
                + render_def_controls("glossary-defs")
                + "</div>"
                + render_def_list(gl["items"], "glossary-defs", "def-glossary")
            )
        parts.append(render_pill_links(gl["links"]))
        parts.append("</section>")
        sections_html.append("\n".join(p for p in parts if p))

    # 7. References & Detailed Artifacts
    refs = norm["references"]
    ref_groups = [
        ("Related dashboards", refs["related_dashboards"]),
        ("Papers, ledgers & notes", refs["documents"]),
        ("Key external literature", refs["external"]),
        ("References & artifacts", refs["general"]),
    ]
    nonempty_groups = [(heading, items) for heading, items in ref_groups if items]
    if nonempty_groups:
        add_toc("references", "References")
        parts = [
            '<section class="section" id="references">',
            "<h2>References &amp; Detailed Artifacts</h2>",
        ]
        show_subhead = len(nonempty_groups) > 1 or nonempty_groups[0][0] != "References & artifacts"
        for heading, items in nonempty_groups:
            if show_subhead:
                parts.append(f'<h3 class="subhead">{esc(heading)}</h3>')
            row_items = []
            for lnk in items:
                href = resolve_href(lnk["href"])
                k_pill = f' <span class="badge badge-kind">{esc(lnk["kind"])}</span>' if lnk["kind"] else ""
                desc_p = f'<div class="ref-desc">{render_inline(lnk["description"])}</div>' if lnk["description"] else ""
                row_items.append(
                    '<li>'
                    f'<div class="ref-row"><a href="{esc(href)}"><strong>{render_inline(lnk["label"])}</strong></a>{k_pill}</div>'
                    f"{desc_p}"
                    "</li>"
                )
            parts.append(f'<ul class="ref-list">{"".join(row_items)}</ul>')
        parts.append("</section>")
        sections_html.append("\n".join(parts))

    # Masthead & TOC
    title_html = render_inline_markdown(norm["title"], force_inline_math=True) if norm["title"] else "Research Briefing"
    plain_title = esc(norm["title"] or "Research Briefing")
    subtitle_html = (
        f'<p class="lead">{render_inline(norm["subtitle"])}</p>' if norm["subtitle"] else ""
    )
    updated_display = esc(norm["updated"] or format_updated(manifest, resolved_manifest))
    eyebrow_bits: list[str] = []
    if norm["status"]:
        st = norm["status"]
        eyebrow_bits.append(
            f'<span class="badge badge-status status-{esc(sanitize_dom_id(st))}">'
            f'{esc(V2_STATUS_LABELS.get(st, st.replace("_", " ").capitalize()))}</span>'
        )
    if norm["version"]:
        eyebrow_bits.append(f'<span class="meta-item">Version {esc(norm["version"])}</span>')
    eyebrow_bits.append(f'<span class="meta-item">Updated {updated_display}</span>')
    eyebrow_html = f'<div class="masthead-eyebrow">{"".join(eyebrow_bits)}</div>'

    toc_links_html = "".join(f'<li><a href="#{esc(sec_id)}">{esc(sec_label)}</a></li>' for sec_id, sec_label in toc_entries)
    toc_rail_html = (
        '<aside class="toc-rail" aria-label="Section navigation">'
        '<div class="toc-title">Contents</div>'
        f'<ul class="toc-list">{toc_links_html}</ul>'
        "</aside>"
        if toc_entries
        else ""
    )
    toc_mobile_html = (
        f'<nav class="toc-mobile" aria-label="Jump to section"><ul>{toc_links_html}</ul></nav>'
        if toc_entries
        else ""
    )

    page = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{plain_title}</title>",
        """
<style>
  :root {
    color-scheme: light;
    --bg: #f8fafc;
    --panel: #ffffff;
    --panel-alt: #f4f7fb;
    --text: #17212b;
    --muted: #4b5c6e;
    --line: #e2e8f0;
    --line-strong: #cbd5e1;
    --accent: #114b8b;
    --status-proved: #166534;
    --status-partial: #0f766e;
    --status-active: #0f766e;
    --status-theory-active: #0f766e;
    --status-open: #475569;
    --status-stalled: #b45309;
    --status-refuted: #b91c1c;
    --status-archived: #64748b;
    --status-closed: #64748b;
    --status-draft: #6d28d9;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 16px;
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .page-shell {
    width: 100%;
    max-width: none;
    margin: 0;
    padding: 28px clamp(14px, 2vw, 28px) 64px;
    display: grid;
    grid-template-columns: 210px minmax(0, 1fr);
    gap: 28px;
    align-items: start;
  }
  .toc-rail {
    position: sticky;
    top: 28px;
    padding-top: 8px;
    font-size: 0.9rem;
  }
  .toc-title {
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
    margin: 0 0 10px 10px;
  }
  .toc-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 4px;
    border-left: 1px solid var(--line);
  }
  .toc-list a {
    display: block;
    padding: 5px 10px;
    color: var(--muted);
    border-left: 2px solid transparent;
    margin-left: -1px;
    font-size: 0.88rem;
    line-height: 1.35;
  }
  .toc-list a:hover {
    color: var(--accent);
    border-left-color: var(--accent);
    text-decoration: none;
  }
  .toc-mobile { display: none; }
  .briefing {
    min-width: 0;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: clamp(24px, 3.5vw, 44px) clamp(20px, 4vw, 48px);
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
  }
  @media (max-width: 1039px) {
    .page-shell {
      grid-template-columns: minmax(0, 1fr);
      padding: 18px 14px 52px;
    }
    .toc-rail { display: none; }
    .toc-mobile {
      display: block;
      margin: 0 0 22px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--line);
    }
    .toc-mobile ul {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-wrap: wrap;
      gap: 6px 10px;
    }
    .toc-mobile a {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: #f8fafc;
      font-size: 0.84rem;
      color: var(--muted);
    }
    .toc-mobile a:hover {
      border-color: var(--accent);
      color: var(--accent);
      text-decoration: none;
    }
  }
  .masthead {
    border-bottom: 1px solid var(--line);
    padding-bottom: 22px;
    margin-bottom: 30px;
  }
  .masthead-eyebrow {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 14px;
    margin-bottom: 12px;
    font-size: 0.86rem;
    color: var(--muted);
  }
  .meta-item { white-space: nowrap; }
  h1, h2 {
    font-family: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Georgia, serif;
    letter-spacing: -0.01em;
    color: #0f172a;
  }
  h1 {
    margin: 0 0 12px;
    font-size: clamp(1.75rem, 3vw, 2.25rem);
    line-height: 1.18;
    font-weight: 700;
  }
  .lead {
    margin: 0;
    font-size: 1.08rem;
    line-height: 1.62;
    color: var(--muted);
  }
  .section {
    margin-top: 34px;
  }
  .section:first-of-type { margin-top: 0; }
  .section > h2 {
    margin: 0 0 14px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--line);
    font-size: 1.42rem;
    line-height: 1.25;
  }
  .subhead {
    margin: 20px 0 8px;
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
  }
  .prose {
    display: grid;
    gap: 11px;
    min-width: 0;
    font-size: 1.02rem;
    line-height: 1.7;
    color: var(--text);
  }
  .prose > * { margin: 0; min-width: 0; }
  .prose h3, .prose h4 {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 1.05rem;
    line-height: 1.3;
    margin-top: 0.55rem;
    color: #0f172a;
  }
  .prose ul, .prose ol { margin: 0.15rem 0 0.15rem 1.35rem; padding: 0; }
  .prose li { margin: 0.2rem 0; }
  .prose blockquote {
    margin: 0;
    padding: 0.55rem 0.9rem;
    border-left: 3px solid var(--line-strong);
    background: #f8fafc;
    color: var(--muted);
    border-radius: 0 8px 8px 0;
  }
  .prose code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.88em;
    padding: 0.08rem 0.3rem;
    border-radius: 4px;
    background: #eef3f8;
  }
  .prose pre {
    overflow: auto;
    padding: 0.8rem 1rem;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #fbfcfe;
    font-size: 0.9rem;
    line-height: 1.48;
  }
  .prose .table-wrap {
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    margin: 0.35rem 0;
  }
  .prose table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.93rem;
    font-variant-numeric: tabular-nums;
  }
  .prose th, .prose td {
    border: 1px solid var(--line);
    padding: 0.48rem 0.65rem;
    text-align: left;
    vertical-align: top;
    min-width: 6rem;
  }
  .prose th {
    background: #f1f5f9;
    font-weight: 650;
    color: #0f172a;
  }
  .prose tbody tr:nth-child(even) { background: #fbfcfe; }
  .def-head-row {
    margin-top: 14px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px 14px;
  }
  .def-head-row .subhead { margin: 0; }
  .def-count {
    font-weight: 500;
    font-size: 0.82rem;
    color: var(--muted);
    text-transform: none;
    letter-spacing: normal;
  }
  .def-controls {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .def-toggle-btn {
    border: 1px solid var(--line-strong);
    background: #f8fafc;
    color: var(--muted);
    border-radius: 6px;
    padding: 2px 9px;
    font-size: 0.78rem;
    font-weight: 600;
    cursor: pointer;
    line-height: 1.5;
  }
  .def-toggle-btn:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: #eff6ff;
  }
  .def-list {
    list-style: none;
    margin: 8px 0 0;
    padding: 0;
    display: block;
    border-top: 1px solid #edf2f7;
  }
  .def-list > li {
    margin: 0;
    padding: 0;
    border-bottom: 1px solid #edf2f7;
  }
  .def-item {
    width: 100%;
    min-width: 0;
    scroll-margin-top: 24px;
    border-radius: 6px;
    transition: background-color 0.4s ease, box-shadow 0.4s ease;
  }
  .def-item.def-flash {
    background: #fef9c3;
    box-shadow: 0 0 0 2px #facc15;
  }
  .def-summary {
    cursor: pointer;
    padding: 9px 10px;
    list-style-position: outside;
    margin-left: 14px;
    font-weight: 600;
    color: #0f172a;
    line-height: 1.45;
  }
  .def-item:hover > .def-summary { color: var(--accent); }
  .def-sym { font-weight: 400; color: var(--muted); }
  .def-body {
    padding: 2px 12px 12px 24px;
    min-width: 0;
    overflow-wrap: anywhere;
  }
  .prose a[href^="#def-"],
  .lead a[href^="#def-"],
  .card-title a[href^="#def-"],
  .stage-scope a[href^="#def-"],
  .hallmark-name a[href^="#def-"] {
    color: #0f3f77;
    text-decoration: none;
    border-bottom: 1px dotted #7da0c4;
  }
  .prose a[href^="#def-"]:hover,
  .lead a[href^="#def-"]:hover,
  .card-title a[href^="#def-"]:hover,
  .stage-scope a[href^="#def-"]:hover,
  .hallmark-name a[href^="#def-"]:hover {
    border-bottom: 1px solid var(--accent);
    background: #eff6ff;
    border-radius: 2px;
    text-decoration: none;
  }
  .callout-example {
    margin-top: 16px;
    padding: 14px 18px;
    border: 1px solid #dbeafe;
    border-left: 3px solid #3b82f6;
    border-radius: 10px;
    background: #f8fbff;
  }
  .callout-kicker {
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #1d4ed8;
    margin-bottom: 6px;
  }
  .result-list, .question-list {
    display: grid;
    gap: 14px;
    margin-top: 14px;
  }
  .results-table-block {
    margin-top: 18px;
  }
  .result-card, .question-card {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 15px 18px;
    background: #fcfdff;
    min-width: 0;
  }
  .result-card { border-left: 3px solid var(--status-open); }
  .result-status-proved { border-left-color: var(--status-proved); }
  .result-status-partial,
  .result-status-active,
  .result-status-theory_active { border-left-color: var(--status-partial); }
  .result-status-refuted { border-left-color: var(--status-refuted); }
  .question-card { border-left: 3px solid #d97706; }
  .question-prio-secondary { border-left-color: #4f46e5; }
  .question-prio-obstruction,
  .question-prio-ruled_out { border-left-color: #64748b; background: #fafbfc; }
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 8px 12px;
    margin-bottom: 6px;
  }
  .card-title {
    margin: 0;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 1.03rem;
    font-weight: 650;
    line-height: 1.38;
    color: #0f172a;
    min-width: 0;
    flex: 1;
  }
  .q-num {
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--accent);
    background: #eef4fc;
    border: 1px solid #d6e4f6;
    border-radius: 5px;
    padding: 0.05rem 0.36rem;
    margin-right: 4px;
    vertical-align: baseline;
  }
  .card-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    flex: none;
  }
  .badge {
    display: inline-block;
    font-size: 0.75rem;
    font-weight: 600;
    line-height: 1.25;
    padding: 0.16rem 0.5rem;
    border-radius: 999px;
    border: 1px solid var(--line-strong);
    background: #f8fafc;
    color: var(--muted);
    white-space: nowrap;
  }
  .badge-status.status-proved { color: #166534; background: #f0fdf4; border-color: #bbf7d0; }
  .badge-status.status-partial,
  .badge-status.status-active,
  .badge-status.status-theory-active { color: #0f766e; background: #f0fdfa; border-color: #99f6e4; }
  .badge-status.status-refuted { color: #991b1b; background: #fef2f2; border-color: #fecaca; }
  .badge-ver { color: #1e3a8a; background: #eff6ff; border-color: #bfdbfe; }
  .badge-prio { color: #92400e; background: #fffbeb; border-color: #fde68a; }
  .badge-prio.prio-secondary { color: #3730a3; background: #eef2ff; border-color: #c7d2fe; }
  .badge-prio.prio-obstruction,
  .badge-prio.prio-ruled-out { color: #475569; background: #f1f5f9; border-color: #cbd5e1; }
  .badge-kind { font-size: 0.72rem; padding: 0.1rem 0.42rem; }
  .stage-scale {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px 8px;
    margin: 12px 0 10px;
    padding: 8px 12px;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #f8fafc;
  }
  .stage-scale-label {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--muted);
    margin-right: 4px;
  }
  .badge-stage.stage-none { color: #475569; background: #f1f5f9; border-color: #cbd5e1; }
  .badge-stage.stage-wrapper { color: #92400e; background: #fffbeb; border-color: #fde68a; }
  .badge-stage.stage-scoped { color: #3730a3; background: #eef2ff; border-color: #c7d2fe; }
  .badge-stage.stage-unified { color: #0f766e; background: #f0fdfa; border-color: #99f6e4; }
  .badge-stage.stage-breakthrough { color: #166534; background: #f0fdf4; border-color: #bbf7d0; }
  .scorecard-wrap {
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    margin: 8px 0 0;
  }
  .scorecard-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.94rem;
    line-height: 1.55;
  }
  .scorecard-table thead th {
    border: 1px solid var(--line);
    padding: 0.55rem 0.75rem;
    background: #f1f5f9;
    font-weight: 650;
    color: #0f172a;
    text-align: left;
  }
  .scorecard-table tbody th,
  .scorecard-table tbody td {
    border: 1px solid var(--line);
    padding: 0.65rem 0.75rem;
    vertical-align: top;
    text-align: left;
  }
  .scorecard-table tbody tr:nth-child(even) { background: #fbfcfe; }
  .hallmark-name {
    min-width: 11.5rem;
    font-weight: 650;
    color: #0f172a;
  }
  .hallmark-stage {
    min-width: 9.5rem;
  }
  .stage-badges {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 4px;
  }
  .stage-sep {
    color: var(--muted);
    font-size: 0.85rem;
    font-weight: 600;
  }
  .stage-scope {
    margin-top: 6px;
    font-size: 0.83rem;
    line-height: 1.4;
    color: var(--muted);
  }
  .scorecard-table .prose {
    font-size: 0.94rem;
    line-height: 1.56;
    gap: 6px;
  }
  .callout-conclusion {
    margin-top: 14px;
    padding: 14px 18px;
    border: 1px solid #cce7e3;
    border-left: 3px solid #0f766e;
    border-radius: 10px;
    background: #f6fcfb;
  }
  .callout-conclusion .callout-kicker {
    color: #0f766e;
  }
  .pill-links {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 10px;
  }
  .ref-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.86rem;
    padding: 0.22rem 0.6rem;
    border-radius: 999px;
    background: #eef3f8;
    border: 1px solid #d6e0ea;
    color: var(--accent);
  }
  .link-kind { font-size: 0.76rem; color: var(--muted); }
  .activity-band {
    background: var(--panel-alt);
    border: 1px solid #dbe4f0;
    border-radius: 12px;
    padding: 20px 22px;
  }
  .activity-band > h2 { border-bottom-color: #dbe4f0; }
  .activity-eyebrow {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--accent);
    margin-bottom: 4px;
  }
  .activity-sub + .activity-sub { margin-top: 14px; }
  .ref-list {
    list-style: none;
    margin: 8px 0 0;
    padding: 0;
  }
  .ref-list li {
    padding: 9px 0;
    border-bottom: 1px solid #f1f5f9;
  }
  .ref-list li:last-child { border-bottom: 0; }
  .ref-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  .ref-desc {
    margin-top: 3px;
    font-size: 0.92rem;
    color: var(--muted);
    line-height: 1.5;
  }
  .masthead mjx-container:not([display="true"]),
  .lead mjx-container:not([display="true"]),
  .card-title mjx-container:not([display="true"]),
  .def-summary mjx-container:not([display="true"]),
  .scorecard-table mjx-container:not([display="true"]),
  .prose mjx-container:not([display="true"]),
  .ref-pill mjx-container:not([display="true"]),
  .ref-desc mjx-container:not([display="true"]),
  .ref-list mjx-container:not([display="true"]) {
    display: inline !important;
    vertical-align: baseline;
  }
  .markdown mjx-container[display="true"] {
    min-width: 0 !important;
    max-width: 100%;
    overflow-x: auto;
    overflow-y: hidden;
  }
</style>
        """,
        """
<script>
window.MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']] },
  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }
};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
        """,
        r"""
<script>
(function () {
  let flashTimer = null;
  function openAncestors(el) {
    let cur = el;
    while (cur) {
      if (cur.matches && cur.matches('details')) {
        cur.open = true;
      }
      cur = cur.parentElement;
    }
  }
  function flashTarget(target) {
    if (!(target.classList && target.classList.contains('def-item')) && !(target.id || '').startsWith('def-')) {
      return;
    }
    target.classList.remove('def-flash');
    void target.offsetWidth;
    target.classList.add('def-flash');
    if (flashTimer) clearTimeout(flashTimer);
    flashTimer = setTimeout(() => target.classList.remove('def-flash'), 1800);
  }
  function applyHash() {
    const h = location.hash || '';
    if (!h || h.length <= 1) return;
    let frag = h.slice(1);
    try { frag = decodeURIComponent(frag); } catch (e) {}
    const target = document.getElementById(frag);
    if (!target) return;
    openAncestors(target);
    const isDef = (target.classList && target.classList.contains('def-item')) || frag.startsWith('def-');
    try { target.scrollIntoView({ behavior: 'smooth', block: isDef ? 'center' : 'start' }); }
    catch (e) { target.scrollIntoView(); }
    if (isDef) flashTarget(target);
  }
  document.addEventListener('click', (e) => {
    const defBtn = e.target.closest && e.target.closest('[data-def-action]');
    if (defBtn) {
      const group = defBtn.closest('[data-def-group]');
      const groupId = group ? group.getAttribute('data-def-group') : '';
      const listEl = groupId ? document.getElementById(groupId) : null;
      if (listEl) {
        const expand = defBtn.getAttribute('data-def-action') === 'expand';
        listEl.querySelectorAll('details.def-item').forEach((d) => { d.open = expand; });
      }
      return;
    }
    const anchor = e.target.closest && e.target.closest('a[href^="#"]');
    if (!anchor) return;
    const href = anchor.getAttribute('href') || '';
    if (href.length <= 1) return;
    if (location.hash === href) {
      e.preventDefault();
      applyHash();
    }
  });
  document.addEventListener('DOMContentLoaded', applyHash);
  window.addEventListener('hashchange', applyHash);
})();
</script>
        """,
        "</head><body>",
        '<div class="page-shell">',
        toc_rail_html,
        '<article class="briefing">',
        toc_mobile_html,
        '<header class="masthead">',
        eyebrow_html,
        f"<h1>{title_html}</h1>",
        subtitle_html,
        render_audio_link(manifest),
        "</header>",
        *sections_html,
        "</article></div></body></html>",
    ]
    return clean_generated_html("\n".join(p for p in page if p))


def render_html(manifest: dict[str, Any], repo_root: Path | None = None, manifest_path: Path | None = None) -> str:
    if is_v2_manifest(manifest):
        return render_v2_html(manifest, repo_root=repo_root, manifest_path=manifest_path)
    title = esc(manifest.get("title", "Conjecture Dashboard"))
    description = str(manifest.get("description", manifest.get("subtitle", "")))
    updated = esc(format_updated(manifest, manifest_path))
    version = str(manifest.get("version", manifest.get("campaign_version", ""))).strip()
    nodes = manifest.get("nodes") or []
    repo_root = (repo_root or Path.cwd()).resolve()
    preview_cache: dict[Path, str] = {}
    index = index_nodes(nodes)

    body = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{title}</title>",
        """
<style>
  :root {
    color-scheme: light;
    --bg: #f6f8fb;
    --panel: #ffffff;
    --text: #17212b;
    --muted: #516173;
    --line: #d8e0ea;
    --accent: #114b8b;
    --status-open: #475569;
    --status-active: #0f766e;
    --status-stalled: #b45309;
    --status-proved: #166534;
    --status-refuted: #b91c1c;
    --status-draft: #6d28d9;
    --status-tool: #1d4ed8;
    --status-verification: #0f766e;
    --status-historical: #64748b;
    --status-closed: #334155;
    --kind-classification: #0f766e;
    --kind-problem: #b45309;
    --kind-route: #0f766e;
    --kind-reduction: #1d4ed8;
    --kind-conjecture: #6d28d9;
    --kind-counterexample: #b91c1c;
    --kind-lemma: #166534;
    --kind-tool: #374151;
    --kind-archive: #64748b;
    --kind-verification: #0f766e;
  }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: var(--bg);
    color: var(--text);
  }
  main {
    width: 100%;
    max-width: none;
    box-sizing: border-box;
    margin: 0;
    padding: 32px clamp(10px, 2vw, 28px) 56px;
  }
  .hero {
    background: linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 24px 26px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  }
  h1 {
    margin: 0 0 8px;
    font-size: 2rem;
    line-height: 1.1;
  }
  p {
    margin: 0 0 12px;
    color: var(--muted);
    line-height: 1.5;
  }
  .hero-description,
  .hero-subtitle {
    margin: 0 0 12px;
    color: var(--muted);
    line-height: 1.5;
  }
  .meta {
    font-size: 0.92rem;
  }
  .legend-grid {
    display: grid;
    gap: 14px;
    margin-top: 12px;
  }
  .leaf-summary {
    display: grid;
    gap: 8px;
    padding: 12px 14px;
    border: 1px solid var(--line);
    border-radius: 10px;
    background: #fdfefe;
  }
  .leaf-summary-title {
    font-size: 0.92rem;
    color: var(--text);
  }
  .leaf-summary-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    color: var(--muted);
    font-size: 0.82rem;
  }
  .legend-group {
    display: grid;
    gap: 8px;
  }
  .legend-title {
    font-size: 0.82rem;
    text-transform: uppercase;
    letter-spacing: 0;
    color: var(--muted);
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .how-to-read {
    margin-top: 14px;
    border: 1px solid var(--line);
    border-radius: 10px;
    background: #fdfefe;
    padding: 0 14px;
  }
  .how-to-read > summary {
    cursor: pointer;
    padding: 10px 0;
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--accent);
  }
  .how-to-read .table-wrap {
    width: 100%;
    overflow-x: auto;
    padding-bottom: 12px;
  }
  .how-to-read table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
  }
  .how-to-read th,
  .how-to-read td {
    border: 1px solid var(--line);
    padding: 0.4rem 0.6rem;
    text-align: left;
    vertical-align: top;
  }
  .how-to-read th {
    width: 12rem;
    background: #eef3f8;
    color: var(--text);
  }
  .tree {
    margin-top: 14px;
    display: grid;
    gap: 12px;
  }
  .briefing-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 14px;
    margin-top: 16px;
  }
  .briefing-card {
    min-width: 0;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 16px 18px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  }
  #proof-costs {
    margin-top: 14px;
  }
  #proof-costs th, #proof-costs td {
    min-width: 0;
  }
  #proof-costs td:not(:first-child) {
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
  .topic-index {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
    margin-top: 16px;
  }
  @media (max-width: 960px) {
    .topic-index { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @media (max-width: 640px) {
    .topic-index { grid-template-columns: minmax(0, 1fr); }
  }
  .topic-link {
    display: grid;
    gap: 6px;
    min-width: 0;
    padding: 14px 16px;
    border: 1px solid var(--line);
    border-radius: 10px;
    background: var(--panel);
    color: var(--accent);
    text-decoration: none;
    overflow-wrap: anywhere;
  }
  .topic-link span {
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.45;
  }
  .topic-link:hover strong { text-decoration: underline; }
  .reading-guide {
    margin-top: 16px;
    padding: 14px 18px;
    border: 1px solid var(--line);
    border-radius: 10px;
    background: var(--panel);
  }
  .reading-guide > summary {
    color: var(--accent);
    cursor: pointer;
    font-weight: 600;
  }
  .reading-guide[open] > summary {
    margin-bottom: 12px;
  }
  .guide-tip {
    color: var(--muted);
    font-size: 0.92rem;
  }
  .definition-topic {
    min-width: 0;
    padding: 10px 0;
    border-top: 1px solid var(--line);
  }
  .definition-topic > summary {
    color: var(--accent);
    cursor: pointer;
    font-weight: 600;
    overflow-wrap: anywhere;
  }
  .definition-topic[open] > summary {
    margin-bottom: 10px;
  }
  .briefing-goal {
    border-left: 5px solid var(--accent);
  }
  .briefing-progress {
    border-left: 5px solid var(--status-active);
  }
  .briefing-card h2 {
    margin: 0 0 10px;
    font-size: 1rem;
    line-height: 1.2;
  }
  .briefing-markdown {
    margin-top: 0;
  }
  .empty-section {
    color: var(--muted);
    font-style: italic;
  }
  @media (max-width: 760px) {
    .briefing-grid {
      grid-template-columns: 1fr;
    }
  }
  .critical-strip {
    margin-top: 16px;
  }
  .critical-strip > h2 {
    margin: 0 0 10px;
    font-size: 1rem;
    color: var(--text);
  }
  .critical-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 12px;
  }
  .critical-card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 14px 16px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
    display: grid;
    gap: 10px;
    align-content: start;
  }
  .critical-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    flex-wrap: wrap;
  }
  .critical-title {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    font-weight: 700;
  }
  .critical-front {
    color: var(--accent);
    text-decoration: none;
  }
  .critical-front:hover { text-decoration: underline; }
  .critical-chips {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .critical-target {
    margin: 0;
    font-size: 0.92rem;
    color: var(--text);
  }
  .critical-chain {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .chain-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 0.2rem 0.5rem;
    border-radius: 6px;
    border: 1px solid var(--line);
    background: #f8fafc;
    font-size: 0.82rem;
    color: var(--text);
    text-decoration: none;
  }
  a.chain-pill:hover {
    border-color: var(--accent);
    text-decoration: underline;
  }
  .chain-pill.status-proved {
    border-color: #bbf7d0;
    background: #f0fdf4;
  }
  .chain-pill.status-active {
    border-color: #99f6e4;
    background: #f0fdfa;
  }
  .chain-pill.status-refuted {
    border-color: #fecaca;
    background: #fef2f2;
  }
  .chain-pill.status-stalled {
    border-color: #fde68a;
    background: #fffbeb;
  }
  .chain-arrow {
    color: var(--muted);
    font-size: 0.85rem;
  }
  .hard-link-box {
    border: 1px solid #fed7aa;
    border-left: 4px solid var(--status-stalled);
    background: #fffaf3;
    border-radius: 8px;
    padding: 10px 12px;
    display: grid;
    gap: 6px;
  }
  .hard-link-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .hard-link-kicker {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: #9a3412;
    background: #ffedd5;
    padding: 0.14rem 0.45rem;
    border-radius: 4px;
  }
  .hard-link-node {
    font-weight: 600;
    color: var(--text);
    text-decoration: none;
    font-size: 0.92rem;
  }
  a.hard-link-node:hover { color: var(--accent); text-decoration: underline; }
  .hard-link-why {
    font-size: 0.88rem;
    color: var(--text);
    line-height: 1.45;
  }
  .attempts-died > summary {
    cursor: pointer;
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--muted);
  }
  .attempts-list {
    margin: 6px 0 0 1.1rem;
    padding: 0;
    display: grid;
    gap: 4px;
    font-size: 0.86rem;
  }
  .meta-panels {
    margin-top: 14px;
    display: grid;
    gap: 10px;
  }
  .meta-panel {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 0 16px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  }
  .meta-panel > summary {
    cursor: pointer;
    padding: 12px 0;
    font-weight: 700;
    color: var(--text);
  }
  .barrier-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 10px;
    padding-bottom: 14px;
  }
  .barrier-card {
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 10px 12px;
    background: #fbfcfe;
    display: grid;
    gap: 6px;
  }
  .barrier-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .milestones-panel .table-wrap {
    padding-bottom: 14px;
    overflow-x: auto;
  }
  .milestones-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
  }
  .milestones-table th,
  .milestones-table td {
    border: 1px solid var(--line);
    padding: 0.42rem 0.55rem;
    text-align: left;
    vertical-align: top;
  }
  .milestones-table th {
    background: #eef3f8;
  }
  .dash-toolbar {
    margin-top: 18px;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 10px 14px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  }
  .tab-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .tab-btn {
    border: 1px solid var(--line);
    background: #f8fafc;
    color: var(--text);
    border-radius: 8px;
    padding: 0.42rem 0.85rem;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
  }
  .tab-btn[aria-selected="true"] {
    background: var(--accent);
    border-color: var(--accent);
    color: #ffffff;
  }
  .toolbar-controls {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  .dash-search,
  .dash-filter {
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 0.38rem 0.65rem;
    font-size: 0.88rem;
    background: #ffffff;
    color: var(--text);
  }
  .dash-search {
    min-width: 13rem;
  }
  .btn-tool {
    border: 1px solid var(--line);
    background: #eef3f8;
    color: var(--accent);
    border-radius: 8px;
    padding: 0.36rem 0.65rem;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
  }
  .btn-tool:hover { background: #e2eaf3; }
  .match-count {
    font-size: 0.84rem;
    color: var(--muted);
  }
  .tab-panel[hidden] {
    display: none !important;
  }
  details.node {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 0 14px 12px;
    min-width: 0;
  }
  details.node.node-flash {
    box-shadow: 0 0 0 3px rgba(17, 75, 139, 0.28);
  }
  details.node.node-not-faithful {
    background: #fffafa;
  }
  details.node > summary {
    list-style: none;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    padding: 12px 0;
    cursor: pointer;
    font-weight: 600;
  }
  details.node > summary::-webkit-details-marker {
    display: none;
  }
  @media (max-width: 600px) {
    .node-label { flex-basis: 100% !important; }
  }
  .node-id {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.78rem;
    color: var(--accent);
    background: #eef3f8;
    border: 1px solid #d6e0ea;
    border-radius: 5px;
    padding: 0.12rem 0.38rem;
    font-weight: 600;
  }
  .node-label {
    flex: 1;
    min-width: 0;
  }
  .chip {
    flex: none;
    font-size: 0.75rem;
    letter-spacing: 0;
    border-radius: 999px;
    padding: 0.22rem 0.55rem;
    border: 1px solid currentColor;
    background: #f8fafc;
    white-space: nowrap;
  }
  .chip-status {
    color: var(--muted);
  }
  .chip-status.status-active {
    color: #ffffff;
    background: var(--status-active);
    border-color: var(--status-active);
    font-weight: 700;
  }
  .chip-status.status-proved {
    color: var(--status-proved);
    background: #f0fdf4;
    border-color: #86efac;
  }
  .chip-status.status-refuted {
    color: var(--status-refuted);
    background: #fef2f2;
    border-color: #fca5a5;
  }
  .chip-status.status-stalled {
    color: var(--status-stalled);
    background: #fffbeb;
    border-color: #fcd34d;
  }
  .chip-kind {
    color: var(--accent);
  }
  .chip-aims {
    color: #334155;
    background: #f1f5f9;
    border-color: #cbd5e1;
  }
  .chip-verification {
    color: #166534;
    background: #f0fdf4;
    border-color: #bbf7d0;
  }
  .chip-verification.verification-unverified {
    color: var(--muted);
    background: #f8fafc;
    border-color: #cbd5e1;
  }
  .chip-review {
    color: #1e3a8a;
    background: #eff6ff;
    border-color: #bfdbfe;
  }
  .chip-review.review-not-faithful {
    color: #ffffff;
    background: #b91c1c;
    border-color: #991b1b;
    font-weight: 700;
  }
  .chip-review.review-judgment {
    color: #92400e;
    background: #fffbeb;
    border-color: #f59e0b;
    border-style: dashed;
  }
  .chip-authority.authority-proved-barrier {
    color: #166534;
    background: #f0fdf4;
    border-color: #86efac;
  }
  .chip-authority.authority-working-judgment {
    color: #92400e;
    background: #fffbeb;
    border-color: #f59e0b;
    border-style: dashed;
  }
  .chip-cause {
    color: #991b1b;
    background: #fef2f2;
    border-color: #fecaca;
  }
  .chip-outcome {
    color: var(--accent);
    background: #eef3f8;
    border-color: #cbd5e1;
  }
  .chip-method {
    color: #7c2d12;
    background: #fff7ed;
    border-color: #fed7aa;
  }
  .chip-meta {
    color: var(--muted);
    background: #eef3f8;
    border-color: #d6e0ea;
  }
  .callout {
    border-radius: 8px;
    padding: 8px 12px;
    margin: 4px 0 8px;
    font-size: 0.9rem;
    line-height: 1.45;
  }
  .callout-taint {
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-left: 4px solid #b91c1c;
    color: #7f1d1d;
  }
  .callout-taint ul,
  .callout-correction ul {
    margin: 4px 0 0 1.2rem;
    padding: 0;
  }
  .callout-correction {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 4px solid #b45309;
    color: #78350f;
  }
  .corr-date {
    font-weight: 700;
    font-size: 0.82rem;
  }
  .postmortem,
  .dep-strip {
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px dashed var(--line);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    font-size: 0.88rem;
  }
  .dep-strip {
    display: grid;
    gap: 6px;
  }
  .dep-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .dep-kicker {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--muted);
  }
  .jump-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 0.16rem 0.5rem;
    border-radius: 999px;
    border: 1px solid #d6e0ea;
    background: #eef3f8;
    color: var(--accent);
    text-decoration: none;
    font-size: 0.84rem;
  }
  .jump-pill:hover { text-decoration: underline; }
  .jump-pill.pill-taint,
  .jump-pill.pill-status-refuted {
    background: #fef2f2;
    border-color: #fecaca;
    color: #991b1b;
  }
  .jump-pill.pill-missing {
    background: #fff7ed;
    border-color: #fed7aa;
    color: #9a3412;
  }
  .board-panel,
  .deps-panel,
  .graveyard-panel {
    margin-top: 14px;
    display: grid;
    gap: 14px;
  }
  .board-panel .table-wrap {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 10px;
    overflow-x: auto;
  }
  .board-matrix {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.9rem;
  }
  .board-matrix th,
  .board-matrix td {
    border: 1px solid var(--line);
    padding: 0.45rem 0.6rem;
    text-align: center;
  }
  .board-matrix th:first-child {
    text-align: left;
  }
  .board-matrix thead th {
    background: #eef3f8;
  }
  .board-total-row {
    background: #f8fafc;
    font-weight: 700;
  }
  .board-front-link {
    color: var(--accent);
    text-decoration: none;
  }
  .board-front-link:hover { text-decoration: underline; }
  .num-zero { color: #94a3b8; }
  .board-cell-btn {
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    color: var(--accent);
    font-weight: 700;
    border-radius: 6px;
    padding: 0.18rem 0.55rem;
    cursor: pointer;
  }
  .board-cell-btn.is-selected {
    background: var(--accent);
    border-color: var(--accent);
    color: #ffffff;
  }
  .board-drill-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.9rem;
    color: var(--muted);
  }
  .board-cards,
  .deps-grid,
  .grave-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 12px;
  }
  .board-card,
  .dep-card,
  .grave-card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 12px 14px;
    display: grid;
    gap: 8px;
    align-content: start;
  }
  .board-card-top,
  .dep-card-head,
  .grave-card-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .board-card-front {
    font-size: 0.78rem;
    color: var(--muted);
    font-weight: 600;
  }
  .board-card-title a,
  .dep-card-title a,
  .grave-card-title a {
    color: var(--text);
    text-decoration: none;
    font-weight: 600;
  }
  .board-card-title a:hover,
  .dep-card-title a:hover,
  .grave-card-title a:hover {
    color: var(--accent);
    text-decoration: underline;
  }
  .board-card-chips,
  .dep-card-chips,
  .grave-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .dep-cols {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }
  @media (max-width: 640px) {
    .dep-cols { grid-template-columns: 1fr; }
  }
  .dep-col {
    display: grid;
    gap: 6px;
    align-content: start;
  }
  .dep-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .dep-taint-note {
    font-size: 0.84rem;
    color: #991b1b;
    font-weight: 600;
  }
  .muted-none {
    font-size: 0.84rem;
    color: var(--muted);
  }
  .grave-filters {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }
  .cause-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .cause-pill {
    border: 1px solid var(--line);
    background: var(--panel);
    color: var(--text);
    border-radius: 999px;
    padding: 0.28rem 0.7rem;
    font-size: 0.84rem;
    cursor: pointer;
  }
  .cause-pill[aria-pressed="true"] {
    background: var(--accent);
    border-color: var(--accent);
    color: #ffffff;
    font-weight: 600;
  }
  .summary {
    margin-top: 2px;
  }
  .markdown {
    display: grid;
    gap: 8px;
    min-width: 0;
    margin-top: 2px;
    color: var(--text);
    line-height: 1.5;
  }
  .markdown > * {
    margin: 0;
    min-width: 0;
  }
  .markdown mjx-container[display="true"] {
    min-width: 0 !important;
    max-width: 100%;
    overflow-x: auto;
    overflow-y: hidden;
  }
  .markdown h1,
  .markdown h2,
  .markdown h3,
  .markdown h4,
  .markdown h5,
  .markdown h6 {
    line-height: 1.2;
    margin-top: 0.4rem;
  }
  .markdown ul,
  .markdown ol {
    margin: 0.25rem 0 0.25rem 1.25rem;
    padding: 0;
  }
  .markdown .table-wrap {
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    margin: 0.25rem 0;
  }
  .markdown table {
    width: 100%;
    min-width: 100%;
    table-layout: auto;
    border-collapse: collapse;
    font-size: 0.92rem;
  }
  .markdown th,
  .markdown td {
    min-width: 7.5rem;
    border: 1px solid var(--line);
    padding: 0.42rem 0.55rem;
    text-align: left;
    vertical-align: top;
    overflow-wrap: break-word;
    word-break: normal;
    hyphens: auto;
  }
  .markdown th {
    background: #eef3f8;
    font-weight: 700;
  }
  .markdown tbody tr:nth-child(even) {
    background: #fbfcfe;
  }
  .markdown blockquote {
    margin: 0;
    padding: 0.4rem 0.8rem;
    border-left: 3px solid var(--line);
    background: #fbfcfe;
    color: var(--muted);
  }
  .markdown pre,
  pre.plain-source {
    overflow: auto;
    padding: 0.75rem 0.9rem;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #fbfcfe;
    font-size: 0.92rem;
    line-height: 1.45;
  }
  .markdown code {
    padding: 0.05rem 0.25rem;
    border-radius: 4px;
    background: #eef3f8;
  }
  .markdown a {
    color: var(--accent);
  }
  .hero mjx-container:not([display="true"]),
  .briefing-card mjx-container:not([display="true"]),
  .node-label mjx-container:not([display="true"]),
  .summary-markdown mjx-container:not([display="true"]),
  .critical-inline mjx-container:not([display="true"]),
  .board-card-title mjx-container:not([display="true"]),
  .dep-card-title mjx-container:not([display="true"]),
  .grave-card-title mjx-container:not([display="true"]) {
    display: inline !important;
    vertical-align: baseline;
  }
  .hero-description mjx-container,
  .hero-description mjx-container[display="true"],
  .hero-subtitle mjx-container,
  .hero-subtitle mjx-container[display="true"] {
    display: inline-block !important;
    vertical-align: baseline;
    white-space: nowrap !important;
    width: auto !important;
    max-width: none !important;
    margin: 0 !important;
    text-align: inherit !important;
  }
  .children {
    min-width: 0;
    padding-left: 18px;
    border-left: 1px solid var(--line);
    display: grid;
    gap: 10px;
  }
  .links {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 10px 0 2px;
  }
  .link-details {
    margin: 10px 0 2px;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #fbfcfe;
  }
  .link-details > summary {
    cursor: pointer;
    padding: 0.42rem 0.65rem;
    color: var(--muted);
    font-size: 0.92rem;
    font-weight: 600;
    list-style-position: inside;
  }
  .link-details .links {
    margin: 0;
    padding: 0 0.65rem 0.65rem;
  }
  .link-count {
    color: var(--accent);
    font-weight: 700;
  }
  .link {
    box-sizing: border-box;
    max-width: 100%;
    overflow-wrap: anywhere;
    color: var(--accent);
    text-decoration: none;
    background: #eef3f8;
    border: 1px solid #d6e0ea;
    border-radius: 999px;
    padding: 0.25rem 0.55rem;
    font-size: 0.92rem;
  }
  .link:hover {
    text-decoration: underline;
  }
  details.node.status-open,
  .board-card.status-open,
  .dep-card.status-open { border-left: 4px dashed var(--status-open); }
  details.node.status-active,
  .board-card.status-active,
  .dep-card.status-active { border-left: 5px dashed var(--status-active); }
  details.node.status-stalled,
  .board-card.status-stalled,
  .dep-card.status-stalled { border-left: 4px dashed var(--status-stalled); }
  details.node.status-draft,
  .board-card.status-draft,
  .dep-card.status-draft { border-left: 4px dashed var(--status-draft); }
  details.node.status-proved,
  .board-card.status-proved,
  .dep-card.status-proved { border-left: 4px solid var(--status-proved); }
  details.node.status-refuted,
  .board-card.status-refuted,
  .dep-card.status-refuted,
  .grave-card.status-refuted { border-left: 4px solid var(--status-refuted); }
  details.node.status-tool,
  .board-card.status-tool,
  .dep-card.status-tool { border-left: 4px solid var(--status-tool); }
  details.node.status-verification,
  .board-card.status-verification,
  .dep-card.status-verification { border-left: 4px solid var(--status-verification); }
  details.node.status-historical,
  .board-card.status-historical,
  .dep-card.status-historical { border-left: 4px solid var(--status-historical); }
  details.node.status-closed,
  .board-card.status-closed,
  .dep-card.status-closed,
  .grave-card.status-closed { border-left: 4px solid var(--status-closed); }
  .summary-markdown {
    display: block;
    gap: 0;
    margin-bottom: 4px;
  }
</style>
        """,
        """
<script>
window.MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']] },
  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }
};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
        """,
        r"""
<script>
(function () {
  let boardFront = '';
  let boardBucket = '';
  let graveCause = '';

  function openActiveNodes() {
    document.querySelectorAll('details.node.status-active, details.node.status-current').forEach((node) => {
      node.open = true;
      let parent = node.parentElement;
      while (parent) {
        if (parent.matches && parent.matches('details.node')) {
          parent.open = true;
        }
        parent = parent.parentElement;
      }
    });
  }

  function forceInlineMath() {
    document.querySelectorAll('.hero mjx-container:not([display="true"]), .briefing-card mjx-container:not([display="true"]), .node-label mjx-container:not([display="true"]), .summary-markdown mjx-container:not([display="true"]), .critical-inline mjx-container:not([display="true"]), .board-card-title mjx-container:not([display="true"]), .dep-card-title mjx-container:not([display="true"]), .grave-card-title mjx-container:not([display="true"])').forEach((el) => {
      el.style.setProperty('display', 'inline', 'important');
      el.style.setProperty('vertical-align', 'baseline');
      el.style.setProperty('margin', '0', 'important');
      el.style.setProperty('text-align', 'inherit', 'important');
    });
  }

  function switchTab(name, updateHash) {
    const panel = document.getElementById('view-' + name);
    const targetName = panel ? name : 'tree';
    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.setAttribute('aria-selected', String(btn.dataset.tab === targetName));
    });
    document.querySelectorAll('.tab-panel').forEach((p) => {
      p.hidden = (p.id !== 'view-' + targetName);
    });
    const expBtn = document.getElementById('btn-expand-all');
    const colBtn = document.getElementById('btn-collapse-all');
    if (expBtn) expBtn.hidden = (targetName !== 'tree');
    if (colBtn) colBtn.hidden = (targetName !== 'tree');
    if (updateHash) {
      if (targetName === 'tree') {
        history.replaceState(null, '', location.pathname + location.search);
      } else {
        history.replaceState(null, '', '#tab=' + targetName);
      }
    }
    const activePanel = document.getElementById('view-' + targetName);
    forceInlineMath();
    if (activePanel && window.MathJax && window.MathJax.typesetPromise) {
      window.MathJax.typesetPromise([activePanel]).then(forceInlineMath).catch(() => {});
    }
  }

  function matchesCriteria(el, query, filterVal) {
    if (query) {
      const blob = el.dataset.search || '';
      if (blob.indexOf(query) === -1) return false;
    }
    if (filterVal) {
      const sep = filterVal.indexOf(':');
      const kind = sep >= 0 ? filterVal.slice(0, sep) : 'status';
      const val = sep >= 0 ? filterVal.slice(sep + 1) : filterVal;
      if (kind === 'status') {
        if (val === 'active') {
          if (el.dataset.status !== 'active' && el.dataset.status !== 'current') return false;
        } else if (el.dataset.status !== val) {
          return false;
        }
      } else if (kind === 'review') {
        if (el.dataset.review !== val) return false;
      } else if (kind === 'verification') {
        if (el.dataset.verification !== val) return false;
      }
    }
    return true;
  }

  function applyFilters() {
    const searchInput = document.getElementById('dash-search');
    const filterSelect = document.getElementById('dash-filter');
    const matchCount = document.getElementById('dash-match-count');
    const query = (searchInput ? searchInput.value : '').trim().toLowerCase();
    const filterVal = filterSelect ? filterSelect.value : '';
    const filtering = Boolean(query || filterVal);
    let directMatches = 0;

    function visitNode(nodeEl) {
      const selfOk = matchesCriteria(nodeEl, query, filterVal);
      if (selfOk) directMatches += 1;
      const childWrap = Array.from(nodeEl.children).find((c) => c.classList && c.classList.contains('children'));
      let childOk = false;
      if (childWrap) {
        Array.from(childWrap.children).forEach((ch) => {
          if (ch.matches && ch.matches('details.node')) {
            if (visitNode(ch)) childOk = true;
          }
        });
      }
      const visible = selfOk || childOk;
      nodeEl.hidden = filtering ? !visible : false;
      if (filtering && childOk) nodeEl.open = true;
      return visible;
    }

    const tree = document.getElementById('view-tree');
    if (tree) {
      Array.from(tree.children).forEach((el) => {
        if (el.matches && el.matches('details.node')) visitNode(el);
      });
    }
    if (matchCount) {
      matchCount.textContent = filtering ? (directMatches + ' matching node' + (directMatches === 1 ? '' : 's')) : '';
    }

    let boardShown = 0;
    document.querySelectorAll('#board-cards .board-card').forEach((card) => {
      const okFront = !boardFront || card.dataset.front === boardFront;
      const okBucket = !boardBucket || card.dataset.bucket === boardBucket;
      const okQuery = matchesCriteria(card, query, filterVal);
      const vis = okFront && okBucket && okQuery;
      card.hidden = !vis;
      if (vis) boardShown += 1;
    });
    const boardLabel = document.getElementById('board-filter-label');
    const boardReset = document.getElementById('board-reset');
    if (boardLabel) {
      boardLabel.textContent = (boardFront || boardBucket)
        ? ('Filtered selection: ' + boardShown + ' item' + (boardShown === 1 ? '' : 's'))
        : ('Showing ' + boardShown + ' leaf item' + (boardShown === 1 ? '' : 's'));
    }
    if (boardReset) boardReset.hidden = !(boardFront || boardBucket);

    document.querySelectorAll('#view-deps .dep-card').forEach((card) => {
      card.hidden = !matchesCriteria(card, query, filterVal);
    });

    const graveSelect = document.getElementById('grave-front-filter');
    const graveFront = graveSelect ? graveSelect.value : '';
    document.querySelectorAll('#grave-grid .grave-card').forEach((card) => {
      const okCause = !graveCause || card.dataset.graveCause === graveCause;
      const okFront = !graveFront || card.dataset.front === graveFront;
      const okQuery = matchesCriteria(card, query, filterVal);
      card.hidden = !(okCause && okFront && okQuery);
    });
  }

  function jumpToNode(domId) {
    if (!domId) return;
    const target = document.getElementById(domId);
    if (!target) return;
    switchTab('tree', false);
    const searchInput = document.getElementById('dash-search');
    const filterSelect = document.getElementById('dash-filter');
    if (target.hidden) {
      if (searchInput) searchInput.value = '';
      if (filterSelect) filterSelect.value = '';
      applyFilters();
    }
    target.hidden = false;
    target.open = true;
    let parent = target.parentElement;
    while (parent) {
      if (parent.matches && parent.matches('details.node')) {
        parent.hidden = false;
        parent.open = true;
      }
      parent = parent.parentElement;
    }
    history.replaceState(null, '', '#' + domId);
    try {
      target.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } catch (e) {
      target.scrollIntoView();
    }
    target.classList.add('node-flash');
    setTimeout(() => target.classList.remove('node-flash'), 1800);
  }

  function openAncestors(el) {
    let cur = el;
    while (cur) {
      if (cur.matches && cur.matches('details')) {
        cur.hidden = false;
        cur.open = true;
      }
      cur = cur.parentElement;
    }
  }

  function jumpToTarget(rawFrag) {
    if (!rawFrag) return;
    let frag = rawFrag;
    try {
      frag = decodeURIComponent(rawFrag);
    } catch (e) {}
    if (frag.startsWith('node-') && document.getElementById(frag)) {
      jumpToNode(frag);
      return;
    }
    const direct = document.getElementById(frag);
    if (direct) {
      if (direct.closest && direct.closest('#view-tree')) {
        switchTab('tree', false);
      }
      openAncestors(direct);
      try {
        direct.scrollIntoView({ behavior: 'smooth', block: 'center' });
      } catch (e) {
        direct.scrollIntoView();
      }
      return;
    }
    const nodeId = 'node-' + frag;
    if (document.getElementById(nodeId)) {
      jumpToNode(nodeId);
    }
  }

  function applyHash() {
    const h = location.hash || '';
    if (h.startsWith('#tab=')) {
      switchTab(h.slice(5), false);
    } else if (h.startsWith('#') && h.length > 1) {
      jumpToTarget(h.slice(1));
    }
  }

  function init() {
    openActiveNodes();
    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab, true));
    });
    const searchInput = document.getElementById('dash-search');
    const filterSelect = document.getElementById('dash-filter');
    if (searchInput) searchInput.addEventListener('input', applyFilters);
    if (filterSelect) filterSelect.addEventListener('change', applyFilters);

    const expBtn = document.getElementById('btn-expand-all');
    const colBtn = document.getElementById('btn-collapse-all');
    if (expBtn) {
      expBtn.addEventListener('click', () => {
        document.querySelectorAll('#view-tree details.node').forEach((n) => { n.open = true; });
      });
    }
    if (colBtn) {
      colBtn.addEventListener('click', () => {
        document.querySelectorAll('#view-tree details.node').forEach((n) => { n.open = false; });
      });
    }

    document.querySelectorAll('.board-cell-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const nf = btn.dataset.boardFront || '';
        const nb = btn.dataset.boardStatus || '';
        if (boardFront === nf && boardBucket === nb && (nf || nb)) {
          boardFront = '';
          boardBucket = '';
        } else {
          boardFront = nf;
          boardBucket = nb;
        }
        document.querySelectorAll('.board-cell-btn').forEach((b) => {
          const same = (b.dataset.boardFront || '') === boardFront && (b.dataset.boardStatus || '') === boardBucket && (boardFront || boardBucket);
          b.classList.toggle('is-selected', same);
        });
        applyFilters();
      });
    });
    const boardReset = document.getElementById('board-reset');
    if (boardReset) {
      boardReset.addEventListener('click', () => {
        boardFront = '';
        boardBucket = '';
        document.querySelectorAll('.board-cell-btn').forEach((b) => b.classList.remove('is-selected'));
        applyFilters();
      });
    }

    document.querySelectorAll('.cause-pill').forEach((pill) => {
      pill.addEventListener('click', () => {
        graveCause = pill.dataset.graveCause || '';
        document.querySelectorAll('.cause-pill').forEach((p) => {
          p.setAttribute('aria-pressed', String(p === pill));
        });
        applyFilters();
      });
    });
    const graveSelect = document.getElementById('grave-front-filter');
    if (graveSelect) graveSelect.addEventListener('change', applyFilters);

    document.addEventListener('click', (e) => {
      const trigger = e.target.closest && e.target.closest('[data-jump-node]');
      if (trigger) {
        e.preventDefault();
        jumpToNode(trigger.getAttribute('data-jump-node'));
        return;
      }
      const anchor = e.target.closest && e.target.closest('a[href^="#"]');
      if (!anchor) return;
      const href = anchor.getAttribute('href') || '';
      if (href.length <= 1 || href.startsWith('#tab=')) return;
      if (location.hash === href) {
        jumpToTarget(href.slice(1));
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
      const active = document.activeElement;
      if (active && (['INPUT', 'TEXTAREA', 'SELECT'].includes(active.tagName) || active.isContentEditable)) return;
      if (searchInput) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
    });

    applyHash();
  }

  document.addEventListener('DOMContentLoaded', init);
  window.addEventListener('hashchange', applyHash);
  window.addEventListener('load', () => {
    openActiveNodes();
    forceInlineMath();
  });
  if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
    window.MathJax.startup.promise.then(() => {
      openActiveNodes();
      forceInlineMath();
    });
  }
})();
</script>
        """,
        "</head><body><main>",
        '<section class="hero">',
        f"<h1>{title}</h1>",
    ]
    if description:
        body.append(f'<div class="hero-description">{render_inline_markdown(description, force_inline_math=True)}</div>')
    meta_parts = []
    if version:
        meta_parts.append(f"Dashboard version {esc(version)}")
    if updated:
        meta_parts.append(f"rendered {updated}")
    if meta_parts:
        body.append(f'<p class="meta">{"; ".join(meta_parts)}</p>')
    audio_link = render_audio_link(manifest)
    if audio_link:
        body.append(audio_link)
    body.append('<div class="legend-grid">')
    body.append(render_leaf_summary(nodes))
    body.append(render_legend())
    body.append("</div>")
    body.append(render_how_to_read())
    body.append("</section>")
    nav_html = render_navigation(manifest, repo_root, preview_cache)
    if nav_html:
        body.append(nav_html)
    body.append(render_top_sections(manifest))
    proof_costs_html = render_proof_costs(manifest)
    if proof_costs_html:
        body.append(proof_costs_html)
    reading_guide_html = render_reading_guide(manifest)
    if reading_guide_html:
        body.append(reading_guide_html)
    crit_html = render_critical_paths(index, repo_root, preview_cache)
    if crit_html:
        body.append(crit_html)
    meta_html = render_barriers_and_milestones(manifest, index, repo_root, preview_cache)
    if meta_html:
        body.append(meta_html)
    body.append(render_toolbar(index))
    body.append('<section id="view-tree" class="tab-panel tree" role="tabpanel" aria-labelledby="tab-tree" aria-label="Campaign tree">')
    for node in nodes:
        if isinstance(node, dict):
            body.append(render_node(node, repo_root, preview_cache, index=index))
    body.append("</section>")
    body.append(render_board_view(nodes, index))
    deps_html = render_deps_view(index)
    if deps_html:
        body.append(deps_html)
    grave_html = render_graveyard_view(index, repo_root, preview_cache)
    if grave_html:
        body.append(grave_html)
    body.append("</main></body></html>")
    return clean_generated_html("\n".join(body))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render a conjecture dashboard from a JSON manifest.")
    parser.add_argument("--check", action="store_true", help="Validate the manifest without rendering or editing files.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors when running --check.")
    parser.add_argument("--bump-version", action="store_true", help="Increment the manifest integer version before rendering.")
    parser.add_argument(
        "--touch",
        action="append",
        default=[],
        help="Set updated_version on every node with this exact label or id; may be repeated.",
    )
    parser.add_argument("manifest", nargs="?", default="dashboard.json", help="Path to the JSON dashboard manifest.")
    parser.add_argument("output", nargs="?", default="dashboard.html", help="Output HTML file.")
    args = parser.parse_args(argv)

    manifest_path = Path(args.manifest)
    output_path = Path(args.output)
    try:
        manifest = load_manifest(manifest_path)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    resolved_manifest = manifest_path.resolve()
    manifest_dir = resolved_manifest.parent
    cwd = Path.cwd().resolve()
    try:
        manifest_dir.relative_to(cwd)
        repo_root = cwd
    except ValueError:
        repo_root = manifest_dir

    if args.check:
        lint = lint_manifest(manifest, repo_root=repo_root, manifest_dir=manifest_dir)
        for msg in lint["warnings"]:
            print(f"warning: {msg}", file=sys.stderr)
        for msg in lint["errors"]:
            print(f"error: {msg}", file=sys.stderr)
        if lint["errors"] or (args.strict and lint["warnings"]):
            return 1
        if is_v2_manifest(manifest):
            print(f"ok: v2 dashboard checked ({len(lint['warnings'])} warning(s))")
        else:
            node_count = len(index_nodes(manifest.get("nodes") or [])["entries"])
            print(f"ok: {node_count} nodes checked ({len(lint['warnings'])} warning(s))")
        return 0

    changed = False
    if args.bump_version:
        raw_version = manifest.get("version", manifest.get("campaign_version", 0))
        try:
            next_version = int(raw_version) + 1
        except (TypeError, ValueError):
            next_version = 1
        manifest["version"] = next_version
        changed = True
    if args.touch:
        if is_v2_manifest(manifest):
            print("note: --touch applies to legacy node-tree manifests and was skipped for v2", file=sys.stderr)
        else:
            version = manifest.get("version", manifest.get("campaign_version", ""))
            touch_targets = {t for t in args.touch if t}

            def touch_nodes(nodes: Any) -> None:
                nonlocal changed
                for node in nodes or []:
                    if not isinstance(node, dict):
                        continue
                    node_id = str(node.get("id") or "").strip()
                    if str(node.get("label", "")) in touch_targets or (node_id and node_id in touch_targets):
                        node["updated_version"] = version
                        node.pop("updated", None)
                        node.pop("last_updated", None)
                        changed = True
                    touch_nodes(node.get("children") or [])

            touch_nodes(manifest.get("nodes") or [])

    lint = lint_manifest(manifest, repo_root=repo_root, manifest_dir=manifest_dir)
    for msg in lint["warnings"]:
        print(f"warning: {msg}", file=sys.stderr)
    for msg in lint["errors"]:
        print(f"error: {msg}", file=sys.stderr)

    if changed:
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    output_path.write_text(render_html(manifest, repo_root=repo_root, manifest_path=manifest_path), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
