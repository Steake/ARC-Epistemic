# Limitations and Negative Results

## Scope of this document

This document records both explicit limitations of the current repository state and the negative-result logic already encoded by the source. Where the brief asked for quantitative statements from prior reports, this export states plainly when the needed artifacts are absent.

## Earlier failed uncertainty formulations

The source preserves a progression in which local per-hypothesis uncertainty is only an intermediate comparator.

### Local per-hypothesis uncertainty failed as a sufficient final decision rule

`M1` changes scoring at the hypothesis level but still selects a single best latent rule. That means it cannot exploit the case where several weaker hypotheses agree on the same test-time output. The redesign itself is evidence that local uncertainty alone was treated as insufficient.

What is **not** available: the requested earlier report artifacts that would quantify how often `M1` failed on prior cohorts.

## Where local per-hypothesis uncertainty is structurally weak

Even without missing reports, the code shows three structural weaknesses of purely local uncertainty:

1. it reasons about hypotheses, not output classes
2. it can miss coalition evidence when multiple rules map to the same output
3. it cannot tell whether refinement should focus on the actual output contest rather than on the current top latent rule

## Where output aggregation may fail to change winners

The repository defines benchmark quality gates that explicitly require selector disagreement between `M0` and `M2`. That requirement exists because output aggregation does not automatically change answers. If the top latent rule already belongs to the dominant output coalition, `M2` and `M0` coincide.

What is **not** available: the earlier-cohort reports requested by the brief that would show how often output aggregation produced no winner change.

## Diversity-aware selection is not a universal replacement

The source is explicit on this point. `build_epistemic_process_verdict()` can append the falsifying statement:

- `diversity-aware selection is not a generally safe replacement for refinement-composition tasks on this benchmark`

That is a strong design-level limitation. Diversity-aware coalition support is treated as mechanism-specific, not as a globally safe selector.

What is **not** available: the checked-in benchmark reports needed to state how often this failure occurred in the final run.

## Margin-gated refinement is conditional, not universally superior

`M4` only refines contested outputs, with hard thresholds on output uncertainty and entropy. This means any compute win depends on the benchmark actually containing contested-output cases. If the benchmark does not exercise that condition often enough, the efficiency claim becomes inconclusive.

## Sample-size and benchmark-construction limitations

At export time the repository did not contain:

- fixture JSON task sets
- split manifests
- family manifests
- freeze-manifest hashes
- checked-in blind holdout report outputs

Without those artifacts, this export cannot assess sample size, class balance, family coverage, or benchmark leakage risk from the data itself.

## Environment limitations

The configured Python interpreter at export time was `/usr/local/bin/python3` reporting Python `3.14.2`, but importing the solver failed because NumPy was not installed in that environment. End-to-end solver execution was therefore not validated in the active environment.

## Testing limitations

No checked-in unittest suite existed before this packaging pass. The repository therefore had no existing automated regression evidence to preserve. The export adds only bundle-integrity coverage, not solver-performance validation.

## What remains inconclusive

The following remain inconclusive from this export alone:

- the final numerical verdict for `blind_holdout_v5`
- whether the benchmark quality gates were actually passed in the final run
- whether `M2` or `M3` delivered statistically defensible causal gains
- whether `M4` reduced compute while preserving accuracy on the sealed benchmark
- whether the current codebase reproduces any previously reported thesis results
