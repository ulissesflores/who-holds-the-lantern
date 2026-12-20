# 0009. Licensing: Apache-2.0 for code, CC-BY-4.0 for documents, data and figures

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The repository mixes code, documents, frozen data and third-party material. A reader needs one clear policy and a machine-readable one.

## Considered options

- One licence for everything (MIT or Apache-2.0).
- Apache-2.0 for code and CC-BY-4.0 for documents, data and figures, with third-party material declared in NOTICE.

## Decision outcome

Option 2. `LICENSE` and `LICENSES/Apache-2.0.txt` for code, `LICENSES/CC-BY-4.0.txt` for documents, data and figures, `NOTICE` for the policy and the third-party terms (upstream code, Flickr30k, DINOv2, the FreeTSA certificates), and `REUSE.toml` for files that cannot carry a header (frozen files are never edited to add one). `reuse lint` checks it. The Codex Hash name and mark are outside both licences.

## Consequences

Good: attribution is required for documents and data, and code has a patent grant. Bad: two licences in one repository; a frozen file whose licence is stated only in `REUSE.toml`.

## More information

`LICENSE`, `LICENSES/`, `NOTICE`, `REUSE.toml`.
