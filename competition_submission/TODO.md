# TODO — Remaining Work Before Submission

**Deadline: April 16, 2026**
**Last updated: March 19, 2026**

---

## 🔴 Hard Blockers

### ~~1. Add a repository LICENSE file~~
- ✅ **DONE** — MIT License committed at repository root.
- Covers code and benchmark data under standard OSI-approved terms.

### 2. Verify Kaggle Benchmark attachment format
- **Why**: The competition requires a "Kaggle Benchmark" attachment. The exact format is specified on the live competition page and has not been verified.
- **Action**: Visit the live competition page, check the benchmark upload requirements, and package accordingly.
- **Risk**: If the format requires a specific structure (notebook, dataset upload, API), this could take hours.

---

## 🟡 Strengthening (Recommended)

### 3. Fix selector and control candidate search scripts
- `candidate_selector_tasks.json`: 4000 attempts, **0 found**
- `candidate_control_tasks.json`: 5000 attempts, **0 found**
- Diversity (24) and refinement (24) searches work fine.
- **Why**: If you want to scale beyond 55 tasks, these scripts need to produce candidates. Either the `good()` predicate is too strict, or there is a latent bug in the search logic.
- **Files**: `benchmark_package/scripts/search_selector_candidates.py`, `benchmark_package/scripts/search_control_candidates.py`

### 4. Scale benchmark to 80–100+ tasks
- **Why**: 55 tasks is defensible for mechanism-focused work, but judges may penalize small task count. Dataset quality is 50% of the rubric.
- **Action**: Fix the search scripts above, generate more candidates, promote the best to `tasks_seed_v0/`, regenerate freeze manifests and results.
- **Families to prioritize**: Selector-divergence and control are thinnest relative to the search script yield.

### 5. Create a public Kaggle notebook
- **Why**: Competition says notebooks are optional but strengthening. A visual demonstration of output entropy, margin divergence, and selector disagreement would be compelling.
- **Action**: Create a notebook that loads tasks, runs M0–M4, and visualizes the key effects.

### 6. Evaluate with an external model
- **Why**: All current results are from the repository's own solver. Judges may question whether the benchmark is solver-dependent.
- **Action**: Run a frontier LLM (GPT-4, Claude, Gemini) on the benchmark tasks and report results. This would demonstrate the benchmark measures a general capability, not just solver quirks.

---

## 🟢 Polish

### 7. Proofread all docs for remaining staleness
- All major docs have been updated to reflect current 55-task state with `proven_strongly` verdict.
- Do a final pass to catch any remaining references to "pilot", "incomplete", "inconclusive", or stale task counts.

### 8. Fix EPISTEMIC_SOVEREIGNTY.md duplicate paragraph
- Line 53–54 has a duplicated paragraph (two versions of the same sentence about epistemic sovereignty and accountability).
- Minor but looks sloppy.

### 9. Update REFERENCES.md
- Current references section is skeletal and notes "malformed URLs".
- Add proper citations: DeepMind cognitive framework paper, ARC original paper (Chollet), Kaggle competition page, Dempster-Shafer theory if referenced.

### 10. Update AFFILIATIONS_AND_DISCLOSURES.md
- "Fill in the actual submitting author names on Kaggle" placeholder is still there.
- Fill in real author info before submission.

---

## Current State Summary

| Item | Status |
| --- | --- |
| Benchmark tasks | ✅ 55 tasks, 4 families |
| Quality gates | ✅ All passing (frozen & native) |
| Methodology | ✅ `valid` |
| Verdict | ✅ `proven_strongly`, `high` conviction |
| Freeze manifests | ✅ SHA-256 pre-committed |
| Blind holdout | ✅ 25 tasks, family-balanced |
| Results reports | ✅ Frozen, native, causal, efficiency, attribution, verdict |
| Documents | ✅ Updated to reflect current state |
| License | ✅ MIT License committed |
| Kaggle format | ❌ **Not verified** |
| Scale (100+ tasks) | ⚠️ Optional but recommended |
| External model eval | ⚠️ Optional but recommended |
| Public notebook | ⚠️ Optional |

---

## Adversarial Audit — Judge's Perspective

*Written as a hostile reviewer who wants to find every reason to rank this entry lower.*

---

### ATTACK 1: "55 tasks is pathetically small"

Dataset quality is **50% of the rubric**. Fifty-five tasks is not a dataset — it's a proof of concept. Any competitor who submits 500+ tasks with clean construction will dominate this axis regardless of whether their benchmark concept is as sophisticated. The "mechanism-focused" defense is an argument, not evidence that judges will accept it. Many won't.

**Severity**: High. This is the single most likely reason the entry finishes mid-pack.

**Mitigation**: Scale to 100+ before submission. The authoring pipeline and search scripts exist. Fix the broken search scripts (selector: 0/4000, control: 0/5000) and grind out candidates.

---

### ATTACK 2: "Your best method doesn't actually win overall"

M3 overall frozen: 0.764. M0 overall frozen: 0.782. **The metacognitive selector is worse than the baseline in aggregate.** Any judge who glances at the overall numbers without reading family breakdowns will conclude the method doesn't work. "It works on the families designed to test it but not overall" sounds like p-hacking.

**Severity**: High. The entry needs to preempt this reading aggressively in the writeup, or it will be dismissed as a failed method wrapped in a benchmark.

