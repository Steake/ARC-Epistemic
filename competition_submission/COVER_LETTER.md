# Cover Letter

## To the reviewers

This submission is a benchmark for metacognition — specifically, for whether a reasoning system can know when it does not know, and use that awareness to make better decisions under uncertainty.

It is not a prompt collection. It is not a task scrape. It is a fifty-five-task authored benchmark suite with frozen manifests, cryptographic pre-commitment, quality gates that can falsify the benchmark's own claims, and a specification-first authoring discipline that prevents the tasks from being reverse-fit to the solver that validates them.

## What the entry claims

One claim, stated precisely:

> Output-level metacognitive selection — the ability to evaluate competing candidate answers and choose among them based on coalition support, diversity, and confidence margins — has a measurable, causal, independent effect on decision quality for contested ARC-style reasoning tasks.

That claim is supported by a benchmark that:

- distinguishes four mechanism families (control, selector divergence, diversity-sensitive, refinement-composition), each with an explicit exercise condition
- requires that every family pass its own quality gate before the methodology is declared valid
- includes a blind holdout split whose membership is frozen before results are interpreted
- produces a machine-readable verdict (`proven_strongly`, `suggestive`, `inconclusive`, or `falsified`) rather than asking reviewers to take the author's word for it
- currently passes all gates and yields `proven_strongly` on both frozen and native experiment configurations

## What makes this different

Most benchmark submissions in this space will be assessed on task variety, scale, and surface coverage. This benchmark is deliberately small — fifty-five tasks rather than thousands — because it prioritizes *mechanism exercise* over breadth.

Every task exists for a reason that can be stated in advance. Every task must produce a specific empirical signature — contested hypotheses, selector disagreement, margin pressure, coalition divergence — or the task fails the benchmark's own audit. There is no credit for padding.

The benchmark is also designed to be *falsifiable*. If the claimed metacognitive mechanisms were not real, the quality gates would fail and the verdict would read `falsified` or `inconclusive` rather than `proven_strongly`. That the benchmark can say "no" to its own thesis is the strongest argument for taking "yes" seriously.

## How it was built

Tasks are authored specification-first. The human author defines the intended rule, the intended ambiguity source, and the expected output before the solver touches the task. The solver is then used only for validation: does the task actually exercise the intended mechanism? If not, the task is revised or rejected.

This discipline is documented in full in [benchmark_package/AUTHORING_METHODOLOGY.md](benchmark_package/AUTHORING_METHODOLOGY.md). A reusable per-task checklist is at [benchmark_package/TASK_AUTHORING_TEMPLATE.md](benchmark_package/TASK_AUTHORING_TEMPLATE.md).

The development process was a sustained collaboration between a human author and AI coding agents via GitHub Copilot, using multiple underlying models across sessions (including Claude, GPT-5.4, and Mixtral). That collaboration is not incidental to the submission — it is central to the methodology argument. See [EPISTEMIC_SOVEREIGNTY.md](EPISTEMIC_SOVEREIGNTY.md) for a full account of why this matters and how it worked.

## Current state

| Metric | Value |
| --- | --- |
| Total tasks | 55 |
| Families | 4, all valid |
| Quality gate methodology | `valid` |
| Epistemic verdict | `proven_strongly` |
| Blind holdout | family-balanced, 25 tasks |
| Freeze discipline | SHA-256 pre-committed |
| Authoring methodology | specification-first, documented |

## What is still missing

Honesty is part of the methodology. The following gaps remain:

- **Scale**: Fifty-five tasks is a strong seed release, not a competition-grade benchmark. Scaling to 200+ tasks is the next milestone.
- **Holdout depth**: The blind holdout is balanced but still seed-scale.
- **License**: The repository does not yet carry a competition-suitable open-source license.
- **External replication**: No independent team has yet reproduced the results.

These are gaps of completion, not of concept. The benchmark machinery, authoring discipline, and validation pipeline are all in place and working.

## Why submit now

Because the central question — *can a benchmark be designed that mechanistically proves metacognitive selection matters, rather than merely suggesting it?* — is already answered by the current package. The answer is yes. The remaining work is scale, not architecture.

We believe this is a contribution worth reviewing even at seed scale, because the methodology itself is the main deliverable. The tasks demonstrate it. The code implements it. The results confirm it. And the whole thing can say "no" to itself, which is more than most benchmarks offer.

---

*Oliver C. Hirst, March 2026*
