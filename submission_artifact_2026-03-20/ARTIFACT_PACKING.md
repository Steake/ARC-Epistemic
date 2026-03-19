# Submission Artifact Packing

This directory is prepared as a self-contained submission artifact.

## Contents

- Core submission documents
- `benchmark_package/` (tasks, manifests, schema, scripts, splits)
- `benchmark_results/` (generated result artifacts)
- `license_materials/` (license decision and release checklist)
- `FILES_MANIFEST.txt` (deterministic file inventory)
- `SHA256SUMS.txt` (SHA-256 checksums for integrity verification)

## Create gzip tarball

From the repository root:

```bash
tar -czf submission_artifact_2026-03-20.tar.gz submission_artifact_2026-03-20
```

## Verify checksums after extraction

From inside the extracted artifact directory:

```bash
shasum -a 256 -c SHA256SUMS.txt
```

## Notes

- This package intentionally excludes workspace internals and caches.
- If you revise any file in this directory, regenerate `SHA256SUMS.txt`.
