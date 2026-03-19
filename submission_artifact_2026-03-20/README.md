# Competition Submission Documents

This directory packages the minimum document set implied by the Kaggle competition specification in [COMETITION.MD](../COMETITION.MD).

## Primary track

**Metacognition**

This is the cleanest fit for the current repository because the implemented method centers on uncertainty, output-level contestation, selector disagreement, and whether a system can distinguish confident from contested cases.

## What this package contains

- `KAGGLE_WRITEUP.md` — the main Kaggle project writeup draft
- `KAGGLE_BENCHMARK.md` — the benchmark attachment draft
- `DATASET.md` — dataset/task-suite description and current status
- `TECHNICAL_DETAILS.md` — benchmark mechanics, scoring, and implementation notes
- `RESULTS_INSIGHTS_CONCLUSIONS.md` — current results position and what can honestly be claimed
- `AFFILIATIONS_AND_DISCLOSURES.md` — affiliation, authorship, and disclosure section
- `REFERENCES.md` — citations and source list
- `SUBMISSION_CHECKLIST.md` — what is complete versus still blocked
- `OPINION.md` — candid assessment of entry strength
- `SHORTCOMING_RESPONSE.md` — direct response to each major weakness identified in `OPINION.md`
- `LICENSE_READINESS.md` — concrete licensing-readiness guidance for the competition
- `COVER_LETTER.md` — submission cover letter summarizing what the entry claims and why
- `EPISTEMIC_SOVEREIGNTY.md` — philosophical development methodology: epistemic sovereignty and co-agency
- `benchmark_package/` — benchmark artifact with 55 tasks, splits, manifest, schema, scripts, and freeze files
- `benchmark_results/` — generated result artifacts: experiments, quality gates, causal analysis, verdict

Within `benchmark_package/`, [benchmark_package/AUTHORING_METHODOLOGY.md](benchmark_package/AUTHORING_METHODOLOGY.md) now records the task-authoring protocol, including the rule that benchmark tasks should be specification-first rather than reverse-fit to solver behavior.

## Current status

The benchmark is methodologically complete:

- 55 tasks across 4 mechanism families, all quality gates passing
- methodology status: `valid`, verdict: `proven_strongly`, conviction: `high`
- frozen and native evaluation results with causal analysis and efficiency contrasts
- 25-task family-balanced blind holdout with SHA-256 pre-committed freeze manifests

Remaining blockers before Kaggle submission:

- ✅ **MIT License** committed at repository root
- **Kaggle Benchmark attachment format** not yet verified on the live page
- **optional**: scaling beyond 55 tasks, public Kaggle notebook
