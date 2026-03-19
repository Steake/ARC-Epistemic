# Task Authoring Template

Use this template when adding or revising tasks in `tasks_seed_v0/` or any later benchmark release.

This template is intentionally specification-first. Fill it out before relying on solver behavior.

## 1. Task identity

- proposed `task_id`:
- intended family: `control` / `selector_divergence` / `diversity_sensitive` / `refinement_composition`
- proposed split targets:
- author/date:

## 2. Human-readable task spec

Describe the task without mentioning current solver outputs.

- transformation rule:
- what makes the output exact and mechanically checkable:
- why the rule is learnable from the train pairs:
- likely alternative rule or output class, if any:
- why this belongs to the chosen family:

## 3. Family intent

### If `control`

- why should all selectors agree:
- what source of accidental ambiguity was removed:

### If `selector_divergence`

- what makes `M0→M2` disagreement plausible:
- why output-level coalition support should help:

### If `diversity_sensitive`

- what makes `M2→M3` disagreement plausible:
- why diversity should help select the correct output:

### If `refinement_composition`

- what composition or refinement pressure exists:
- why this is not just arbitrary search inflation:

## 4. Fixture design notes

- train example count:
- test example count:
- shape constraints:
- color/object constraints:
- anti-shortcut notes:

## 5. Expected artifact entries

### Task file checklist

- [ ] add JSON fixture under `tasks_seed_v0/`
- [ ] include `task_id`
- [ ] include `train`
- [ ] include `test`
- [ ] include `golden.expected_test_outputs`
- [ ] include `golden.ranking_prefix`
- [ ] include `golden.notes`
- [ ] include `golden.expect_exact`

### Manifest checklist

- [ ] add task to `family_manifest.seed_v0.json`
- [ ] confirm declared family matches authored intent
- [ ] document any benchmark notes needed for audit

### Split checklist

- [ ] add to `all`
- [ ] assign to `dev`, `regression`, or holdout intentionally
- [ ] preserve family balance where possible

## 6. Validation checklist

### Structural

- [ ] task schema passes
- [ ] benchmark validation script passes
- [ ] split references are consistent
- [ ] manifest references are consistent

### Mechanism

- [ ] task behaves as intended in frozen mode
- [ ] task behaves acceptably in native mode
- [ ] no unintended contamination of `control`
- [ ] family-level quality remains valid after inclusion
- [ ] overall benchmark validity remains acceptable after inclusion

## 7. Decision log

- status: accept / revise / reject
- rationale:
- follow-up needed:

## 8. Freeze discipline

Before thesis-facing evaluation:

- [ ] generate freeze manifests
- [ ] avoid invisible post-freeze edits
- [ ] if edited after freeze, treat as a new benchmark revision

## Minimal JSON skeleton

```json
{
  "task_id": "replace_me",
  "train": [
    {
      "input": [[0]],
      "output": [[0]]
    }
  ],
  "test": [
    {
      "input": [[0]]
    }
  ],
  "golden": {
    "expected_test_outputs": [
      [[0]]
    ],
    "ranking_prefix": ["identity"],
    "notes": "Replace with task-specific notes.",
    "expect_exact": true,
    "failure_tags": []
  }
}
```

## Usage rule

If a task only looks good because the current solver happens to like it, do not add it until it can be justified from the authored task specification itself.
