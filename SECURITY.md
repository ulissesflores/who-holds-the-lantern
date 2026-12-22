# Security policy

This repository is a frozen research companion: code, data and proofs of a finished study. It runs no service, holds no
secrets and accepts no user data.

## What counts as a security issue here

- A way to make the integrity checks (`make_provenance.py --verify`, `verify_trail.py`, the time-stamp commands in
  `timestamps/README.md`) pass on altered content, or fail on unaltered content.
- Code in `code/`, `scripts/` or `run_all.py` that executes untrusted input, writes outside the paths it documents, or
  overwrites a frozen file.
- A vulnerable pinned dependency (see `requirements.lock`) that matters for running the code.
- Personal or secret data that was published by mistake.

Scientific disagreements (a wrong assumption, a mis-stated verdict) are not security issues; see `CONTRIBUTING.md`.

## Reporting

Report a vulnerability privately at
https://github.com/ulissesflores/who-holds-the-lantern/security/advisories/new (the "Security" tab, "Report a
vulnerability"). Do not open a public issue for a security problem. Please include what you ran, what you expected and
what happened.

## Disclosure

You can expect an acknowledgement within 14 days and a decision on whether the report is in scope within 30 days. A
confirmed vulnerability is disclosed in a public security advisory once a fix is published, or after 90 days if no fix is
possible, crediting the reporter unless they ask otherwise. Frozen files are corrected by an entry in `data/ERRATA.md`
and, where code must change, by a new version, never by editing a stamped file.

## Supported versions

Only the current version (1.0.0) is maintained, and only for the issues above.
