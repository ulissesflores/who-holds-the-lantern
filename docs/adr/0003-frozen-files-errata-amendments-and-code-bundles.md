# 0003. Frozen files are never edited: errors go to ERRATA, amendments are separate dated files, and the code that ran is bundled and hashed before each run

- Status: accepted
- Date: 2026-12-15
- Deciders: Carlos Ulisses Flores

## Context and problem statement

A stamped document cannot be edited without voiding its stamp, yet the work found under-specifications, errors in frozen text and changes of plan. The frozen pre-registration says amendments are "appended below", which cannot be done without changing the stamped bytes.

## Considered options

- Edit the frozen files and re-stamp.
- Never edit; record corrections in a separate errata file and amendments in separate dated files, each stamped.
- Keep history only in git.

## Decision outcome

Option 2. `data/PREREGISTRATION-AMENDMENTS.md` (Amendment 1) states why amendments live in their own files; Amendments 2, 3 and 4 each have a file and a stamp. `data/ERRATA.md` lists errors found in frozen documents, dated, with their consequence. The code that ran a registered grid is packed by `scripts/make_bundle.py` (it packs `code/`, `scripts/` and `pyproject.toml`), its SHA-256 is recorded in the research trail before the run, and the launcher refuses to start unless the code matches the bundle. Each registered run is executed once; no cell is rerun.

## Consequences

Good: the evidence is byte-stable and every deviation is dated and visible. Bad: readers must read the frozen text together with the amendments and errata; some frozen files contain a known error (see `data/ERRATA.md`) that stays in place. The seal (`make_provenance.py`) declares all of it, so any change is detected.

## More information

`data/PREREGISTRATION-AMENDMENTS.md`, `data/PREREGISTRATION-AMENDMENT-2.md`, `-3.md`, `-4.md`, `data/ERRATA.md`, `scripts/make_bundle.py`, `bundles/`, `docs/research-trail/`.
