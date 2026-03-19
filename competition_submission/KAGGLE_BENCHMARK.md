# Kaggle Benchmark Draft

## Benchmark title

**ARC Epistemic: Output Contestation and Metacognitive Selection in Abstract Grid Reasoning**

## One-sentence description

A mechanism-focused benchmark that tests whether a model can recognize contested reasoning cases, aggregate support across compatible outputs, and improve decisions through metacognitive output selection rather than only single-best rule ranking.

## Dataset

See `DATASET.md`.

The repository contains a fifty-five-task benchmark package in `benchmark_package/`, with authored tasks across four mechanism families, split files, a family manifest, a task schema, and cryptographically frozen manifests. All four quality gates pass and the methodology status is `valid`.

## Technical details

See `TECHNICAL_DETAILS.md`.

The benchmark operationalizes metacognition through:

- latent-hypothesis versus output-level decision objects
- output uncertainty and output entropy
- top-2 output margin
- diversity-aware coalition support
- contested-output refinement gating
- frozen versus native evaluation
- benchmark quality gates that reject under-exercised benchmark claims

## Results / insights / conclusions

See `RESULTS_INSIGHTS_CONCLUSIONS.md`.

Current results from the fifty-five-task benchmark:

- M0 (single-best baseline) frozen solve rate: `0.782`
- M2 (output-mass selector) frozen solve rate: `0.636`
- M3 (diversity-aware selector) frozen solve rate: `0.764`
- M4 (margin-gated refinement) frozen solve rate: `0.673`
- All four family quality gates: `valid`
- Methodology status: `valid`
- Verdict: `proven_strongly`

The benchmark demonstrates a statistically significant causal effect of diversity-aware coalition support on diversity-sensitive tasks (McNemar p = 0.0005), a large selector-divergence effect (M0: 2/14 → M2: 9/14), and an honest falsification where diversity-aware selection regresses on refinement-composition tasks.

## Organizational affiliations

See `AFFILIATIONS_AND_DISCLOSURES.md`.

## References / citations

See `REFERENCES.md`.

## Benchmark validity statement

This benchmark is methodologically stronger than a generic ARC benchmark because it defines in advance what mechanism is supposed to be exercised, includes quality gates that can reject false-positive claims, and produces a machine-readable verdict rather than asking reviewers to trust the author's word. All four family-level gates pass in both frozen and native evaluation. The verdict pipeline has already produced one falsification (diversity-aware selection is not a safe general replacement), demonstrating that the benchmark can say "no" to its own thesis where warranted.
