# Method and Theory

## Decision objects

The repository implements a bounded ARC search procedure over hypotheses `h` that map a test input `x` to a candidate output `o = h(x)`. The central methodological distinction is between:

- ranking latent hypotheses directly
- aggregating evidence over distinct output classes induced by those hypotheses

This matters because multiple distinct hypotheses can produce the same output on the test case. If the decision object is only the single top-ranked hypothesis, coalition evidence for the same output is discarded.

## Primitive scoring terms

For a task with `n` training pairs, each hypothesis has:

- support count `s`
- contradiction count `c`
- unresolved count `u`
- partial credit `p`

The local epistemic state implemented in `solver/epistemic.py` is:

- belief: `b = s / n`
- disbelief: `d = c / n`
- uncertainty: `q = u / n`
- epistemic score: `score_ep = b + 0.15 p - 0.5 q - d`

The non-epistemic baseline in `solver/agents.py` is:

- belief: `b = s / n`
- disbelief: `d = c / n`
- uncertainty: `max(0, 1 - b - d)` for bookkeeping only
- baseline score: `score_base = b + 0.05 p - d`

## Output-level evidential aggregation

For output aggregation, each hypothesis contributes deterministic non-negative evidence mass

`m(h) = max(0, b(h) + 0.5 p(h) - d(h))`

Hypotheses are grouped by the output they produce on the test input. For an output class `o`, the total support is

`M(o) = sum_{h : h(x) = o} m(h)`

The mass-normalized output probability proxy is

`P(o_i) = M(o_i) / sum_j M(o_j)`

## Diversity-aware coalition support

The diversity-aware selector adjusts raw output mass with a conservative multiplier based on family diversity, lineage diversity, and concentration penalties:

`M_div(o) = M(o) * max(0.25, 1 + 0.50(F-1) + 0.05(L-F) - 0.60 D_f - 0.20 D_h)`

where:

- `F` = number of distinct root families in the coalition
- `L` = number of distinct lineages in the coalition
- `D_f` = dominant family share within the coalition
- `D_h` = dominant hypothesis share within the coalition

This does not replace raw evidence. It perturbs ranking conservatively while penalizing brittle single-family dominance.

## Output uncertainty, entropy, and top-2 margin

Given ranked output supports `o_1, o_2, ...` by raw or diversity-adjusted mass:

- output uncertainty: `U = M(o_2) / M(o_1)` if at least two classes exist, else `0`
- normalized output entropy:

`H = - sum_i P(o_i) log P(o_i) / log k`

for `k` output classes with positive mass

- top-2 normalized margin:

`Delta = P(o_1) - P(o_2)`

These are implemented in `solver/output_competition.py`.

## Method definitions

### M0 — single best point estimate

- broad candidate pool
- non-epistemic hypothesis scoring
- single-best latent-hypothesis selection
- refinement available in the comparison setup used by `eval/epistemic_redesign.py`

Interpretation: classic rank-the-hypotheses baseline.

### M1 — local epistemic single best

- same decision object as `M0`
- uses local epistemic scoring instead of baseline scoring
- still selects a single best latent hypothesis

Interpretation: uncertainty affects ranking, but not the decision object.

### M2 — output mass selector

- uses epistemic scoring
- groups hypotheses by produced output
- selects by output-class mass rather than only by top latent rule

Interpretation: the winning object is a candidate output, not merely a hypothesis.

### M3 — output mass diversity selector

- same output grouping as `M2`
- ranks output classes by diversity-adjusted coalition support

Interpretation: corroboration by distinct families can matter when raw mass is similar.

### M4 — output mass diversity plus margin-gated refinement

- same selector as `M3`
- refinement is not broadcast over all survivors
- only hypotheses whose outputs lie in contested classes are refined

In the checked-in native configuration, contestation is triggered when there is more than one output class and either:

- `U >= 0.18`, or
- `H >= 0.65`

and the kept contested frontier is the top 2 output classes.

Interpretation: refinement budget is spent where the output race is unresolved.

### R_anchor — broad refinement anchor

- epistemic scoring
- broad refinement over survivors
- retained as a reference method for comparing `M4`

Interpretation: anchor for the question "does gated refinement reduce compute without losing solves relative to broad refinement?"

## Why ARC requires output-level decision objects

ARC tasks can admit multiple latent explanations that agree on the test-time output. If only the single best latent rule is considered, then:

1. coalition support for the same output is ignored
2. uncertainty is assessed at the wrong level
3. refinement may be spent on latent hypotheses that do not correspond to the true output contest

The implemented redesign addresses this by treating output classes as first-class decision objects and using output uncertainty and output entropy to decide whether more search is warranted.
