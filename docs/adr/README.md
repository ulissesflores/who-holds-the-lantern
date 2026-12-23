# Architecture decision records

One record per real decision, in MADR form (context, considered options, outcome, consequences, pointers to the frozen file that records it). Dates are the day the decision was first recorded in a frozen file (America/Sao_Paulo).

| ADR | Decision | Status | Date |
| --- | --- | --- | --- |
| [0001](0001-spine-is-lis-corollary.md) | The argument's spine is Li's corollary; this repository adds the cross-modal formula and boundary simulations | accepted | 2026-12-17 |
| [0002](0002-preregistration-timestamps-and-hash-chained-trail.md) | Pre-register with OpenTimestamps and RFC 3161, and keep a hash-chained research trail | accepted | 2026-12-15 |
| [0003](0003-frozen-files-errata-amendments-and-code-bundles.md) | Frozen files are never edited: errors go to ERRATA, amendments are separate dated files, and the code that ran is bundled and hashed before each run | accepted | 2026-12-15 |
| [0004](0004-study-2-grid-on-local-cpu-in-float64.md) | The Study 2 grid runs on a local CPU in float64 (Amendment 3) | accepted | 2026-12-15 |
| [0005](0005-study-4-design-and-amendment-4.md) | Study 4 design: frozen DINOv2 ViT-B/14, [SEP] read-out as primary for next-token prediction, three seeds, decision bands, 150-unit ceiling; the secondary image JEPA is not run | accepted | 2026-12-19 |
| [0006](0006-study-7-census-reports-lower-bounds.md) | The Study 7 census reports lower bounds of the operator's eigenvalues | accepted | 2026-12-18 |
| [0007](0007-encoders-excluded-for-contamination-and-study-6-not-run.md) | Encoders exposed to the dataset's pairing are excluded; Study 6 was not run | accepted | 2026-12-17 |
| [0008](0008-the-lantern-kit-is-a-post-hoc-tool.md) | The lantern kit is a post hoc tool, not a registered study | accepted | 2026-12-18 |
| [0009](0009-licensing-apache-code-cc-by-documents.md) | Licensing: Apache-2.0 for code, CC-BY-4.0 for documents, data and figures | accepted | 2026-12-19 |
| [0010](0010-publish-a-selective-disclosure-projection-of-the-research-trail.md) | Publish a selective-disclosure projection of the research trail | accepted | 2026-12-19 |
| [0011](0011-the-seal-and-the-research-trail-do-not-contain-each-other.md) | The seal and the research trail do not contain each other | accepted | 2026-12-19 |
| [0012](0012-verification-first-ci-with-signed-attestation.md) | Verification-first CI, signed attestation of the seal, third-party supply-chain checks and signed commits | accepted | 2026-12-19 |
| [0013](0013-raw-training-logs-are-published-verbatim.md) | Raw training logs are published verbatim | accepted | 2026-12-19 |
| [0014](0014-cross-platform-re-derivation-reads-the-predictions-as-the-rule-does.md) | Cross-platform re-derivation reads the Study 2c predictions as the decision rule does | accepted | 2026-12-19 |
| [0015](0015-hash-pinned-ci-installs-and-a-protected-main-branch.md) | Hash-pinned CI installs and a protected main branch | accepted | 2026-12-20 |
| [0016](0016-release-1-0-0-changes-no-result-and-accepts-two-disclosed-residues.md) | Release 1.0.0 changes no result, and two residues are disclosed | accepted | 2026-12-22 |
| [0017](0017-public-page-says-what-the-checks-show.md) | The public page says what the checks show, and the metadata name the archived version | accepted | 2026-12-23 |
