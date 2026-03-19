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

- [x] package a concrete benchmark dataset / task suite (55 tasks, 4 families)
- [x] define split manifests (all, dev, regression, blind_holdout_v5, blind_holdout_v6_balanced)
- [x] define a mechanism-family manifest
- [x] generate freeze manifests with SHA-256 pre-commitment
- [x] run the solver on the benchmark and capture results
- [x] produce empirical tables and conclusions (see RESULTS_INSIGHTS_CONCLUSIONS.md)
- [x] pass all four family-level quality gates
- [x] achieve `proven_strongly` verdict
- [x] add an explicit repository license (MIT License committed)
- [ ] verify exact Kaggle Benchmark attachment format on the live page
- [ ] verify daily submission cap on the live page
- [ ] verify team-size and team-merger constraints on the live page
- [ ] prepare and upload the actual Kaggle Benchmark attachment artifact
- [ ] optionally: scale benchmark beyond 55 tasks
- [ ] optionally: create a public Kaggle notebook demonstration

## Recommendation

The benchmark is methodologically complete and passes all its own gates. The hard blocker is licensing. The remaining items are formatting and optional scale-up. Submit once the license is committed and Kaggle formatting is verified.
