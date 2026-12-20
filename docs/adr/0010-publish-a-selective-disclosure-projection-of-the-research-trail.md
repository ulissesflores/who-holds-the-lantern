# 0010. Publish a selective-disclosure projection of the research trail

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The research trail is an append-only hash-chained record of every step of the work. Selected heads of it are time-stamped, and the pre-registered code bundles are recorded in it. A stamp of a head proves the date of a hash; it is only useful if someone can open the hash. The full trail also contains private working notes, reviews, sources and working-folder paths that are not part of the public record.

## Considered options

- Publish the full trail file.
- Publish only the heads and their stamps.
- Publish a projection with selective disclosure: each link is an RFC 6962 Merkle tree over (path, SHA-256) leaves plus one leaf that commits to the link's date, stage and note; leaves of files in this repository and of the code bundles are disclosed; every other leaf appears only as its leaf hash SHA-256(0x00 || path || 0x00 || file hash).

## Decision outcome

Option 3, in `docs/research-trail/trail.public.jsonl`. Every Merkle root and every chained head can be recomputed from it and matched to the stamped heads by `python verify_trail.py`. Option 1 is rejected because it exposes private notes and working-folder paths. Option 2 is rejected because the timestamps then prove a date for a hash that nobody can open.

## Consequences

Good: the stamps become checkable, the code bundles are tied to the trail, and nothing private is revealed. Bad: an opaque leaf cannot be inspected, so the projection proves the order and the bytes of disclosed files, not the content of hidden ones; the note of each link is not disclosed.

## More information

`docs/research-trail/trail.public.jsonl`, `docs/research-trail/README.md`, `verify_trail.py`, `tests/test_trail.py`, `timestamps/README.md`.
