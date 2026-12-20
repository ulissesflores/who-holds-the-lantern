# 0012. Verification-first CI, signed attestation of the seal, third-party supply-chain checks and signed commits

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The seal (`make_provenance.py`) and the research trail (`verify_trail.py`) can be checked by anyone with a copy of the repository, but a reader who does not run them has only the author's word that they passed, and nothing ties a given commit or seal file to the person who published it. The repository also depends on third-party GitHub Actions, whose versions can change under a tag.

## Considered options

- Run the checks locally only and state the result in the README.
- Run the checks in CI on every push, without signing anything.
- Run the checks in CI on every push, publish a signed build-provenance attestation of the seal files when they pass on `main`, score the repository with third-party tools, and sign every commit and tag.

## Decision outcome

Option 3.

- `.github/workflows/ci.yml`, job `verify`, on Python 3.11 and 3.12: `make_provenance.py --verify`, `shasum -a 256 -c output/SHA256SUMS.txt`, `verify_trail.py`, `verify_paper_numbers.py`, then `run_all.py`. Job `lint`: ruff, interrogate (100%) and REUSE.
- Job `attest`, only on a push to `main` and only after `verify` and `lint` pass: an SLSA build-provenance attestation, signed through Sigstore with the identity of the workflow, of `output/hash-chain.md`, `output/provenance.json`, `output/provenance.intoto.json` and `output/SHA256SUMS.txt`. Check it with `gh attestation verify output/SHA256SUMS.txt -R ulissesflores/who-holds-the-lantern`.
- `.github/workflows/scorecard.yml` (OpenSSF Scorecard) and `.github/workflows/codeql.yml` (CodeQL for Python and for the workflows), on a push to `main` and on demand; `.github/dependabot.yml` for the pinned actions and the Python requirements.
- Every action is pinned to a full commit SHA with the version in a comment; the default token is read-only and each job asks only for what it needs.
- Commits and tags are signed with an SSH key, so GitHub shows them as verified.

## Consequences

- A reader can see that the seal held on the published commit without running anything, and can check the signature of the seal files offline with `gh attestation verify`.
- No workflow has a schedule: nothing runs unless the repository changes or a maintainer starts it. Dependabot checks the pinned actions and the Python requirements once a month and only opens pull requests.
- An update proposed by Dependabot to a pinned action is reviewed like any other change; an update that would change the environment of the sealed runs is not merged into a published version.

## More information

`.github/workflows/`, `.github/dependabot.yml`, ADR 0002 (time-stamps), ADR 0011 (seal and trail), `REPRODUCIBILITY.md`.
