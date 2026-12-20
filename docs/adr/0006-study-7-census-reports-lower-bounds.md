# 0006. The Study 7 census reports lower bounds of the operator's eigenvalues

- Status: accepted
- Date: 2026-12-18
- Deciders: Carlos Ulisses Flores

## Context and problem statement

Study 7 asks what determines the optimum of a linear JEPA head on a frozen text encoder trained on same-image caption pairs of Flickr30k. For features f, the optimum is the top-k generalized eigenvectors of (P, S), with S the covariance of the features and P the symmetrized covariance between paired captions. The generalized eigenvalues are Rayleigh-Ritz values of Li's operator T_s on the span of the centred features, assuming the five captions of an image are conditionally independent and identically distributed given the image.

## Considered options

- Report the restricted spectrum as the spectrum of the operator.
- Report it as lower bounds of the non-trivial eigenvalues of T_s, with a label that says the position of the unrestricted operator is undetermined unless the bound is close to 1.
- Skip the real-data study.

## Decision outcome

Option 2. The registration fixes the labels: "faithful end" only if the cross-fitted median of rho_k exceeds 0.9, otherwise "lower bound; position of the unrestricted operator undetermined". Identification of the top-k subspace is judged by split-half R against a permuted-pairing null, and agreement between encoders by cross-map R against a chance reference.

## Consequences

Good: no number is read as more than it can show. Bad: the census cannot say whether captions identify their image, because a lower bound over three linear feature spans does not locate the unrestricted operator. The result concerns three frozen text encoders on one dataset and the text side only.

## More information

`data/STUDY7-PREREGISTRATION.md` (sections 1, 4 and 5), `code/lantern/study7.py`, `scripts/study7_run.py`, `output/study7/results.json`.
