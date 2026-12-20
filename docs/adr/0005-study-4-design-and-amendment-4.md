# 0005. Study 4 design: frozen DINOv2 ViT-B/14, [SEP] read-out as primary for next-token prediction, three seeds, decision bands, 150-unit ceiling; the secondary image JEPA is not run

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

Study 4 tests thesis (c): part of the retrieval gap between a good-view JEPA and next-token prediction on caption pairs may come from the read-out position of the next-token model, not from the objective. The audit being replicated reports its numbers with the model's default pooled read-out.

## Considered options

- Report only the model's default pooled read-out.
- Choose the read-out on the test pairs.
- Fix the primary read-out before any test-set evaluation (the state at [SEP] of `[CLS] a [SEP]`), report the pooled one too, and check on one checkpoint that the index is the [SEP] token.
- Run one seed, or run an image JEPA as a second arm.

## Decision outcome

Option 3, with seeds 0, 1 and 2 for each of the two text arms, the upstream recipe and `train.py` unchanged, and the image side fixed to frozen DINOv2 ViT-B/14. Decision bands in R@1 points: D = mean(JEPA) - mean(NTP-[SEP]); "replicates" if D <= 2.0; "does not replicate" if min(JEPA) - max(NTP-[SEP]) > 2.0; otherwise inconclusive. Co-primary for thesis (c): G_s > 0.25 for all three seeds. Mutual 10-NN is a separate claim. Collapse is R@1 < 0.005 or effective rank < 10. The compute ceiling is 150 Colab compute units. An image JEPA (secondary, descriptive) would run only if the ceiling allowed it; Amendment 4 (2026-12-19) records that it is not run: 123.73 units were spent, 26.27 remained, and the cost of the image JEPA plus a pilot to measure it could not be shown to fit with any margin.

## Consequences

Good: the verdict cannot depend on a read-out chosen after seeing test pairs, and the decision bands were fixed before the run. Bad: with three seeds and a half-range of 1.5 points the test has low power (the registration says so); the image side is one frozen encoder, so nothing is said about image JEPAs.

## More information

`data/PREREGISTRATION.md` (Study 4), `data/PREREGISTRATION-AMENDMENT-4.md`, `scripts/study4_decide.py`, `code/lantern/study4.py`, `colab/study4_replication.ipynb`, `output/study4/decision.json`.
