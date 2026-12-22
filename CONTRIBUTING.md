# Contributing

**English** · [Português (Brasil)](docs/community/CONTRIBUTING.pt-BR.md) · [Español](docs/community/CONTRIBUTING.es.md) · [Italiano](docs/community/CONTRIBUTING.it.md) · [עברית](docs/community/CONTRIBUTING.he.md)

This repository accompanies a finished evaluation. Its pre-registrations, outputs, code that ran, and time-stamps are
frozen: their hashes were recorded and stamped, so they are not edited, moved or reformatted. What that means in practice:

- **Errors in a frozen file** are not fixed in place. They are listed, dated, in `data/ERRATA.md` with their consequence.
  If you find one, open an issue that quotes the file, the line and what is wrong.
- **New analyses** do not change a registered verdict. They belong in a separate, dated document and, if they need code,
  in new files that are labelled post hoc, as `scripts/table7_contrasts.py` and `code/lantern/kit.py` are.
- **Corrections and extensions of the tooling** (`run_all.py`, `make_provenance.py`, `verify_trail.py`, tests, CI,
  documentation) are welcome as pull requests.

`main` accepts changes only through pull requests: the CI checks `verify (3.11)`, `verify (3.12)` and `lint` must
pass on a branch that is up to date with `main`, commits are signed, and the merge is a squash (ADR 0015). The CI
installs its packages by hash from `.github/requirements/`; a pull request that changes a dependency regenerates
those files with the command in their header.

Before opening a pull request, from the repository root:

```bash
uv run --project . --python 3.12 --extra dev python run_all.py     # must end with "provenance verified"
uvx ruff check . && uvx ruff format --check .
uvx interrogate -f 100 code scripts tests run_all.py make_provenance.py verify_trail.py
uvx --from "reuse[charset-normalizer]" reuse lint
```

Any change under `code/`, `scripts/`, `tests/`, `data/`, `colab/`, `timestamps/`, `bundles/` or `output/` changes the
`chain_hash`; it is recomputed by the maintainer with `python make_provenance.py` in the version that accepts it. New
Python files carry the SPDX header and a numpy-style module docstring, and every function a numpy-style docstring.

**Test policy.** Major new functionality must come with tests in the same pull request: a new module, script or
published number gets a `tests/test_*.py` file (or new cases in the existing one) that the automated suite runs, and the
CI blocks the merge when it fails. Tests for a published number assert the value recorded in `data/paper_numbers.json`.

Reproduction reports are as useful as patches: if `run_all.py` fails on your machine, say what platform, Python and
library versions you used and paste the failing line.

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).
