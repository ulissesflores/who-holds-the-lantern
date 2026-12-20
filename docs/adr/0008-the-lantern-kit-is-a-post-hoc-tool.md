# 0008. The lantern kit is a post hoc tool, not a registered study

- Status: accepted
- Date: 2026-12-18
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The Study 7 estimator is useful on other paired data. Releasing it as a tool raises the risk that readers take its use as a registered study or that its documentation is read as a claim.

## Considered options

- Fold the kit into Study 7 and register it.
- Release it as a post hoc tool with its own tests and a status line saying so.

## Decision outcome

Option 2. `code/lantern/kit.py` is a thin API over the Study 7 estimator, `scripts/lantern_census.py` is its command line, and `docs/kit.md` documents it. Each says it is released with the paper, post hoc, and that no claim rests on runs of the kit. `tests/test_kit.py` tests it on synthetic data.

## Consequences

Good: the registered estimator is untouched and the tool cannot change a verdict. Bad: users can mistake the kit's output for a registered result if they skip the status line.

## More information

`code/lantern/kit.py`, `scripts/lantern_census.py`, `tests/test_kit.py`, `docs/kit.md`, `docs/code-reference.md`.
