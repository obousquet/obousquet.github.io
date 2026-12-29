# Editing prose that sounds formulaic

The purpose is to improve the mathematics a reader can recover. Preserve
authorship, AI-use disclosures, attribution, uncertainty and exact hypotheses.
A style observation cannot establish how a passage was produced.

## Before accepting a revision

Use this check while drafting each substantial new or changed argument.
For a whole-paper review, sample the opening, a difficult proof, an example
and a transition late in the paper. Follow recurring problems across the
assigned text. Still check every occurrence covered by the terminology rule.

1. **Hide the next definition or lemma.** Read up to it. What do we need
   at this point? If a natural approach falls short, point to the term
   left uncontrolled, the missing quantifier or the example where it fails.
   If the need is clear, proceed. Never fabricate a failed attempt.
2. **Read the proof as a sequence of reasons.** After a string of short
   instructions, explain why the decisive operation helps. After a lemma,
   name the precise gain and the remaining gap when the link is unclear.
   Put the explanation where the reader first needs it. A routine inference
   needs no new paragraph.
3. **Vary an example.** Change one assumption, input or order of quantifiers
   and work out what changes. Keep the comparison if it explains a definition,
   distinguishes two plausible claims or shows why the proof needs a step.
   Say whether it defeats the proof or the conclusion.
4. **Read the revision against the mathematics.** Verify domains, quantifiers,
   constants, dependencies, attribution and proof status. Track any changed
   terminology to its definitions and later uses. Reread the passage without
   the campaign notes. A polished explanation cannot close a missing proof.

For an edit, correct confirmed problems in the source and verify the revision.
For a review, give the location, what the reader cannot infer and a replacement
or precise question. Separate uncertain terminology from verified problems.
Do not report every scanner hit or add a prose checklist to the manuscript.

### Worked corrections

- A draft says “We retain the marked edges. Each endpoint pays twice.”
  First determine which edges the proof sums over. If it sums endpoint
  degrees in a subgraph H, write “Summing the degrees in H counts each edge
  twice, once at each endpoint.” If it sums degrees in the ambient graph,
  this rewrite can be false. Check that distinction before editing.
- A draft says “We apply Lemma 3 and then invoke Lemma 4.” Suppose the first
  lemma bounds a function on a finite ε-net and the second gives Lipschitz
  constant L. Write “Lemma 3 bounds the function by B on the net. Every
  point lies within ε of a net point, so Lemma 4 bounds the function by
  B + Lε everywhere.” The intermediate estimate explains the dependency.
- To motivate uniformity, first fix a function and identify its exceptional
  samples. Then let a learning rule select the function after seeing the
  sample. Explain why a separate probability bound for each fixed function
  need not control that selection. Only then introduce the uniform bound.

The study found large differences in first-person usage inside proofs.
When several commands obscure the purpose, try stating what we need and why.
Keep whichever wording explains the argument better. Do not prescribe “we”,
impersonate an author, or use pronoun frequency as a quality test.

## Edit the passage

Read the densest paragraph and a transition between sections. Temporarily
remove praise, navigational sentences, local labels and assurances. What
question remains, which assertion answers it, and why is it true? If you
cannot tell, check the proofs and rewrite from them. Restore the orientation
the reader actually needs. Apply the same correction elsewhere in scope.

The following examples are invented. Verify every replacement against the
manuscript, especially when it implies a stronger theorem.

| Symptom | Draft | Revision or check |
|---|---|---|
| A section directory in place of reasoning | “Section 2 establishes Lemma 3. Section 3 combines it with Proposition 4 to prove Theorem 5.” | “We first bound the number of paths through each vertex. Summing these bounds counts every path once, at its middle vertex.” Specify paths of length two and keep the relevant reference. |
| A second preview repeats the first | “We now recall the three main ingredients of our approach.” | Start with the one difficulty the next section resolves. If the second account adds a hypothesis or explains how two steps fit, keep that addition. |
| Praise without a comparison | “Our robust framework provides a sharp and remarkably general bound.” | Give the previous range, the new range and an example attaining the bound. Delete unsupported adjectives. |
| Repeated announcements | “The key insight is that the crucial step is to exploit symmetry.” | “Interchanging the two coordinates pairs every positive summand with its negative.” Check fixed points and the domain of the interchange. |
| A claim of ease conceals an inference | “The result follows by a routine calculation.” | Show the cancellation or inequality and explain the sign or endpoint that makes it valid. |
| A limitation buried in reassurance | “For completeness, we stress that no claim of optimality is made.” | If material, give the remaining gap, e.g. “The lower bound is linear and our upper bound is quadratic.” Keep necessary qualifications. |
| Several results competing in one sentence | A bound followed by variants, parameters, comparisons and algorithmic claims joined with “also”, “while” or “moreover” | State the main theorem with its hypotheses intact. Give the consequence separately and move independent refinements to the relevant section. |

Do not vary vocabulary to hide repetition. Use one name for each object.
Parallel sentences are useful when they make different hypotheses easy to
compare. Keep a familiar term such as “standard” when it has a specific
meaning. If it substitutes for justification, give the argument or a source.

## Check what each term denotes

A reader should be able to recover the objects and quantifiers from short
sentences too. After a run of short claims, ask which question connects
them and which hypothesis each one needs. In a survey, explain why these
examples belong together. In a research abstract, identify the problem
before enumerating consequences. Do not prescribe a sentence length.

