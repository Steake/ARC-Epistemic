---
title: ARC-Epistemic v2 Benchmark Data Specification
version: 1.0
date_created: 2026-03-28
owner: Antigravity
tags: [data, benchmark, epistemic, arc]
---

# Introduction

This specification defines the formal requirements for the ARC-Epistemic v2 Benchmark Suite. The benchmark is designed to measure a model's "Competence Gap"—the difference between its ability to generate correct hypotheses and its ability to select the correct output under uncertainty.

## 1. Purpose & Scope

The purpose of this document is to ensure that all tasks in the 1000-task benchmark suite conform to the "epistemically clean methodology" by triggering specific cognitive bottlenecks (divergence, refinement, diversity).

## 2. Definitions

- **M0**: Single-best point estimate (baseline).
- **M2**: Output-mass selector (aggregates hypotheses by output grid).
- **M3**: Diversity-aware output selector (reranks based on hypothesis diversity).
- **Tier 1/2/3**: Difficulty levels based on the number of training examples (1, 2, or 3).
- **Selector Divergence**: When M0 and M2 select different output grids for the same test input.

## 3. Requirements, Constraints & Guidelines

### 3.1 Family-Specific Requirements
- **REQ-SEL-001**: Tasks in the `selector_divergence` family MUST show disagreement between M0 (the single best hypothesis) and M2 (the output with the highest mass) during native evaluation.
- **REQ-DIV-001**: Tasks in the `diversity_sensitive` family MUST show a correctness "lift" where M3 solves the task but M2 (and usually M0) fails.
- **REQ-REF-001**: Tasks in the `refinement_composition` family MUST require at least one step of refinement from the broad hypothesis pool to achieve a correct answer.
- **REQ-CON-001**: Tasks in the `control` family MUST show identical performance across M0, M2, and M3 (Zero divergence).
- **REQ-HD-001**: Each family MUST be represented by a minimum of 50 tasks (Manual) or 75 tasks per tier (Searchable).

### 3.2 Global Constraints
- **CON-STRAT-001**: The benchmark MUST be stratified into Tiers 1, 2, and 3.
- **CON-SIZE-001**: The total benchmark size MUST be exactly 1000 tasks.
- **CON-UNIQUE-001**: Every task in the benchmark MUST have a unique `train+test` grid hash.

## 4. Interfaces & Data Contracts

Each task MUST be a JSON file conforming to the standard ARC format but with an additional `task_id` and optional metadata in the `golden` field.

## 5. Acceptance Criteria

- **AC-001**: A task is "Epistemically Clean" if it satisfies its family's `REQ-XXX-001` during a Native solver run.
- **AC-002**: The suite is "Valid" only if 100% of tasks pass their family-specific acceptance tests.

## 6. Test Automation Strategy

Certification will be performed by `audit_final_benchmark.py`, which iterates over the suite and calculates the "Divergence Profile" for every task.

## 10. Validation Criteria

A final `REPORTS/CERTIFICATION_V2.md` will be generated, mapping every task to its respective REQ-ID and confirming compliance.
