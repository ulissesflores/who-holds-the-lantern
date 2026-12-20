# 0013. Raw training logs are published verbatim

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The Study 4 training logs under `output/study4/` are the console output of the upstream training framework on a hosted
GPU runtime. Besides the training record, they carry what the framework prints about its environment: the ephemeral
hostname of the container, kernel and driver versions, working paths on the runtime and on the mounted drive, and
pointers to the framework's own developer documentation. A pre-publication privacy review flagged these lines. None of
them identifies a person, but the default of this repository is to remove what is not needed. The same bytes are
committed to by the registered runs' own checksum list (`output/study4/registered/SHA256SUMS.txt`), by the seal and by
the time-stamped research trail.

## Considered options

- Redact the environment lines in the published logs and publish a removal register with the hashes before and after.
- Publish the logs verbatim and document what they contain.

## Decision outcome

Option 2. A redacted log no longer matches the checksum list written by the run itself, nor the leaves of the trail
whose heads were time-stamped, so a reader could no longer check that the published logs are the ones the run produced.
The lines in question describe a disposable hosted machine, not a person, and they are useful to anyone reproducing the
environment. `REPRODUCIBILITY.md` ("The Study 4 training logs are verbatim") says what the logs contain and why they are
kept.

## Consequences

- `sha256sum -c output/study4/registered/SHA256SUMS.txt`, the seal and `verify_trail.py` all hold for the logs.
- The logs expose the environment of the hosted runtime as it was on the day of the runs; nothing in them is private to
  the author.
- If a future log contained personal data, the decision would be revisited: the removal would be made before the seal,
  with a removal register, never by editing a sealed file.

## More information

`REPRODUCIBILITY.md`, ADR 0003 (frozen files, errata and amendments), ADR 0011 (seal and trail), `output/study4/`.
