# Time-stamps

Each `<name>.sha256` file holds the SHA-256 of a frozen document (or, for the research trail, of the head of a link)
and is stamped twice: with OpenTimestamps (anchored in the Bitcoin chain; `<name>.sha256.ots`) and with an RFC 3161
time-stamp authority (FreeTSA; query `<name>.sha256.tsq`, reply `<name>.sha256.tsr`). Only the hash left the author's
computer. A stamp proves that the hashed bytes existed no later than the stamp time; it says nothing about the content.

The certificates of the authority, `freetsa-cacert.pem` and `freetsa-tsa.crt`, are public and reproduced unmodified.
Like the signed replies (`.tsr`), they carry the authority's own contact addresses and location as issued; editing a
signed certificate or reply would invalidate it.

## What each stamp seals

The RFC 3161 time is read from the reply by `openssl ts -reply -in <name>.sha256.tsr -text | grep "Time stamp"`.

| Stamped file | Seals | RFC 3161 time |
| --- | --- | --- |
| `preregistration.sha256` | `data/PREREGISTRATION.md`, the frozen pre-registration (Studies 1 to 5) | 2026-12-15 13:46:23 UTC |
| `amendment-1.sha256` | `data/PREREGISTRATION-AMENDMENTS.md` (Amendment 1) | 2026-12-15 14:10:59 UTC |
| `amendment-2.sha256` | `data/PREREGISTRATION-AMENDMENT-2.md` (Amendment 2) | 2026-12-15 19:39:47 UTC |
| `amendment-3.sha256` | `data/PREREGISTRATION-AMENDMENT-3.md` (Amendment 3: CPU execution of the Study 2 grid) | 2026-12-15 23:45:35 UTC |
| `amendment-4.sha256` | `data/PREREGISTRATION-AMENDMENT-4.md` (Amendment 4: the secondary image JEPA of Study 4 is not run) | 2026-12-19 16:36:10 UTC |
| `study2b-preregistration.sha256` | `data/STUDY2B-PREREGISTRATION.md` and `data/study2b_predictions.json` | 2026-12-17 00:07:23 UTC |
| `study2c-preregistration.sha256` | `data/STUDY2C-PREREGISTRATION.md` and `data/study2c_predictions.json` | 2026-12-18 00:01:51 UTC |
| `study7-preregistration.sha256` | `data/STUDY7-PREREGISTRATION.md` | 2026-12-18 04:50:20 UTC |

The research-trail heads are stamped at several points. A head is the hash that chains one link of the hash-chained
research trail to all earlier links; the trail and its public projection are described in
[`../docs/research-trail/README.md`](../docs/research-trail/README.md), and `python verify_trail.py` matches each of
these hashes to its link by value.

| Stamped file | Head of | RFC 3161 time |
| --- | --- | --- |
| `research-trail-head.sha256` | link 3 | 2026-12-15 13:46:24 UTC |
| `research-trail-head-seq7.sha256` | link 7 | 2026-12-15 14:11:02 UTC |
| `research-trail-head-seq13.sha256` | link 13 | 2026-12-15 19:40:07 UTC |
| `research-trail-head-seq19.sha256` | link 18 | 2026-12-15 23:45:39 UTC |
| `research-trail-head-seq21.sha256` | link 20 | 2026-12-16 08:40:51 UTC |
| `research-trail-head-seq25.sha256` | link 24 | 2026-12-17 14:29:10 UTC |
| `research-trail-head-seq28.sha256` | link 28 | 2026-12-18 04:44:25 UTC |
| `research-trail-head-seq30.sha256` | link 30 | 2026-12-18 15:43:52 UTC |
| `research-trail-head-seq35.sha256` | link 35 | 2026-12-19 16:34:07 UTC |

Three of these file names count links from 1 while the links are numbered from 0 (`seq19`, `seq21`, `seq25` are the heads
of links 18, 20 and 24); the correction is recorded in [`../data/ERRATA.md`](../data/ERRATA.md). The stamp covers the
hash, not the label.

## How to verify

RFC 3161 (needs only OpenSSL; run from this folder):

```bash
openssl ts -verify -in preregistration.sha256.tsr -queryfile preregistration.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt
```

The expected last line is `Verification: OK`. The query file holds the SHA-256 of the `.sha256` file itself, so also
check that the `.sha256` file hashes what it says (from the repository root):

```bash
shasum -a 256 data/PREREGISTRATION.md
cat timestamps/preregistration.sha256
```

OpenTimestamps (needs the `ots` client, `pip install opentimestamps-client`, and, for the Bitcoin check, a Bitcoin
node or a block explorer that `ots` can reach):

```bash
ots info preregistration.sha256.ots
ots verify preregistration.sha256.ots
```

`ots info` lists the attestations offline. All 17 proofs hold a Bitcoin block attestation. The last two,
`amendment-4.sha256.ots` and `research-trail-head-seq35.sha256.ots`, were upgraded on 2026-12-19 and commit to block
980820 (block time 2026-12-19 16:59:25 UTC). Without a local Bitcoin node, `ots verify` cannot reach a block header;
the commitment can still be checked offline with `ots -v info` and compared with the block's Merkle root from any
public block explorer. Upgrading rewrites the `.ots` file, which is why the `.ots` files are listed as informational in
`output/hash-chain.md` and are not part of the chain hash.

## What is not here

The file `research-trail-head` named inside the `research-trail-head*.sha256` files is not distributed as a file: the
public projection in `docs/research-trail/trail.public.jsonl` replaces it, and every head can be recomputed from it.