**Mitigation**: Already partially handled — the writeup and results honestly report this. But the narrative needs to be sharper: the benchmark's *point* is that no single selector dominates all families, and a metacognitively competent system should know *when* to apply each strategy. The overall number is intentionally not the metric of interest — family-specific mechanism exercise is.

---

### ATTACK 3: "All results come from your own solver"

No external model has been evaluated. Judges can reasonably ask: does this benchmark measure metacognition, or does it measure quirks of your particular hypothesis-generation pipeline? If GPT-4 or Gemini were run on these tasks, would the selector-divergence pattern replicate?

**Severity**: Medium-high. This is not fatal — plenty of benchmark papers use their own evaluation pipeline — but it weakens the "general metacognition benchmark" claim.

**Mitigation**: Run at least one frontier LLM on the benchmark before submission. Even a partial evaluation would address this.

---

### ATTACK 4: "No license means you literally cannot submit"

The competition rules explicitly require open-source licensing for winning entries. There is no LICENSE file in the repository. This is not a weakness — it is a disqualification vector.

**Severity**: Critical (binary). Either you add one or you can't win.

**Mitigation**: MIT or Apache-2.0, committed to the repo root. 30 seconds.

---

### ATTACK 5: "The diversity-sensitive family is suspiciously homogeneous"

13 of 15 diversity-sensitive tasks are `diversity_sensitive_crop_consensus_*`. That's not 15 diverse tasks — that's one task template instantiated 13 times with different grid data. A hostile reviewer will argue this inflates the family count without adding genuine diversity of reasoning challenge.

**Severity**: Medium. The tasks do have different grid content and the solver produces genuinely different hypothesis pools, but the transform family is monotonic. This is a legitimate critique.

**Mitigation**: Add diversity-sensitive tasks with non-crop transforms (translate, symmetry, color-map consensus variants). The search scripts can generate these.

---

### ATTACK 6: "The refinement-composition family is also template-heavy"

All 14 refinement-composition tasks are `refinement_composition_[symmetry]_crop_*`. Same pattern: one composition template (symmetry + crop) instantiated with different symmetry operations and grid data. Where are the multi-step compositions that don't involve crop?

**Severity**: Medium. Same concern as Attack 5 — the benchmark claims four distinct families but two of them are internally repetitive.

**Mitigation**: Author refinement-composition tasks that compose different transform pairs (e.g., color-map + translate, largest-object + symmetry).

---

### ATTACK 7: "The frozen/native distinction is self-serving"

Frozen evaluation holds the candidate pool fixed. This is presented as a methodological virtue (isolating selector effects). But it also means the benchmark is measuring selector quality on a pool generated by the author's own solver. If the pool were generated differently, the selector effects might vanish.

**Severity**: Low-medium. This is a real methodological concern but standard in ablation studies. The native evaluation partially addresses it.

**Mitigation**: The writeup already explains this. No additional action needed unless an external solver evaluation is added.

---

### ATTACK 8: "The writeup is too long and internally referential"

There are 15+ markdown files in the submission directory. Judges will not read all of them. If the Kaggle Writeup and Kaggle Benchmark docs don't stand alone, the supporting docs don't matter. The EPISTEMIC_SOVEREIGNTY.md, while interesting, is a philosophical essay that a benchmark competition judge will probably skip.

**Severity**: Low-medium. Not a technical weakness, but a presentation risk.

**Mitigation**: Ensure KAGGLE_WRITEUP.md and KAGGLE_BENCHMARK.md are self-contained and compelling without requiring judges to read any other document.

---

### ATTACK 9: "McNemar p = 0.0005 on 15 tasks is borderline"

The p-value looks strong, but it's computed on 15 tasks with a 14-0 discordant pair count. With such small n, the test has limited statistical power and the result is fragile — add 3 tasks where M3 fails and the significance collapses.

**Severity**: Low-medium. The effect size is enormous (1/15 → 15/15) which compensates, but the raw n is small.

**Mitigation**: Scale the diversity-sensitive family to 25+ tasks. This would make the statistical claim ironclad.

---

### ATTACK 10: "M4 is worse than M3 on every family except refinement-composition"

M4 (margin-gated refinement) is presented as the culmination of the method stack, but it underperforms M3 on diversity-sensitive tasks (4/15 vs 15/15) and ties on selector-divergence (9/14 vs 9/14). The only family where M4 beats M3 is refinement-composition (12/14 vs 6/14). The efficiency verdict is `inconclusive`. What exactly does M4 contribute?

**Severity**: Medium. This doesn't hurt the benchmark's metacognition claim (that's M2/M3), but it weakens the narrative that the full method stack is coherent.

**Mitigation**: Be explicit that M4 is an experimental efficiency mechanism, not a general improvement. The benchmark already reports this honestly; the writeup should not oversell M4.

---

### Summary: Judge's ranking prediction

| Dimension | Likely score | Notes |
| --- | --- | --- |
| Dataset quality (50%) | Medium | 55 tasks, clean construction, exact answers, but small and template-heavy |
| Technical details | High | Genuine methodology with quality gates, causal analysis, falsification |
| Results / insights | High | Real findings with honest negative results |
| Novelty | High | Output-level metacognition angle is well-differentiated |
| Presentation | Medium | Too many docs, writeup needs to stand alone |

**Overall prediction**: Strong niche entry, likely top-third but not winner unless scale and external validation are added before the deadline. The idea is better than most entries. The execution is rigorous. The dataset is too small.
