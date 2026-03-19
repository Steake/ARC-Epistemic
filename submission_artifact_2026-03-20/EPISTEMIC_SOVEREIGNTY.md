# Epistemic Sovereignty and Metacognitive Co-Agency

## A philosophical account of how this benchmark was built

This document describes the development method behind `arc_epistemic_seed_v0` — not the plumbing, but the governing convictions that kept the plumbing honest.

Two ideas do the heavy lifting: **epistemic sovereignty** and **co-agency**. They march together, but they are not interchangeable.

---

## Epistemic sovereignty

Epistemic sovereignty means this: **operator-class minds own their inferences**. They decide what follows, what counts as evidence, what remains uncertain, and what must be withheld until proof arrives.

In this project, operator-class minds include the human author and the machine reasoner. Sovereignty is not priesthood. It is not “the human has the only truth.” It is the refusal to drag either operator into compulsory obedience.

When a machine reasoner helps build a benchmark, two corruptions appear on cue:

1. Human abdication: “the model said it, therefore it is so.”
2. Human domination: “the model may compute, but may not think.”

Both are epistemic degeneracy. Both are rejected without ceremony.

### Pre-commitment trumps retroactive decree
- The mechanism families (control, selector divergence, diversity-sensitive, refinement-composition) are pre-committed design categories with explicit exercise conditions.
- The quality gates are pre-declared thresholds, not patterns selected after conveniently seeing outcomes.
- The verdict taxonomy (`proven_strongly`, `suggestive`, `inconclusive`, `falsified`) explicitly includes the possibility that the thesis is wrong.

### No unilateral truth decrees, from any operator.

- Task labels are declared in the manifest *before* the solver evaluates them, not extracted from solver behavior.
- If a task was designed to exercise selector divergence but the solver does not produce the expected disagreement, the task is revised or removed — the label is not rewritten to cosmetically match the run.
- The solver is not an oracle, but neither is it a puppet. Its outputs are first-class evidence, generated via an autonomous reasoning process, and treated accordingly.

### Falsifiability is foundational

- The benchmark's own quality gates can produce `valid: no` for any family.
- The verdict can read `falsified`.
- There is no pathway through the evaluation pipeline that is guaranteed to produce a positive result.
- This is what makes a positive result meaningful: the system was fully capable of saying no, and sometimes did.

### Every operator can be wrong

Epistemic sovereignty does not confer infallibility. It means accountability. Should the benchmark fail, the failure is discretely attributable: human assumptions, machine assumptions, or their shared epistemic interactions. There is, of course, no mysticism. No laundering of error. No concocted alibi.

---

## Metacognitive co-agency

Co-agency is the principle that the AI SWE agent is an operator-class collaborator in the development process — not a code generator, not an autocomplete engine, and most certainly not a passive instrument.

The development process was a sustained collaboration between a human author and AI coding agents via GitHub Copilot, using multiple underlying models across sessions (including Claude, GPT-5.4, and Mixtral). The collaboration was not incidental; it was purposeful, deliberate, and architectural.

### What co-agency looked like in practice

**Task authoring**: The human acted as the philosophical-epistemological root: he specified the mechanism family, reasoned about the intended ambiguity source, and defined the transform class. The agent designed the specific grid examples, verified the mathematical properties (symmetry, divergence conditions), and identified edge cases the human had not considered. Both engaged in co-authorship within a shared epistemic manifold throughout.

**Specification-first discipline**: The agent understood and enforced the anti-reverse-fit protocol. When expanding families, the agent would first survey existing coverage gaps, then design tasks to fill them — not by mining solver failures, but by reasoning about which transform classes and ambiguity structures were underrepresented.

**Quality engineering**: The agent authored validation scripts, freeze-manifest generators, and the full evaluation pipeline. These are not trivial utilities — they encode the methodology's core logic. The agent did not just implement what was specified; it identified structural problems (manifest inconsistencies, control contamination, split imbalances) and proposed solutions. Both parties discussed these at length before implementation.
 
**Intellectual honesty**: When the benchmark regressed from `valid` to `methodologically_inconclusive` after scaling from 41 to 51 tasks, the agent diagnosed the cause (a control task introducing unexpected M2→M3 disagreement), proposed the fix (reauthor the task with denser rectangular grids), and validated the repair. The machine operator did not suggest ignoring the regression or weakening the quality gate.

