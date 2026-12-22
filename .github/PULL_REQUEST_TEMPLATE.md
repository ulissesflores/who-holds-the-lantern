## What changes, and why

<!-- Two or three lines. Link the issue if there is one. -->

## Checks

- [ ] `python make_provenance.py --verify`
- [ ] `python run_all.py`
- [ ] `ruff check . && ruff format --check .`
- [ ] `interrogate -f 100 code scripts tests run_all.py make_provenance.py verify_trail.py verify_paper_numbers.py`
- [ ] `reuse lint`
- [ ] I did not edit a frozen file (`data/`, `output/`, `timestamps/`, `bundles/`, `code/`, `requirements.lock`) in place; a correction is an entry in `data/ERRATA.md` or a new version
- [ ] A number, a claim or a behaviour changed: the test that locks it changed too
- [ ] No secret, token, personal path or e-mail address in the diff

By contributing you agree that your contribution is licensed under the terms in `NOTICE`.
