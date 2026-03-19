# ARC Epistemic Solver Final Export

## What this export is

This directory is a frozen handoff bundle for the current checked-in state of the ARC solver repository. It packages the available source, minimal operator instructions, audit metadata, and an explicit statement of what is and is not supported by the repository contents.

## What question this project answers

The implemented method asks whether an ARC solver should decide only by ranking individual latent hypotheses, or whether it should instead aggregate evidence at the level of candidate outputs, then optionally favor output coalitions supported by diverse hypothesis families and use output contestation to gate refinement.

## Where the final verdict lives

The export-level verdict is stated in `RESULTS_AND_VERDICTS.md` and constrained by `LIMITATIONS_AND_NEGATIVE_RESULTS.md`.

Important: the thesis-facing report artifacts requested by the handoff brief are not present in the current repository state. No checked-in `reports/` directory, no benchmark manifests, and no split files were available at export time. The verdict in this export is therefore limited to what can be established from source code, repository state, and the files actually present.

## How to reproduce the key results

There are two different reproducibility scopes:

1. **Code-path reproduction that is supported now**
   - install Python and NumPy
   - run the CLI on ARC-format JSON tasks
   - run the export integrity test

2. **Benchmark-verdict reproduction requested by the brief**
   - not currently reproducible from this repository alone
   - missing inputs include benchmark fixtures, split manifests, freeze manifests, and the final checked-in report set

See `REPRODUCIBILITY.md` and `RUNBOOK.md`.

## Main limitations

- no top-level `README.md` was present
- no `TESTING.md` was present
- none of the requested thesis-facing report files were present
- no benchmark fixtures or split manifests were present
- no freeze-manifest artifacts were present
- no checked-in unittest suite existed before this export pass
- the active Python environment at export time did not have NumPy installed, so solver execution was not validated end-to-end in this environment

## Sealed benchmark manifests

The brief asked for sealed benchmark manifests, especially for `blind_holdout_v5`. No such artifacts were present in the repository. The `manifests/` directory in this export contains an explicit availability note rather than fabricated manifests.
