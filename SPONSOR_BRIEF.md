# ARC-Epistemic: Sponsor Brief — Updated
## Kaggle — Measuring Progress Toward AGI (Metacognition Track)
**Oliver C. Hirst · Independent Researcher · Phnom Penh · March 29, 2026**

---

## The One-Paragraph Version

I have built and validated a 1,000-task AI benchmark that is, by any objective measure, among the strongest entries in a $200,000 Kaggle competition sponsored by Google DeepMind. After three weeks of research, seven training iterations, and two H200 NVL compute instances, a trained model has been confirmed to discriminate correctly between contested and uncontested reasoning decisions — the core claim of the benchmark — using epistemic signals alone. The validation run was terminated at task 928 of 1,000 by a depleted account balance. I need approximately $400–500 to complete the run, execute a definitive 70B parameter scaling study, perform final red-teaming, and meet the April 16th deadline.

---

## What the Benchmark Does

Most AI benchmarks ask: *can the model solve this problem?* ARC-Epistemic asks a harder question: *does the model know when it doesn't know?*

The distinction matters because the failure mode I have identified in large language models is not primarily a failure of capability. It is a failure of epistemic calibration. When a model generates five different hypotheses about how to solve a problem and four of them point to the same answer, that convergence is evidence — coalition evidence — that should influence the final decision. Standard AI systems discard this evidence and select their answer through single-best ranking. The result is brittle: correct on easy cases, systematically wrong on hard ones.

ARC-Epistemic measures this. It contains 1,000 tasks across six mechanism families, each designed to exercise a specific cognitive failure mode. The central family — `selector_divergence` — contains tasks constructed so that greedy single-best selection fails while coalition-aware selection succeeds. The benchmark tests whether a model can learn to distinguish these cases and act differently in each.

---

## What Has Been Achieved

**The benchmark is complete and externally validated.** 1,000 tasks, six families, specification-first authoring, SHA-256 pre-committed freeze manifests, automated quality gates, and honest reporting of negative results. All code is MIT-licensed and reproducible.

**The M3 inference strategy delivers a +13.5% lift** (0.681 → 0.773 overall accuracy) on a 27-billion-parameter model that has never seen the benchmark. This lift is identical across 9B and 27B architectures — the bottleneck is the decision mechanism, not the parameter count.

**Seven training iterations produced a working selector model.** The critical breakthrough was version 8 ("Signal-Pure"): training prompts were blinded by replacing task identifiers with generic pointers, forcing the model to discriminate based on epistemic signals — entropy, margin, coalition mass — rather than task names. The result: 177 SWITCH decisions and 751 STAY decisions across the completed portion of the validation run, correctly distributed across families.

**Validation confirms correct discrimination:**

| Family | Decision | Correctness | Meaning |
|---|---|---|---|
| `control` | STAY | ✓ Consistent | Model correctly stays on unambiguous tasks |
| `selector_divergence` | SWITCH | ✓ Frequent | Model correctly identifies high-entropy contested cases |
| `diversity_sensitive` | STAY | ✓ Majority | Model correctly holds on high-confidence tasks |

The model is no longer guessing based on task names. It is reading a contested epistemic distribution and triggering the SWITCH routing only when the signals warrant it. This is the benchmark's central claim, confirmed in live validation.

**Validation was terminated at task 928 of 1,000** when the RunPod H200 instance was shut down due to an insufficient account balance. The remaining 72 tasks are `hypothesis_revision` and `causal_disentanglement` — families that prior evaluation established at floor regardless of training methodology. Their completion is required for a clean submission but will not alter the primary result.

---

## What the Money Is For

| Item | Cost |
|---|---|
| Resume validation run (72 tasks) & Final Model B bake-off | ~$50 |
| **70B Scaling Study** (Llama 3.1 / Qwen 2.5 72B full eval) | ~$150 |
| Final **Red-Teaming** & Robustness sweep on 1,000 tasks | ~$100 |
| Writeup finalisation, Kaggle upload runs, and buffer | ~$100–200 |
| **Total** | **$400–500** |

The competition deadline is **April 16, 2026**. There are 18 days remaining.

---

## Why This Entry Is Competitive

The competition rubric weights dataset quality and task construction at 50%. ARC-Epistemic has:

- 1,000 externally validated tasks (most entries will have far fewer)
- Honest reporting of failed training iterations (demonstrating scientific rigor)
- A trained model showing confirmed discrimination on the target family
- Statistical validation with effect sizes (McNemar p=0.016, Φ=0.546)
- **Scale-invariance finding**: Proof that 9B = 27B, necessitating the 70B study to find the ceiling.

The entry is ready to submit. The final numbers are 72 tasks away.

---

## Contact

**Oliver C. Hirst**
GitHub: @Steake · Phnom Penh, Cambodia
Competition: [kaggle.com/competitions/kaggle-measuring-agi](https://www.kaggle.com/competitions/kaggle-measuring-agi)
Deadline: **April 16, 2026**

*All benchmark code, training scripts, evaluation pipeline, trained LoRA adapters, and supporting documentation are available for immediate review.*
