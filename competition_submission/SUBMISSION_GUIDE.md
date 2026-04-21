# Submission Guide — ARC-Epistemic v2
## Kaggle: Measuring Progress Toward AGI — Cognitive Abilities
### Deadline: April 16, 2026

This is your manual checklist. Everything here requires your Kaggle login. Steps are in strict dependency order.

---

## Prerequisites (do these first, takes ~5 min)

1. **Join the competition** if not already joined:
   https://www.kaggle.com/competitions/kaggle-measuring-agi/overview
   → Click "Join Competition"

2. **Verify your Kaggle username** — you'll need it to name your Benchmark later.

---

## Step 1 — Upload `h200_final.csv` as a Kaggle Dataset (~10 min)

The results notebook needs this file available as a Kaggle dataset.

1. Go to https://www.kaggle.com/datasets/new
2. Click "Upload" and drag in `h200_final.csv` (703 rows, root of repo)
3. Name the dataset: **arc-epistemic-results**
4. Set visibility: Public
5. Click "Create"
6. Note the dataset URL — it will be: `kaggle.com/<your-username>/arc-epistemic-results`

---

## Step 2 — Upload `tasks_seed_v0/` as a Kaggle Dataset (~15 min)

The Kaggle Benchmark notebook needs access to the 303 benchmark task JSONs.

1. Go to https://www.kaggle.com/datasets/new
2. Zip `competition_submission/benchmark_package/tasks_seed_v0/` first:
   ```
   cd competition_submission/benchmark_package
   zip -r tasks_seed_v0.zip tasks_seed_v0/
   ```
3. Upload `tasks_seed_v0.zip`
4. Name the dataset: **arc-epistemic-benchmark-tasks**
5. Set visibility: Public
6. Click "Create"

---

## Step 3 — Create the Results Visualization Notebook (~10 min)

1. Go to https://www.kaggle.com/code/new
2. Click "File" → "Import Notebook" → upload `Kaggle_Submission_Final/notebooks/Epistemic_ARC_v2_Results.ipynb`
3. In the notebook session, add the dataset from Step 1:
   - Click "Add Data" (right panel) → search "arc-epistemic-results" → Add
4. Check the data path: cell 2 auto-detects `/kaggle/input/arc-epistemic-results/h200_final.csv`
5. Click "Run All" — verify all 4 charts render without errors
6. Click "Save Version" → "Save & Run All (Commit)"
7. Note the notebook URL

---

## Step 4 — Create the Kaggle Benchmark (~20 min)

This is the mandatory SDK-defined benchmark. You need the `kaggle-benchmarks` Python library (requires Python ≥ 3.11).

**Option A — Run locally (recommended):**
```bash
pip install kaggle-benchmarks
python competition_submission/kaggle_benchmark_notebook.py
```
This will print a benchmark URL: `kaggle.com/benchmarks/<username>/arc-epistemic-v2`

**Option B — Run in a Kaggle notebook (Python ≥ 3.11 kernels):**
1. Create a new notebook at https://www.kaggle.com/code/new
2. Upload `competition_submission/kaggle_benchmark_notebook.py` as a utility script
3. Add both datasets from Steps 1 and 2
4. Run and verify the benchmark is created at `kaggle.com/benchmarks/<username>/arc-epistemic-v2`

**What the benchmark tests:** 6 task families (control, selector_divergence, diversity_sensitive, refinement_composition, hypothesis_revision, causal_disentanglement), evaluated with M0→M3 coalition selector comparison.

---

## Step 5 — Create and Submit the Writeup (~15 min)

1. Go to: https://www.kaggle.com/competitions/kaggle-measuring-agi/writeups/new
2. **Title**: `ARC Epistemic: A Metacognition Benchmark for Output Contestation in Abstract Grid Reasoning`
3. **Cover image**: Upload a cover image (required — Kaggle blocks submission without one).
   - A simple PNG works. Suggested: a 1200×628 image with the benchmark name and a small grid diagram.
   - The `canvas-design` skill in Cowork can generate one if you need it — just ask.
4. **Body**: Copy-paste the full content of `competition_submission/KAGGLE_WRITEUP.md`
   - Word count is 1,499 — safely within the 1,500-word limit.
   - Do NOT paste the markdown headers `# Kaggle Writeup` etc. — just the content sections.
5. **Benchmark attachment**: Paste the URL from Step 4 into the "Kaggle Benchmark" field:
   `https://www.kaggle.com/benchmarks/<your-username>/arc-epistemic-v2`
6. **Optional notebook attachment**: Paste the notebook URL from Step 3
7. Click "Submit"

---

## Step 6 — Verify the submission

After submitting, check:
- [ ] Writeup is visible at `kaggle.com/competitions/kaggle-measuring-agi/writeups`
- [ ] Benchmark link resolves correctly
- [ ] Author name shows as your Kaggle profile name
- [ ] Notebook link opens without errors

---

## Files referenced in this guide

| File | Purpose |
|---|---|
| `h200_final.csv` | Results data (703 tasks) — upload as dataset |
| `competition_submission/benchmark_package/tasks_seed_v0/` | Benchmark task JSONs — upload as dataset |
| `competition_submission/kaggle_benchmark_notebook.py` | SDK benchmark definition — run to create benchmark |
| `Kaggle_Submission_Final/notebooks/Epistemic_ARC_v2_Results.ipynb` | Visualization notebook — import to Kaggle |
| `competition_submission/KAGGLE_WRITEUP.md` | Writeup body (1,499 words) — paste into submission |
| `competition_submission/AFFILIATIONS_AND_DISCLOSURES.md` | Author info for reference |

---

## If anything breaks

- **`kaggle-benchmarks` install fails**: Requires Python ≥ 3.11. Use `pyenv` or a conda env if your system Python is older.
- **Benchmark path not found**: The notebook looks for tasks at `/kaggle/input/arc-epistemic-benchmark-tasks/tasks_seed_v0/`. Make sure the dataset name matches exactly.
- **Word count rejected**: The writeup is 1,499 raw words. If Kaggle still rejects it, remove the "Seed-scale pilot validation" table (saves ~40 words) without losing any core claim.
- **No cover image**: Any PNG will do. Minimum size is typically 100×100px. Even a white square with text works.
