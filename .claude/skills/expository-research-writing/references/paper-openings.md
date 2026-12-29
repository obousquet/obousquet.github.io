# Writing the abstract and introduction

## Find the contribution before writing

Read the strongest supported statements and their closest comparison. Finish
this sentence in ordinary language for yourself. “Someone who knew the previous
work can now ___ because ___.” If the advance is a new proof, say which
assumption, calculation or separate argument it removes. If the contribution
is a theory, say what it explains or lets us do across examples. Give a survey
a guiding question and an organizing idea. A list of chapters answers none
of these questions.

## Abstract

Write for someone seeing only the abstract in a search result.

- Begin with a concrete question and enough context to see why it matters.
  A familiar example, an obstacle or the limit of a known result can do this
  in one sentence. Delete generic claims about the importance of the field.
- Give the central answer the clearest sentence. State the essential scope,
  including any restriction that changes the truth of the claim. Explain the
  improvement over what was known when the comparison is verified.
- Keep a method, consequence or limitation only if it helps interpret that
  answer. If several results matter equally, explain the question connecting
  them. Move independent refinements, technical subcases and chapter lists
  to the body. Never present an application as a second unrelated headline.
- Read it without the title or introduction. Explain each necessary technical
  term before relying on it. If the precise theorem needs too much setup,
  give a faithful verbal consequence or a clearly identified special case.
  Preserve the distinction between an estimate, an exact value and a conjecture.

## Introduction

Start again for a reader who skipped the abstract. Give a reason to care
before presenting the paper's particular formalism. Possible openings include
a familiar task that resists a natural solution, two small examples that
behave differently, or an elementary bound and the example where it is tight.
Explain what the reader should notice and turn it into the general question.

Introduce each definition when the question first needs it. In reading order,
check every mathematical term, acronym, symbol and parameter against what the
reader already knows. Assume only the stated audience's basic prerequisites.
Define all central objects, even standard ones. Give the meaning before or in
the clause introducing the term, before using it to make an inference.
Explain the ingredients of a definition first. Check headings, figures and
theorem statements too. A forward reference or a glossary alone cannot supply
the meaning. If the full generality would interrupt the opening, solve the
ordering problem by narrowing the opening example and deferring the terminology.

Show what earlier work achieved and the precise difficulty left over. Give
the main result in words, then its formal statement once the prerequisites
are in place. Explain the idea that overcomes the difficulty and where it
stops working. Group later results by how they support, extend or limit the
central claim. A section guide can come last.

## Worked editorial example

An unhelpful abstract might announce a cycle criterion, a characterization
of trees, a deletion algorithm and an edge count. The following teaching
example uses classical facts and makes no novelty claim.

> A network connects $n$ sites by two-way links. Every site can reach every
> other, possibly through intermediate sites. How few links can we keep
> without losing that property? For $n \ge 1$, exactly $n-1$ links suffice
> and fewer never do. We can reach this minimum by repeatedly removing a
> link whenever another route connects its endpoints.

An introduction can now earn the first definition by returning to the problem.

> Three sites joined in a triangle can lose any one link. Three sites joined
> in a line cannot lose even one. What makes a link indispensable? Model
> the network by a finite undirected graph, with a vertex for each site
> and an edge joining the two endpoints of each link. Call the graph connected
> if we can travel between any two vertices along edges. In a connected graph,
> an edge whose deletion disconnects the graph is called a bridge.
> Can we recognize a bridge without deleting it?

The abstract gives a global answer. The introduction motivates a local test
that leads to it. The two passages can be read independently.

## Reading examples and what to borrow

The first four articles received the [MAA Chauvenet Prize](https://maa.org/chauvenet-prizes/)
for exposition. The remaining papers illustrate how original research handles
technical claims. Borrow individual techniques selectively.

- [Poonen, Undecidability in Number Theory](https://math.uchicago.edu/~shmuel/lg-readings/Poonen.pdf)
  (2008, opening page). Vary a single integer in a concrete equation before
  asking whether one algorithm can handle all such equations. The change in
  quantifiers gives the general problem its force.
- [Leinster, Rethinking Set Theory](https://arxiv.org/pdf/1212.6543)
  (2014, opening page). Start from what readers confidently do with sets,
  contrast it with the axioms they may struggle to recall, then ask whether
  everyday practice itself can be axiomatized.
- [Pozdnyakov and Steele, Buses, Bullies, and Bijections](https://vladimir-pozdnyakov.github.io/papers/BBB.pdf)
  (2016, p. 167). Give the rules of a seating problem in the order events
  occur, so the reader can simulate it before seeing the combinatorics.
- [Ghrist, Barcodes](https://graphics.stanford.edu/courses/cs164-09-spring/Handouts/paper_barcodes.pdf)
  (2008, abstract and §1). The abstract connects a data problem, a mathematical
  tool and an application. The introduction begins afresh with familiar
  visual perception to explain the difficulty of inferring shape.
- [Cohn and Elkies, New Upper Bounds on Sphere Packings I](https://annals.math.princeton.edu/wp-content/uploads/annals-v157-n2-p09.pdf)
  (2003, p. 689). Distinguish the dimensions with improved bounds from those
  where exact results were conjectured at publication. The introduction
  translates density into a question about a fraction of space.
- [Bourgain, Katz and Tao, A Sum-Product Estimate in Finite Fields](https://arxiv.org/pdf/math/0301343)
  (2004, §1). Define the two sets, give the elementary lower bounds, then
  exhibit subfields where the bounds are exact. The restriction in the
  theorem now has a reason. For a broad audience, explain the question in
  words before using the paper's compact abstract notation.
- [Alon, Combinatorial Nullstellensatz](https://doi.org/10.1017/S0963548398003411)
  (1999, abstract and §1). Separate new results from unified proofs of known
  ones. The introduction identifies the special form of a classical theorem
  that permits a stronger conclusion.
