# Errata to frozen documents

Frozen and timestamped documents are never edited. Errors found in them after the freeze are listed here, dated,
with their consequence.

## 2026-12-18: reason given for keeping the bundle hash out of two registrations

- **Where.** `STUDY2B-PREREGISTRATION.md` (line 104) and `STUDY2C-PREREGISTRATION.md` (line 170), section "Frozen
  artefacts": "the bundle contains this document, so its hash cannot appear here".
- **What is wrong.** The code bundle (`scripts/make_bundle.py`) packs `code/`, `scripts/` and `pyproject.toml` only. It
  never contained a registration document; every bundle in the research trail was checked by listing its contents.
- **Consequence.** None for any result. Each registration has its own SHA-256 timestamped (OpenTimestamps + RFC 3161),
  the bundle SHA-256 was recorded in the research trail before each run, and the launcher of each run refused to start
  unless the code matched that bundle. Only the stated reason was wrong.
- **Found.** While preparing the Study 7 registration, which states what the bundle packs.

## 2026-12-19: code comment on the compute ceiling in the Study 4 notebook

- **Where.** `colab/study4_replication.ipynb`, code cell "10. Registered training", function `require_registered`:
  "The registered text drops only the secondary image JEPA (not part of this notebook) and records any further
  reduction as a dated amendment before training continues."
- **What is wrong.** The registered text drops the secondary image JEPA only if a pilot shows that the design
  exceeds the ceiling, not in every case. The image JEPA is not part of the notebook either way.
- **Consequence.** None. The comment has no effect on execution. The assertion below it checks what the registered
  text requires (the pilot fits the ceiling, or a dated amendment is named), and the pilot fitted. Amendment 4
  records why the image JEPA was not run.
- **Found.** While checking the notebook after the pilot; the notebook hash was already recorded, so it is not edited.

## 2026-12-19: labels of three timestamped research-trail heads

- **Where.** `timestamps/research-trail-head-seq19.sha256`, `research-trail-head-seq21.sha256` and
  `research-trail-head-seq25.sha256`: the label after the hash, and the file names.
- **What is wrong.** These three labels count the links of the research trail from 1; links are numbered from 0, as
  in every other label. The hashes they carry are the heads of links 18, 20 and 24.
- **Consequence.** None for any proof. The timestamp covers the hash, not the label, and `verify_trail.py` matches
  each timestamped hash to its link by value.
- **Found.** While writing `verify_trail.py`.

## 2026-12-19: two files changed after their first registration in the research trail

- **Where.** `scripts/study2_diagnostics.py` (registered in link 12) and `output/study2/linear_optimum.json`
  (registered in link 22).
- **What happened.** The script was revised after link 12; the revised version is the one inside all five code
  bundles in `bundles/`, each registered before its run. The post hoc output was written again after a lint-only fix
  of `scripts/study2_linear_optimum.py` (re-registered in link 24) and the new output was not registered at the time.
- **Consequence.** None for any registered result: `study2_diagnostics.py` is a diagnosis script, and
  `linear_optimum.json` is a post hoc diagnosis. Running `scripts/study2_linear_optimum.py` from link 24 on the frozen
  Study 2 grid reproduces the current file byte for byte (checked 2026-12-19). Both current files are registered in a
  link of 2026-12-19.
- **Found.** By `verify_trail.py`, which compares each repository file with its latest registration.
