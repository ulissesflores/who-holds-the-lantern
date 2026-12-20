# Research trail (public projection)

Every step of this study, from the first reading of the paper to the last result, was registered as a link of an
append-only, hash-chained trail before the next step started. Selected heads of the trail were timestamped with
OpenTimestamps (Bitcoin) and RFC 3161 (FreeTSA); the stamps are in [`../../timestamps/`](../../timestamps/).

`trail.public.jsonl` is the trail with selective disclosure. One line per link:

| Field | Meaning |
| --- | --- |
| `seq` | Link number, from 0 |
| `leaves` | The leaves of the link's Merkle tree, in tree order |
| `tree` | RFC 6962 Merkle tree hash over the leaves |
| `prev` | Head of the previous link (empty for link 0) |
| `head` | `tree` for link 0, else `SHA-256(0x02 ‖ prev ‖ tree)` |

A leaf is either disclosed, `{"path": ..., "sha256": ...}`, or opaque, `{"leaf": ...}`. A disclosed leaf names a
file of this repository (paths start with `repo/`, the repository root; backup copies the repository excludes,
`*.ots.bak`, stay opaque) or one of the code bundles in
[`../../bundles/`](../../bundles/) (paths as recorded in the author's working tree). Its leaf hash is
`SHA-256(0x00 ‖ path ‖ 0x00 ‖ file_hash)`. An opaque leaf gives only that leaf hash, which reveals neither the path nor
the content. Opaque leaves are working notes, reviews, downloaded sources and, in every link, the leaf that commits to
the link's date, stage name and note.

## Verify

```bash
python verify_trail.py
```

The script recomputes every Merkle root and every chained head, matches each timestamped head to its link, matches each
bundle in `bundles/` to its disclosed leaf, and reports which repository files are byte-identical to their latest
registration. It uses the Python standard library only. Expected last line: `research trail verified`.

To check a timestamp itself:

```bash
cd timestamps
ots verify research-trail-head-seq35.sha256.ots
openssl ts -verify -in research-trail-head-seq35.sha256.tsr -queryfile research-trail-head-seq35.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt
```

This file is not part of the repository seal (`make_provenance.py`): it is rewritten after every new link and checks itself, and the seal outputs are not registered in the trail, so neither record contains the other (ADR 0011).

## What this proves and what it does not

It proves that the disclosed files had exactly these bytes when their link was registered, that links were appended in
this order, and, for timestamped heads, that the link existed no later than the time of the stamp. It does not reveal or
prove the content of opaque leaves, and a timestamp bounds a link from above only. Corrections to frozen documents are
listed in [`../../data/ERRATA.md`](../../data/ERRATA.md).
