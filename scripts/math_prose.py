#!/usr/bin/env python3
"""Compare English mathematical prose and locate passages for editorial review.

Use plain text or PDFs. No authorship inference or automatic acceptance threshold.
"""
import argparse
import json
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
import unicodedata

WORD = re.compile(r"[A-Za-z]{2,}|\b[aAI]\b")
LABEL = re.compile(r"\b(?:theorem|lemma|proposition|corollary|definition|section|appendix|figure|table)s?\b", re.I)
PUFF = re.compile(r"\b(?:delves?|pivotal|realm|landscape|tapestry|intricate|nuanced|seamless|underscores?|robust framework|opens? (?:new )?avenues)\b", re.I)
END = re.compile(r"""[.!?]+[”’"')\]]*(?=\s|$)""")
REVIEW = [
    (PUFF, "Replace praise or metaphor with a checkable statement."),
    (re.compile(r"\b(?:the (?:key|main|crucial) (?:point|idea|insight|ingredient)|the proof has \w+ ingredients|proof roadmap|dependency map)\b", re.I),
     "Does the next clause explain why the step works? Cut duplicate previews."),
    (re.compile(r"\b(?:it (?:is|should be) (?:clear|obvious|straightforward)|immediately follows|routine (?:check|calculation)|details are left)\b", re.I),
     "Supply the missing inference if the reader cannot reconstruct it."),
    (re.compile(r"\b(?:we (?:do not|make no) claim|no novelty|for the avoidance of doubt|purely for completeness)\b", re.I),
     "Keep real scope limits and attribution. Remove defensive padding."),
]


# Lexical matches are prompts to read the passage, never verdicts.
JARGON = {
    "check_established_meaning": re.compile(
        r"\b(?:pric(?:e[ds]?|ing)|mark(?:s|ed|ing)?|shores?|charg(?:e[ds]?|ing)|"
        r"repair(?:s|ed|ing)?|pay(?:s|ing|ments?)?|paid|retain(?:s|ed|ing)?|"
        r"descents?|choices?|boundar(?:y|ies))\b", re.I),
    "check_local_label": re.compile(
        r"\b(?:record(?:s|ed|ing)?|profiles?|observations?|witness(?:es|ed|ing)?|"
        r"descriptions?|costs?|decisions?|answers?|reconstructions?)\b", re.I),
}


def jargon_contexts(text, radius=85):
    for group, pattern in JARGON.items():
        for m in pattern.finditer(text):
            start, end = m.span()
            yield dict(check=group, term=m[0], offset=start,
                       context=text[max(0, start-radius):end+radius])


def normalize(text):
    text = unicodedata.normalize("NFC", text).replace("\x02", "").replace("\xad", "")
    for lig, letters in zip("ﬀﬁﬂﬃﬄ", ("ff", "fi", "fl", "ffi", "ffl")):
        text = text.replace(lig, letters)
    text = re.sub(r"([a-z])-\s*\n\s*([a-z])", r"\1\2", text)
    return " ".join(text.split())


def sentences(text):
    for m in END.finditer(text):
        if re.search(r"\b(?:e\.g|i\.e|etc|Fig|Eq|Dr|Prof|vs|cf)\.$", text[max(0, m.start()-8):m.end()], re.I):
            continue
        yield m.end()


def measure(raw, limit=None, terms=(), jargon=False):
    text = normalize(raw)
    if limit is not None:
        for i, word in enumerate(WORD.finditer(text), 1):
            if i > limit:
                text = text[:word.start()].rstrip()
                break
    words = [w.lower() for w in WORD.findall(text)]
    lengths, leads, seen = [], [], set()
    start = 0
    for end in sentences(text):
        sentence = text[start:end].strip()
        start = end
        tokens = WORD.findall(sentence)
        if len(tokens) < 5:
            continue
        lengths.append(len(tokens))
        if len(tokens) >= 40 and len(re.findall(r"[,;]|\b(?:and|while|whereas|moreover)\b", sentence, re.I)) >= 5:
            leads.append(("Check for multiple claims. Give the main result its own sentence.", sentence))
        if len(tokens) >= 15 and len(LABEL.findall(sentence)) >= 3:
            leads.append(("Explain the relationship before listing references.", sentence))
        for pattern, hint in REVIEW:
            if pattern.search(sentence):
                leads.append((hint, sentence))
        if len(tokens) >= 10:
            key = tuple(w.lower() for w in tokens[:6])
            if key in seen:
                leads.append(("Repeated opening. Check for redundant statements or useful parallelism.", sentence))
            seen.add(key)
    stats = dict(words=len(words), sentences=len(lengths),
                 median_length=median(lengths) if lengths else None,
                 long_sentences=sum(n >= 30 for n in lengths),
                 questions=text.count("?"), labels=len(LABEL.findall(text)),
                 we=words.count("we"), puff_terms=len(PUFF.findall(text)))
    if jargon:
        stats["jargon_review"] = list(jargon_contexts(text))
    if terms:
        stats["terms"] = {term: words.count(term.lower()) for term in terms}
    return stats, leads


# These patterns select passages to inspect. Only a reader can decide whether
# a term is standard, an explanation is missing, or a proof is complete.
MOVE = re.compile(
    r"\b(?:mark|charge|pay|repair|retain|discard|assign|remove|fix|take|"
    r"choose|put|write|apply|set|define|let|combine|sum|bound|replace)\b", re.I)