Use the [terminology rules](../SKILL.md#banned-mathematical-jargon) in
context. For example, if the “marked edges” are exactly the edges of a
spanning tree in each component, name the spanning forest and say which
deletions count. If the markings carry additional data, that rewrite loses
information. Verify the definition first.

## Optional quantitative check

From a repository with the script installed, run

```bash
python3 scripts/math_prose.py --audit --samples 3 paper.pdf
python3 scripts/math_prose.py --words 1200 --start Abstract --term however --term same paper.pdf
python3 scripts/math_prose.py --review --jargon chapter.txt
```

Use `--audit` for a short reading list. It samples clusters of terminology,
runs of three short commands and transitions into numbered definitions,
lemmas, propositions and examples. The vertical bar separates the preceding
text from the heading. Page numbers count PDF pages from one. Lines refer
to extracted text, not TeX. Locate the passage by its words in the source.
Use `--start` or a chapter extract to sample later sections. The checks are
heuristics. They can miss unfamiliar terminology, and a sampled transition
may already work well. Read one unflagged passage as a check.

The jargon option returns each match with nearby prose and its offset in
normalized text. Read both groups of matches, including ordinary words used
as local labels. Check headings, figures and variants missed by extraction
or word boundaries separately. Hits include legitimate technical terms.

Use comparable sections in English. For TeX, prefer the built PDF or a
checked plain-text extraction. PDF input requires pdftotext. Each JSON line
describes one file. The review option quotes passages for inspection locally.
Compare the same section before and after revision. Read the underlying
paragraphs before editing. A lower count is not a goal. Never insert questions,
vary sentence lengths mechanically or remove necessary references to meet a
target. The scanner misses vague reasoning with ordinary wording.

## Small comparative reading

We sampled the first 1,200 English word tokens from each paper, starting
at the abstract or first prose paragraph. The [seven earlier papers](paper-openings.md#reading-examples-and-what-to-borrow)
are a deliberately selected comparison group. The five linked Hexagon
versions were the papers in the shared collection labeled “Primarily
AI-generated text” at inspection. A mixed-origin paper was excluded.
These are text-origin declarations, not quality assessments.

| Paper | Sentences | Median length | At least 30 words | Question marks | Structural labels | we | however | same |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Essay · Leinster | 60 | 15.5 | 7 | 6 | 5 | 17 | 4 | 1 |
| Essay · Pozdnyakov and Steele | 58 | 19 | 9 | 3 | 1 | 33 | 0 | 1 |
| Essay · Poonen | 63 | 15 | 11 | 3 | 17 | 7 | 1 | 0 |
| Essay · Ghrist | 50 | 22.5 | 10 | 3 | 7 | 6 | 1 | 0 |
| Research · Cohn and Elkies | 58 | 18.5 | 11 | 2 | 6 | 10 | 2 | 0 |
| Research · Bourgain, Katz and Tao | 54 | 18 | 14 | 0 | 22 | 24 | 2 | 0 |
| Research · Alon | 73 | 11 | 5 | 0 | 27 | 13 | 1 | 0 |
| [Meng](https://hexagonmath.org/2612.02284v1) | 98 | 10 | 1 | 0 | 7 | 5 | 0 | 3 |
| [Wu](https://hexagonmath.org/2612.04045v1) | 76 | 14.5 | 4 | 1 | 3 | 14 | 0 | 3 |
| [Ganz](https://hexagonmath.org/2612.00484v2) | 53 | 19 | 16 | 1 | 22 | 3 | 0 | 3 |
| [D’Ambrosio · partial classes](https://hexagonmath.org/2612.05143v1) | 48 | 20 | 16 | 0 | 39 | 6 | 0 | 3 |
| [D’Ambrosio · lists](https://hexagonmath.org/2612.05136v1) | 46 | 21.5 | 15 | 0 | 13 | 4 | 0 | 2 |

The six linked PDF readings other than Alon used browser-extracted text.
Alon and the five Hexagon readings used existing library extractions.
For essays without an abstract, start at “Mathematicians manipulate”,
“In times past” or “Does the equation”. Count Latin letter sequences of
length two or more plus standalone a and I. Approximate sentences end at
punctuation and have at least five tokens. Structural labels count occurrences
of theorem, lemma, proposition, corollary, definition, section, appendix,
figure and table, including plurals. Equations, running heads, footnotes,
abbreviations and PDF reading order can distort these measurements.

- The preflight vocabulary for generic praise and metaphor, including
  “pivotal”, “tapestry” and “delve”, occurred zero times across all twelve
  samples. The result also held at 600 and 1,800 tokens per paper.
- “However” and “same” were selected after looking at the data. Their
  distributions differ here, but the topic often explains the wording.
  Wu compares two compression requirements on the same class. Keeping the
  class fixed is precisely the point. Neither word warrants a ban.
- Read the introductions and §2 of Ganz side by side. The three-part preview
  recurs with additional detail. Ask what readers need again at that point.
  Compare §1.2 of the list paper, where following the lemma numbers requires
  remembering several mathematical dependencies. In contrast, Meng's §1
  distinguishes two sampling laws early, a useful clarification to preserve.
- The four essays ask more questions than most research papers in either
  group. Compare like genres. Three Hexagon samples have a high fraction of
  long sentences, but the two others fall below all seven older samples.
  Changing the window can change the ranking. The median for the partial
  classes paper falls from 32 to 18 between 600 and 1,800 tokens.

The groups differ in genre, subject, era, extraction and author mix. Two
papers share a contributor. No independent quality ratings or held-out test
set were used. This is exploratory evidence for editing questions, not a
classifier, probability of authorship or ranking of papers.
