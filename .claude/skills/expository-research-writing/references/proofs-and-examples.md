# Explaining proofs, examples and remarks

Use the relevant parts when writing or reviewing a substantial argument.
A short proof that explains itself can stand alone.

## Make the main step intelligible

- **Give the reader a reason for the next move.** Before a surprising
  construction, identify the difficulty and the property that would overcome
  it. Show how that property suggests the construction. Do not invent a
  history of discovery. A proof outline that merely lists lemma numbers
  still leaves the reader to discover the idea.
- **Explain what stays the same when the language changes.** When replacing
  a geometric question by an algebraic one, for instance, identify what
  represents each original object, which implication is needed and how the
  answer returns to the original question. Show the correspondence on one
  input when it is hard to visualize. Prove the required implication in full.
- **Give the most space to the least obvious inference.** Before a long
  calculation, say what it will establish. At the decisive equality or
  inequality, identify the cancellation, sign, symmetry or hypothesis that
  makes it work. Afterward interpret the result in the original terms.
  If a bound loses precision, indicate where, when relevant to the question.
- **Let readers follow the argument across sections.** Introduce a technical
  lemma by saying what it will let us do. When applying it after a long gap,
  recall its useful conclusion and match its variables to the present ones.
  After a long proof, answer the question that motivated it. A transition
  should explain which difficulty remains before introducing the next tool.

## Give examples and figures mathematical work

Choose the smallest instance in which the difficult step actually happens.
Ask the reader to predict an outcome, perform the calculation, then isolate
the feature that survives in the proof. A case where everything vanishes
may check a convention but cannot explain a cancellation between nonzero terms.

When two plausible claims are easy to confuse, hold the setup fixed and
change one feature. State exactly what the comparison distinguishes. If an
example illustrates only one stage of an algorithm, identify the supplied
inputs and the steps it bypasses. Check the example against the final
definitions after revising the proof.

For a figure or table, tell the reader what to compare. Work through a
specific point, row or interval and interpret it. Reuse the same input and
notation across different representations so the reader can check the
translation. Remove illustrations that only repeat the surrounding prose.

## Decide what belongs after the proof

Keep a remark if it answers a likely mathematical question. Can equality
occur? Which hypothesis did the argument use? Does the converse hold?
Does the same construction resolve the next problem? Give the calculation,
example or precise reference that supports the answer.

Distinguish “this proof uses the hypothesis here” from “the conclusion fails
without it.” The latter requires a counterexample or other proof. When only
a proof step fails, say so. Move indispensable reasoning into the proof.
Move independently useful assertions needed later into stated results.
Delete paraphrases of the theorem and speculative claims of wider reach.

Keep a second proof when it explains a symmetry, weakens assumptions, yields
an algorithm or applies elsewhere. Tell the reader what to look for before
giving it. If two arguments differ only in bookkeeping, combine them.

## Worked example

A draft says “The estimate follows by double counting. The hypothesis on
cycles is clearly essential.” Here is a revision that explains what to count
and checks exactly what can fail.

**Question.** In a finite simple undirected graph, how many paths of two
edges can there be if there is no cycle of length four? We count a path
and its reversal once. A cycle here need not be induced, so additional
edges between its vertices are allowed.

**Example.** In a square with vertices $a,b,c,d$ in cyclic order, the paths
$a,b,c$ and $a,d,c$ have the same endpoints. Conversely, two different
middle vertices between the same endpoints give precisely such a square.
This suggests counting paths by their endpoints.

**Claim.** If the graph has $n$ vertices and no cycle of length four, then
the number of such paths is at most $\binom n2$.

**Proof.** Each unordered pair of distinct endpoints admits at most one
middle vertex. Indeed, if $x$ and $y$ were distinct common neighbors of
$u$ and $v$, then $u,x,v,y,u$ would be a cycle of length four. There are
$\binom n2$ endpoint pairs, which proves the bound.

Counting instead by the middle vertex gives a useful consequence. Write
$d(v)$ for the number of neighbors of $v$. Each pair of its neighbors
determines one path through $v$, so
$$
\sum_v \binom{d(v)}2 \leq \binom n2 .
$$

**Remark.** The square explains why the proof can fail, yet it has just
four paths and six endpoint pairs, so it still satisfies the bound. The
complete graph on four vertices violates it. Each of its six endpoint
pairs admits two middle vertices, giving twelve paths.

The distinction in the remark is the reason to include it. If space is
tight, the question can lead directly into the proof and the square can
appear only in the remark.

## Examples from the literature

The [opening guide](paper-openings.md) describes the selection of articles.
These observations concern particular passages, not every feature of a paper.

- [Leinster, Sets of functions, equation (1)](https://arxiv.org/pdf/1212.6543#page=4).
  Rewrite a familiar evaluation in two equivalent ways, check the singleton
  case, then isolate the map needed for the abstract definition.
- [Pozdnyakov and Steele, pp. 169–170](https://vladimir-pozdnyakov.github.io/papers/BBB.pdf#page=3).
  Trace individual seat changes into a permutation cycle. After a count gives
  the probability, a bijection explains why the two outcomes are equally likely.
- [Ghrist, Figures 3 and 4](https://graphics.stanford.edu/courses/cs164-09-spring/Handouts/paper_barcodes.pdf#page=5).
  Follow the same sampled annulus through two representations. The caption
  explains how to recover a numerical quantity by counting intervals that
  meet a vertical line.
- [Poonen, Theorem 9](https://math.uchicago.edu/~shmuel/lg-readings/Poonen.pdf#page=4).
  Reuse an earlier polynomial. A hypothetical computable bound would reduce
  the existence question to finite search, contradicting the earlier result.
- [Cohn and Elkies, Theorem 3.1 and the following example](https://annals.math.princeton.edu/wp-content/uploads/annals-v157-n2-p09.pdf#page=6).
  Bound one expression from opposite sides, explaining which signs matter.
  Then show how to find a suitable function in one dimension.
- [Bourgain, Katz and Tao, remark before Theorem 4.3](https://arxiv.org/pdf/math/0301343#page=10).
  The obstruction from a proper subfield motivates a more general statement
  describing the exceptional sets.
- [Alon, proof of Theorem 3.2 and start of §4](https://www.tau.ac.il/~nogaa/PDFS/null2.pdf).
  Explain why another proof of a known sumset bound is worth giving, then
  demonstrate its usefulness for restricted sums.