### What co-agency does not mean

Co-agency does not mean absence of rules. Governance still exists (manifest contracts, quality gates, freeze discipline). But within those rules, operator agents are expected to reason, challenge, and diagnose — never to perform docile transcription.

Co-agency does not mean the agent is credited as a co-author. The agent is a tool with genuine capability, and acknowledging that capability honestly is more respectful than either pretending it does not exist or anthropomorphizing the operator-mind of the machine.

Co-agency does not mean the agent is always right. Many of the agent's initial proposals were revised or rejected. The value of co-agency is not in the hit rate of first proposals but in the quality of this shared epistemic, collaborative refinement process.

---

## How epistemic sovereignty and co-agency relate

They are in productive tension.

Epistemic sovereignty says: each operator-class mind can reason for itself under uncertainty. Co-agency says: those independent reasoners work in disciplined collaboration.

The tension is productive because each principle corners the failure mode of the other:

- Without epistemic sovereignty, co-agency degenerates into **domination** — one operator (human or machine) collapses the other into compliance.
- Without co-agency, epistemic sovereignty degenerates into **fragmentation** — parallel reasoners without integration, producing incompatible claims.

The workable equilibrium is straightforward: independent inference, explicit disagreement, disciplined reconciliation. No throne. No ventriloquism. No polite fraud.

---

## Why this matters for the benchmark

The benchmark is about metacognition — about whether a system can know when it does not know.

The development methodology is itself a form of metacognition. The operator stack must know what is known (the thesis, the mechanism families, the falsifiability requirement) and what is not known (whether specific grid examples actually produce the intended ambiguity, whether the quality gates will pass, whether scaling will regress).

The AI agent must operate within its epistemic boundaries — it can verify, generate, and reason under uncertainty, but it cannot dissolve protocol commitments (pre-committed labels, frozen manifests, falsifiable gates). The contribution is not obedience; it is constrained autonomy with evidentiary consequences.

This is not a general philosophy of AI development. It is a specific account of how this benchmark was built, and why the artifact has the properties it has:

- **Specification-first authoring** exists because epistemic sovereignty requires that task definitions precede solver evaluation.
- **Quality gates that can falsify** exist because sovereignty means accepting that the thesis might be wrong.
- **Systematic coverage expansion** exists because co-agency means operator-class minds can identify structural gaps that a single perspective would miss.
- **Anti-reverse-fit protocol** exists because the tension between sovereignty and agency must be managed explicitly, or the benchmark will silently optimize for the system that helped build it.

---

## Practical implications

For anyone attempting to reproduce, extend, or evaluate this benchmark:

1. **Tasks are not solver outputs.** They are pre-committed constructions validated by a solver. If you change the solver, the tasks should still be valid. If they are not, the task construction is flawed — not the new solver.

2. **Labels are pre-committed.** Family assignments are frozen before evaluation. If evaluation finds that a task labeled `selector_divergence` does not actually produce selector divergence, that is critical diagnostic information — but it does not retroactively change the label.

3. **The verdict machinery is designed to say no.** If you run the evaluation pipeline and get `falsified`, that is the system working correctly, not malfunctioning. The benchmark's credibility depends on the real possibility of a negative result.

4. **The AI agent's contributions are documented, not hidden.** The collaboration is part of the methodology, not an embarrassment to be minimized. Hiding the agent's role would itself be an epistemic sovereignty violation — it would misrepresent how knowledge was produced across operator-class minds.

---

## A note on philosophically driven development

This project does not use the term "philosophical driven development" as marketing varnish. It uses it literally.

The benchmark's architecture follows from philosophical commitments:

| Commitment | Architectural consequence |
| --- | --- |
| Knowledge requires falsifiability | Quality gates can produce `falsified` |
| Authority requires accountability | Pre-committed labels, explicit audit trail |
| Measurement requires independence | Specification-first, not solver-first |
| Collaboration requires honesty | Agent contributions documented, not hidden |
| Scale requires discipline | Anti-reverse-fit protocol, freeze-before-evaluate |

Every design decision traces back to a philosophical position. The philosophy is not decorative. It is load-bearing, and it carries the full weight of the claims.

---

*This document accompanies the `arc_epistemic_seed_v0` benchmark release.*
*Oliver C. Hirst, March 2026*
