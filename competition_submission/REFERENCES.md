# References

## Competition

1. Kaggle. *Measuring progress toward AGI: Cognitive abilities* (2026).
   https://www.kaggle.com/competitions/kaggle-measuring-agi/overview

2. Kaggle. *Measuring progress toward AGI: Competition rules* (2026).
   https://www.kaggle.com/competitions/kaggle-measuring-agi/rules

3. Google DeepMind. *Measuring Progress Towards AGI: A Cognitive Framework* (2026).
   https://blog.google/innovation-and-ai/models-and-research/google-deepmind/measuring-agi-cognitive-framework/

## Foundational work

4. Chollet, F. *On the Measure of Intelligence* (2019). arXiv:1911.01547.
   The ARC benchmark and task format that this benchmark extends.
   https://arxiv.org/abs/1911.01547

5. Dempster, A.P. *Upper and lower probabilities induced by a multivalued mapping* (1967).
   Annals of Mathematical Statistics 38(2):325–339.
   Theoretical basis for evidential aggregation across multiple hypotheses.

6. Shafer, G. *A Mathematical Theory of Evidence* (1976). Princeton University Press.
   Dempster-Shafer framework for combining uncertain evidence — motivation for output-level
   coalition scoring in M2/M3.

7. McNemar, Q. *Note on the sampling error of the difference between correlated proportions*
   (1947). Psychometrika 12(2):153–157.
   Statistical test used for paired correctness comparisons between methods.

## Models and tools

8. Qwen Team. *Qwen2.5: A Party of Foundation Models* (2024).
   https://arxiv.org/abs/2412.15115
   Base model family used for benchmark evaluation.

9. Jackrong. *Qwen3.5-27B-Claude-4.6-Opus-Reasoning-Distilled-v2*.
   HuggingFace model repository. Evaluation model used for H200 benchmark run.

## Repository source files

The following repository files implement the method family described in this writeup:

- `solver/agents.py` — hypothesis generation and candidate sampling
- `solver/solver.py` — M0–M4 method dispatch
- `solver/output_competition.py` — output-level evidential aggregation (M2/M3)
- `eval/epistemic_redesign.py` — quality gate logic and causal analysis
- `eval/analysis.py` — statistical tests and reporting
- `eval/reporting.py` — report generation

Freeze manifests with SHA-256 pre-commitments are in
`competition_submission/benchmark_package/freeze/`.
