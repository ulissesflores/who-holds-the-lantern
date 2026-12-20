# 0002. Pre-register with OpenTimestamps and RFC 3161, and keep a hash-chained research trail

- Status: accepted
- Date: 2026-12-15
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The evaluation tests a thesis against a published theorem. A reader can only trust the verdicts if the predictions and decision rules demonstrably existed before the results. A git commit date does not prove that to a third party.

## Considered options

- Pre-register by commit date only.
- Pre-register in a public registry before starting.
- Freeze the document locally, record its SHA-256, and time-stamp the hash twice (OpenTimestamps, anchored in Bitcoin; an RFC 3161 authority), and keep an append-only hash-chained trail of every step, stamping selected heads.

## Decision outcome

Option 3. `data/PREREGISTRATION.md` was frozen on 2026-12-15, before any simulation or training in this repository was run, and its hash was stamped with both services. Amendments and the later registrations (Studies 2b, 2c and 7, with their frozen prediction files) were stamped the same way before the runs they govern. Every step of the work was registered as a link of a hash-chained trail; selected heads were stamped (see `timestamps/README.md`).

## Consequences

Good: anyone can check with `openssl ts -verify` and `ots verify` that a frozen text existed by the stamped time, and `python verify_trail.py` ties the stamped heads to the trail. Bad: only the hash leaves the computer, so a stamp proves a date, not honesty; an OpenTimestamps proof is complete only after its upgrade (all 17 were complete on 2026-12-19); the trail itself is only disclosed in part (ADR 0010).

## More information

`timestamps/` (all `.sha256`, `.ots`, `.tsq`, `.tsr` and the authority certificates), `timestamps/README.md`, `data/PREREGISTRATION.md` (header), `docs/research-trail/`, `verify_trail.py`.
