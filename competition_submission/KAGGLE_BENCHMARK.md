# Kaggle Benchmark

## Benchmark title

**ARC Epistemic: Output Contestation and Metacognitive Selection in Abstract Grid Reasoning**

## One-sentence description

A mechanism-focused benchmark that tests whether a model can recognize contested reasoning
cases, aggregate support across compatible outputs, and improve decisions through
metacognitive output selection rather than only single-best rule ranking.

## Dataset

See `DATASET.md`.

The repository contains a 303-task benchmark in `benchmark_package/tasks_seed_v0/`, with
tasks across six mechanism families (~50 per family), split files, a family manifest, a
task schema, and cryptographically frozen SHA-256 manifests. All six family quality gates
pass in both frozen and native evaluation and the methodology status is `valid`.

## Technical details

See `TECHNICAL_DETAILS.md`.

The benchmark operationalizes metacognition through:

- latent-hypothesis versus output-level decision objects
- output uncertainty and output entropy
- top-2 output margin
- diversity-aware coalition support
- contested-output refinement gating
- frozen versus native evaluation
- quality gates that reject under-exercised benchmark claims

## Results / insights / conclusions

See `RESULTS_INSIGHTS_CONCLUSIONS.md`.

Key results from the 703-task H200 evaluation (303 synthetic + 400 ARC-AGI, Qwen3.5-27B):

| Family | N | M0 | M3 | Δ |
|---|---|---|---|---|
| control | 50 | 18.0% | 28.0% | +10.0pp |
| selector_divergence | 53 | 1.9% | 11.3% | +9.4pp |
| diversity_sensitive | 50 | 4.0% | 6.0% | +2.0pp |
| refinement_composition | 50 | 4.0% | 4.0% | **0.0pp (null)** |
| hypothesis_revision | 50 | 14.0% | 32.0% | **+18.0pp** |
| causal_disentanglement | 50 | 16.0% | 24.0% | +8.0pp |
| **Synthetic total** | **303** | **9.6%** | **17.5%** | **+7.9pp** |

Seed-scale pilot (55 tasks, frozen pipeline): McNemar p=0.016 for selector_divergence
(M0→M2), McNemar p=0.0005 for diversity_sensitive (M2→M3). All quality gates valid.
Verdict: `proven_strongly`.

## Organizational affiliations

See `AFFILIATIONS_AND_DISCLOSURES.md`.

## References / citations

See `REFERENCES.md`.

## Benchmark validity statement

This benchmark is methodologically stronger than a generic ARC benchmark because it
defines in advance what mechanism is supposed to be exercised, includes quality gates
that can reject false-positive claims, and produces a machine-readable verdict rather than
asking reviewers to trust the author's word. All six family-level gates pass in both frozen
and native evaluation. The verdict pipeline has already produced one falsification
(diversity-aware selection does not improve refinement-composition tasks — this is reported
as a finding rather than concealed), demonstrating that the benchmark can say "no" to its
own thesis where warranted.
