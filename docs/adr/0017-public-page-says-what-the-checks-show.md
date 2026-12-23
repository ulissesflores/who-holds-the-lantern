# 0017. The public page says what the checks show, and the metadata name the archived version

- Status: accepted
- Date: 2026-12-23
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The README opened with "the theorem is correct and conditional" and with "94 of 96" as the count of cross-modal matches. Study 1 repeats numerical checks of the theorem and is not a proof. The 94 is the count of the joint rule of Study 2b, which also checks two encoders of the same modality; the cross-modal part alone holds in 95 of 96. The page did not say that Study 2b was registered after Study 2, whose eight combinations failed a control. Other sentences promised more than the checks give: that no model is trained by the quick start, that every number of the article is locked, that the seal covers the public trail, and that the lock file describes the hosted runs of Study 4.

The README and the citation files also named version 1.0.0, which is not released. The archived version is 1.0.0-rc1.

## Considered options

- Correct the sealed files too, and make a new seal.
- Correct the files outside the seal, and list here what the sealed files still say.

## Decision outcome

Option 2.

- The README in five languages, the pictures, `docs/findings.md`, `REPRODUCIBILITY.md` and the metadata say what each check shows.
- `CITATION.cff`, `codemeta.json` and the README name version 1.0.0-rc1 and its DOI until the final release. This replaces the sentence of ADR 0016 that keeps 1.0.0 in the other metadata files.
- The README does not describe the article, which is not published.

Sealed files that keep the earlier wording, to change with the next seal:

- `scripts/make_figures.py`: its claim map says that the two failing cells of Figure 1 sit just outside the band, and that the disagreement of Figure 2 is lowest at the largest operator gap. One error is 0.5% over the tolerance and the other 81%. The registered rule of Figure 2 compares that noise level with the two ends of the grid only; in one of the three worlds a higher noise level gives a lower value.
- `colab/replication.ipynb` points at the tag `v1.0.0`, which does not exist yet.
- `pyproject.toml` says 1.0.0.

## Consequences

No sealed file, result or frozen output changes, and the chain hash is the same.

## More information

ADR 0011, ADR 0016, `data/STUDY2B-PREREGISTRATION.md`, `output/study2b/decision.json`.
