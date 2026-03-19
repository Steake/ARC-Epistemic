# Reproducibility

## What is reproducible from this repository alone

The current repository snapshot supports reproducibility of:

- source inspection
- CLI invocation structure
- export bundle integrity
- static repository state at export time

It does **not** fully support reproduction of the requested benchmark verdict because the benchmark fixtures, split manifests, freeze manifests, and thesis-facing reports are absent.

## Environment assumptions

Observed export-time environment:

- OS: macOS
- Python: `/usr/local/bin/python3`
- Python version reported by tooling: `3.14.2`
- third-party dependency required by the solver: NumPy

No `requirements.txt`, `pyproject.toml`, or other environment lock file was present.

## Install steps

From the parent directory of the repository:

1. ensure Python 3 is available
2. install NumPy into the active environment

Example:

- `cd /Users/oli/Documents/Oli Works`
- `/usr/local/bin/python3 -m pip install numpy`

## Run the export integrity test

From the repository root:

- `/usr/local/bin/python3 -m unittest -v tests.test_final_export_bundle`

Expected result after this export pass:

- the test should pass and confirm the required export files, manifest, checksums, and archive are present

## Run the solver on an ARC JSON task

Because the package name is `arc_epistemic`, run from the parent directory of the repository:

- `cd /Users/oli/Documents/Oli Works`
- `/usr/local/bin/python3 -m arc_epistemic.main --input path/to/task.json --output path/to/submission.json`

The input can be either:

- a single ARC task JSON with `train` and `test`
- a mapping of task ids to ARC task payloads

## Regenerate the final benchmark artifacts

Not reproducible from this repository alone.

Missing required inputs:

- fixture task directory
- split files under `data/splits`
- family manifest for the blind holdout benchmark
- previously checked-in report destinations

## Validate freeze manifests

Not reproducible from this repository alone because no split payloads or manifest JSON files are present.

What the code expects once those artifacts exist:

- canonical JSON hashing of the split payload
- canonical JSON hashing of the family manifest
- a recorded `freeze_manifest_hash` carried through frozen and native summaries

## Expected key artifact outputs in this export

Available now:

- `FILE_MANIFEST.json`
- `checksums.sha256`
- `metadata/export_metadata.json`
- `archive/final_export.zip`
- `tests/test_final_export_bundle.py`

Unavailable from current repo state:

- thesis-facing benchmark result reports
- freeze-manifest JSON artifacts
- split membership files
