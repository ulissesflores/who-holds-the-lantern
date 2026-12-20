# 0011. The seal and the research trail do not contain each other

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

Two integrity records cover this repository. The seal (`make_provenance.py`) hashes the sealed set into one `chain_hash` and writes four files: `output/hash-chain.md`, `output/provenance.json`, `output/provenance.intoto.json` and `output/SHA256SUMS.txt`. The research trail registers files as links of a hash chain, and its public projection, `docs/research-trail/trail.public.jsonl`, is exported after every new link. With the projection inside the sealed set and the seal outputs registered in the trail, each update of one invalidates the other, and neither can ever be final.

## Considered options

- Keep both inside each other and rebuild both on every change.
- Keep the projection out of the seal and the seal outputs out of the trail.
- Drop one of the two records.

## Decision outcome

Option 2. The projection is recorded under "Informational (NOT hashed)" in the seal: it verifies itself with `verify_trail.py`, and its heads carry their own OpenTimestamps and RFC 3161 timestamps. From link 40 on, the four seal outputs are not registered in the trail; `verify_trail.py` skips them when it compares registered files with the files on disk. They were registered once, in link 39, as a snapshot, and later versions of them differ from that registration by design.

## Consequences

- The seal covers every frozen result, the code, the tests and the registrations; the trail covers the order and the content of every step. Each record can be rebuilt without touching the other.
- `make_provenance.py --verify` stays valid after a new link is exported.
- The seal outputs are checked by `make_provenance.py --verify` and `shasum -a 256 -c output/SHA256SUMS.txt`, not by the trail.

## More information

`make_provenance.py` (`INFORMATIONAL_GLOBS`), `verify_trail.py` (`SEAL_OUTPUTS`), ADR 0010.