LANDMARK = re.compile(
    r"^(?i:lemma|definition|proposition|example)\s+(?:\d+(?:\.\d+)*|[A-Z])\b")


def audit(raw, count=3, first_line=1, first_page=1):
    """Return a bounded selection of reading samples per check."""
    lines = []
    page, number = first_page, first_line
    for part in re.split(r"(\n|\f)", raw):
        if part == "\f":
            page += 1
        elif part == "\n":
            number += 1
        elif part.strip():
            lines.append((page, number, normalize(part)))
    candidates = {"terminology": [], "instructions": [], "transition": []}
    # Work in short overlapping windows so a line wrap cannot hide a cluster.
    # Limit each window by characters as well as lines for unwrapped paragraphs.
    for i, (page, number, line) in enumerate(lines):
        if LANDMARK.match(line):
            before = " ".join(x[2] for x in lines[max(0, i-4):i])[-280:]
            candidates["transition"].append((0, i, 0, before + " | " + line[:200], []))
        nearby = " ".join(x[2] for x in lines[i:i+7] if x[0] == page)
        # A long line may contain many unrelated passages.
        for start in range(0, len(line), 240):
            if start and not nearby[start-1].isspace():
                start = nearby.find(" ", start, start+240)
                if start < 0:
                    continue
                start += 1
            passage = nearby[start:start+480]
            hits = sorted((m.start(), m[0].lower()) for pat in JARGON.values()
                          for m in pat.finditer(passage))
            distinct = sorted({term for _, term in hits})
            if len(hits) >= 3 and len(distinct) >= 2 and hits[0][0] + start < len(line):
                candidates["terminology"].append(
                    (len(distinct), i, start, passage, distinct))
            imperatives = []
            for sentence in re.split(r"(?<=[.!?])\s+", passage):
                match = MOVE.match(sentence)
                if match and len(WORD.findall(sentence)) <= 16:
                    imperatives.append(match[0])
                    if len(imperatives) == 3:
                        candidates["instructions"].append(
                            (0, i, start, passage, imperatives))
                        break
                else:
                    imperatives = []
    prompts = {
        "terminology": "Identify each referent. Keep established meanings. Restate local labels as operations or bounds.",
        "instructions": "What do these steps accomplish together? Explain the decisive inference if it is missing.",
        "transition": "Hide the statement after |. Does the reader know why it is needed? Check what the example or result adds.",
    }
    output = []
    for kind, items in candidates.items():
        chosen = []
        signatures = set()
        # Spread reading across the manuscript, including late proof sections.
        if kind == "transition" and len(items) > count:
            indices = [round(j * (len(items)-1) / (count-1)) for j in range(count)] if count > 1 else [len(items)//2]
            items = [items[j] for j in indices]
        for _, i, start, passage, terms in sorted(items, key=lambda x: -x[0]):
            if any(abs(i-j) < 7 and abs(start-pos) < 480 for j, pos in chosen):
                continue
            if kind == "terminology":
                # Avoid spending the entire sample on e.g. decision boundaries.
                signature = frozenset(re.sub(r"ies$", "y", term).removesuffix("s")
                                      for term in terms)
                if signature in signatures:
                    continue
                signatures.add(signature)
            chosen.append((i, start))
            page, number, _ = lines[i]
            output.append(dict(check=kind, page=page, line=number, terms=terms,
                               passage=passage.strip(), question=prompts[kind]))
            if len(chosen) == count:
                break
    return output


def read(path):
    if path == "-":
        return sys.stdin.read()
    if Path(path).suffix.lower() == ".pdf":
        return subprocess.check_output(["pdftotext", "-enc", "UTF-8", str(Path(path).resolve()), "-"], text=True)
    return Path(path).read_text(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="PDF, extracted English text, or - for stdin")
    parser.add_argument("--words", type=int, help="compare leading samples of this many word tokens")
    parser.add_argument("--audit", action="store_true", help="sample terminology, instructions and transitions with locations")
    parser.add_argument("--samples", type=int, default=3, help="maximum passages per audit check (default 3)")
    parser.add_argument("--review", action="store_true", help="include passages and editing questions")
    parser.add_argument("--jargon", action="store_true", help="show terminology in context, including legitimate uses")
    parser.add_argument("--term", action="append", default=[], help="count an exact word (repeatable)")
    parser.add_argument("--start", help="begin at this literal text, e.g. Abstract")
    args = parser.parse_args()
    if args.words is not None and args.words < 1:
        parser.error("--words must be positive")
    if args.samples < 1:
        parser.error("--samples must be positive")
    for path in args.files:
        try:
            raw = read(path)
            first_line = first_page = 1
            if args.start:
                offset = raw.find(args.start)
                if offset < 0:
                    parser.error(f"{path}: start text not found")
                first_page += raw.count("\f", 0, offset)
                first_line += raw.count("\n", 0, offset)
                raw = raw[offset:]
            stats, leads = measure(raw, args.words, args.term, args.jargon)
        except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
            parser.error(str(error))
        row = dict(file=path, **stats)
        if args.audit:
            if args.words:
                for i, match in enumerate(WORD.finditer(raw)):
                    if i == args.words:
                        raw = raw[:match.start()]
                        break
            row["audit"] = audit(raw, args.samples, first_line, first_page)
        if args.review:
            row["review"] = leads
        print(json.dumps(row, ensure_ascii=False))


if __name__ == "__main__":
    main()
