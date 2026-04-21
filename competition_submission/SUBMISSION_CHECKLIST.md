# Submission Checklist

## Required by the competition spec

- [x] primary Kaggle writeup draft prepared
- [x] benchmark attachment draft prepared
- [x] dataset section written
- [x] technical details section written
- [x] results / insights / conclusions section written
- [x] affiliations / disclosures section written
- [x] references section written
- [x] candid opinion memo included

## Still required before an actual Kaggle submission

- [x] package a concrete benchmark dataset / task suite (303 tasks, 6 families)
- [x] define split manifests (all, dev, regression, blind_holdout_v5, blind_holdout_v6_balanced)
- [x] define a mechanism-family manifest
- [x] generate freeze manifests with SHA-256 pre-commitment
- [x] run the solver on the benchmark and capture results
- [x] produce empirical tables and conclusions (see RESULTS_INSIGHTS_CONCLUSIONS.md)
- [x] pass all six family-level quality gates (6 families, not 4)
- [x] achieve `proven_strongly` verdict (seed pilot)
- [x] add an explicit repository license (MIT License committed)
- [x] reconcile all writeup docs to use verified h200_final.csv numbers
- [x] fill in author name and affiliation in AFFILIATIONS_AND_DISCLOSURES.md
- [x] add proper citations to REFERENCES.md
- [ ] verify exact Kaggle Benchmark attachment format on the live page
- [ ] verify daily submission cap on the live page
- [ ] verify team-size and team-merger constraints on the live page
- [ ] prepare and upload the actual Kaggle Benchmark attachment artifact
- [x] scale benchmark to 300+ tasks (303 tasks, Golden Suite complete)
- [x] optionally: create a public Kaggle notebook demonstration

## Recommendation

The benchmark is methodologically complete. All writeup documents are internally consistent.
The hard remaining blocker is verifying Kaggle's Benchmark attachment format and
performing the actual upload. Do this on the live competition page before April 16.
