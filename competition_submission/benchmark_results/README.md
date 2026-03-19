# Benchmark Results

This directory stores empirical outputs for the concrete benchmark package rather than leaving the competition entry at the level of narrative only.

## Current scope

The current result set is for `seed_v0`, an eighteen-task seed benchmark packaged in `competition_submission/benchmark_package/`.

The generated result set now includes:

- frozen and native experiment outputs
- quality-gate reports
- verdict reports
- causal and efficiency reports
- task-level attribution
- a short interpretation note

## Why this matters

One of the major weaknesses called out in `OPINION.md` was that the repository had result logic but no actual benchmark results attached. This directory fixes that for the pilot benchmark.

## Limit

The current results are useful for proving the benchmark pipeline is real and that the selector-divergence family is meaningfully exercised. They are not, by themselves, sufficient competition evidence because the remaining families are still underpowered.
