# Open Source Decision Matrix

## Goal

Choose a repository license that is compatible with the competition strategy and the owner's actual intent.

## Option 1: MIT

Best when:

- simplicity matters
- permissive reuse is acceptable
- patent language is not a priority

Tradeoff:

- very permissive
- minimal legal structure beyond notice preservation

## Option 2: Apache-2.0

Best when:

- permissive reuse is acceptable
- clearer patent terms are desired
- the project may be reused commercially or broadly

Tradeoff:

- more text and obligations than MIT
- still permissive

## Option 3: Separate treatment for code and benchmark data

Best when:

- code and task data have different reuse goals
- the competition submission may require broader openness for winning artifacts
- you want to license code conventionally while handling benchmark materials differently

Tradeoff:

- more administrative care
- clearer but more complex release structure

## Recommendation for this repository

If the intent is to maximize Kaggle usability quickly, a permissive code license plus explicit benchmark-data terms is the cleanest operational path.

## Decision rule

- choose **MIT** for speed and simplicity
- choose **Apache-2.0** for stronger patent clarity
- choose **split code/data treatment** if benchmark release conditions differ from code reuse intent
