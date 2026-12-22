# 0016. Release 1.0.0 changes no result, and two residues are disclosed

- Status: accepted
- Date: 2026-12-22
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The repository was prepared as version 0.1.0 and the article cites version 1.0.0. The first public release is the point where the version, the Zenodo access right and the pinned reference of the replication notebook have to change. A change after the seal must not reach any file that holds a result, a pre-registration or a hash that a stamp covers.

A pre-publication review also found two residues that cannot be removed without breaking a proof: ten training logs (four of the pilot and six of the registered runs of Study 4) record the hostname and working paths of the hosted notebook that ran them, and the RFC 3161 tokens carry the public certificates of the time-stamping authority, which include its operators' contact addresses.

## Considered options

- Re-run and re-seal everything under 1.0.0.
- Change the version, the Zenodo metadata, the affiliation, the notebook pin and the documentation, recompute the seal, and leave every result and frozen file untouched.
- Edit the logs and replace the time-stamping authority to remove the residues.

## Decision outcome

Option 2 for the release, and the two residues are kept and disclosed.

- Version 0.1.0 becomes 1.0.0 in the citation file, the code metadata, the Zenodo metadata, `pyproject.toml` and `uv.lock`; the Zenodo access right changes from closed to open; the notebook pins the release tag. No result, data file, pre-registration or frozen output changes, and the seal is recomputed over the new metadata only.
- `.zenodo.json` says `1.0.0-rc1` while the release candidate is cut, because Zenodo takes the version of the record from that file; it goes back to `1.0.0` together with the DOI, in the pull request before the final tag. The other metadata files keep `1.0.0`.
- The community-health files (code of conduct and contributing guide in five languages, issue forms, pull-request template) and the Best Practices badge are added with the release; they hold no result, so no frozen file changes.
- The hosted-notebook hostname and paths in those ten logs stay: the machine is disposable, it does not identify the author, and the logs are covered by the seal and the research trail.
- The time-stamp tokens stay as issued: removing the certificates would invalidate the proof they carry. The certificates are public and belong to the authority, not to the author.
- ADR 0010, ADR 0013 and the Study 2c pre-registration mention private notes and a privacy review. They name no content and no person, and the pre-registration is time-stamped, so it is not edited.
- The release is made from the commits pushed to the remote, never from a copy of a working directory, so local caches and repository internals are not published.

## Consequences

- A reader can diff the release against the prepared version and find no change in any result, data file, pre-registration, time-stamp or frozen output: only metadata, documentation, community files, the demo recordings and the integrity records that follow from them.
- The two residues are known and bounded; neither identifies the author.
- A future version that re-seals can drop the hostname from the logs and change the time-stamping authority, as a new decision.

## More information

ADR 0002, ADR 0003, ADR 0011, ADR 0013, `NOTICE`.
