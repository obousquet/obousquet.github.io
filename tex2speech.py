#!/usr/bin/env python3
"""
Convert a LaTeX math paper to a spoken-English text file suitable for TTS.

Usage:
    python3 tex2speech.py main.tex main_spoken.txt

Uses the Mistral chat API to convert each section's LaTeX (including math
notation) into natural spoken English. Reads MISTRAL_API_KEY from the
environment or ~/.bashrc.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

_local_site = Path.home() / ".local/lib/python3.11/site-packages"
if str(_local_site) not in sys.path:
    sys.path.insert(0, str(_local_site))

SYSTEM_PROMPT = """\
You are converting a mathematical research paper from LaTeX into natural spoken \
English for text-to-speech narration. Follow these rules exactly:

1. Output ONLY the spoken text — no LaTeX commands, no markdown, no commentary.
2. Render inline and display math as spoken English. Examples:
   - $\\mathbb{Z}_p$  →  Z sub p
   - $f\\colon X\\to Y$  →  f from X to Y
   - $H^n(G,M)$  →  H to the n of G comma M
   - $\\lim_{\\leftarrow}$  →  inverse limit
   - $\\hat{A}$  →  A hat
   - $\\mathcal{F}$  →  script F
   - $\\otimes$  →  tensor product
   - $\\bigoplus$  →  direct sum
   - $x\\in X$  →  x in X
   - $x\\ne y$  →  x not equal to y
   - $U\\cap V=\\emptyset$  →  U intersect V equals the empty set
   - $\\beta\\N$  →  beta N
   - $\\forall$  →  for all
   - $\\exists$  →  there exists
   - $\\Rightarrow$  →  implies
   - $\\leq$  →  less than or equal to
   - $x_1,\\dots,x_n$  →  x 1 through x n
   - $\\cite{...}$  →  (omit entirely)
3. Convert theorem environments: say "Theorem." or "Definition." or "Lemma." \
etc., then the content.
4. Skip tikz/tikzcd diagram code entirely; replace with a brief description \
like "See diagram." if it's referenced.
5. Convert section headings to natural introductions: e.g. \
"\\section{Profinite Sets}" → "Section: Profinite Sets."
6. Convert itemize/enumerate to flowing prose with "First, ...", "Second, ...", \
or "One, ...", "Two, ...", etc. as appropriate.
7. Remove: \\label, \\ref, \\cref, \\pageref, footnotes, and all other LaTeX \
macros that carry no spoken content.
8. Keep all mathematical ideas — do not skip theorems, proofs, or examples.
9. Write naturally flowing sentences. Do not add any introductory or closing \
meta-commentary like "Here is the text" or "End of section."
"""


def load_api_key() -> str:
    import os
    key = os.getenv("MISTRAL_API_KEY")
    if key:
        return key
    bashrc = Path.home() / ".bashrc"
    if bashrc.exists():
        match = re.search(
            r'export\s+MISTRAL_API_KEY=["\']?([^"\'\s]+)["\']?',
            bashrc.read_text()
        )
        if match:
            return match.group(1)
    print("Error: MISTRAL_API_KEY not found in environment or ~/.bashrc", file=sys.stderr)
    sys.exit(1)


def strip_preamble(tex: str) -> str:
    r"""Remove everything before \begin{document} and the \end{document} tag."""
    match = re.search(r'\\begin\{document\}', tex)
    if match:
        tex = tex[match.end():]
    tex = re.sub(r'\\end\{document\}.*', '', tex, flags=re.DOTALL)
    return tex.strip()


def split_into_sections(tex: str) -> list[tuple[str, str]]:
    """
    Split at top-level \\section and \\subsection boundaries.
    Returns list of (heading, content) pairs. The first element is the
    front-matter before any section.
    """
    pattern = re.compile(r'(\\(?:sub)*section\*?\{[^}]*\})', re.MULTILINE)
    parts = pattern.split(tex)

    sections: list[tuple[str, str]] = []
    # parts alternates: text, heading, text, heading, text, ...
    sections.append(("(front matter)", parts[0]))
    i = 1
    while i < len(parts) - 1:
        heading = parts[i]
        content = parts[i + 1]
        sections.append((heading, content))
        i += 2

    return [(h, c) for h, c in sections if c.strip()]


def create_client() -> Mistral:
    from mistralai.client import Mistral

    return Mistral(api_key=load_api_key())


def convert_section(
    client: Mistral, heading: str, content: str, index: int, total: int,
    *, prompt: str = SYSTEM_PROMPT,
) -> str:
    """Send one section to Mistral chat and return the spoken-English text."""
    chunk = f"{heading}\n{content}" if heading != "(front matter)" else content
    # Trim very long sections by splitting further if needed
    lines = chunk.splitlines()
    MAX_LINES = 300
    if len(lines) > MAX_LINES:
        # Process in sub-chunks of MAX_LINES lines
        results = []
        for start in range(0, len(lines), MAX_LINES):
            sub = "\n".join(lines[start: start + MAX_LINES])
            results.append(_call_api(client, sub, prompt))
        return "\n\n".join(results)
    return _call_api(client, chunk, prompt)


def _call_api(client: Mistral, source: str, prompt: str) -> str:
    import time
    for attempt in range(3):
        try:
            response = client.chat.complete(
                model="mistral-medium-latest",
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": source},
                ],
                temperature=0.2,
                timeout_ms=120_000,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            if attempt == 2:
                raise
            wait = 10 * (attempt + 1)
            print(f"\n    Attempt {attempt + 1} failed ({e.__class__.__name__}), retrying in {wait}s ...", flush=True)
            time.sleep(wait)


def main():
    import json

    if len(sys.argv) < 3:
        print(f"Usage: python3 {sys.argv[0]} input.tex output.txt")
        sys.exit(1)

    tex_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    cache_path = out_path.with_suffix(".cache.json")

    client = create_client()

    print(f"Reading {tex_path} ...")
    raw = tex_path.read_text(encoding="utf-8")
    body = strip_preamble(raw)
    sections = split_into_sections(body)
    print(f"  {len(sections)} sections found")

    # Load cached results from a previous interrupted run
    cache: dict[str, str] = {}
    if cache_path.exists():
        cache = json.loads(cache_path.read_text())
        print(f"  Resuming: {len(cache)} sections already done")

    spoken_parts: list[str] = []
    for i, (heading, content) in enumerate(sections, 1):
        label = heading.strip() if heading != "(front matter)" else "(front matter)"
        key = f"{i}:{label[:80]}"
        if key in cache:
            print(f"  Skipping {i}/{len(sections)}: {label[:60]} (cached)")
            spoken_parts.append(cache[key])
            continue
        print(f"  Converting {i}/{len(sections)}: {label[:60]} ...", end=" ", flush=True)
        spoken = convert_section(client, heading, content, i, len(sections))
        spoken_parts.append(spoken)
        cache[key] = spoken
        cache_path.write_text(json.dumps(cache, ensure_ascii=False))
        print("ok")

    full_text = "\n\n".join(spoken_parts)
    out_path.write_text(full_text, encoding="utf-8")
    cache_path.unlink(missing_ok=True)
    word_count = len(full_text.split())
    print(f"Done: {out_path}  ({word_count} words, ~{word_count // 150} min of audio)")


if __name__ == "__main__":
    main()
