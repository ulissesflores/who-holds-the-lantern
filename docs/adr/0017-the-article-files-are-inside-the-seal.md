# 0017. The article files are inside the seal

- Status: accepted
- Date: 2026-12-22
- Deciders: Carlos Ulisses Flores

## Context and problem statement

The article has five editions (Portuguese, English, Spanish, Italian, Hebrew), each deposited in Zenodo with its own DOI, and the package has a concept DOI. Until the release candidate the PDFs could not enter the repository, because each PDF prints the DOIs and the DOIs did not exist. With the DOIs reserved, the PDF and the DOCX of each edition can be published beside the code that backs the numbers they print.

## Considered options

- Keep the article files outside the repository and link the Zenodo records only.
- Publish the files in `docs/paper/` without sealing them.
- Publish the files in `docs/paper/` and add the directory to the sealed set.

## Decision outcome

Option 3. `docs/paper/` joins the evidence roots of `make_provenance.py`, so the digest of every PDF and DOCX is in `output/SHA256SUMS.txt` and in the chain hash, and `shasum -a 256 -c output/SHA256SUMS.txt` fails on any changed byte of the article. The Zenodo record of each edition holds the same file, so a reader can compare the three copies (Zenodo, repository, seal) by MD5 or SHA-256.

## Consequences

- No result, data file, pre-registration, time-stamp or frozen output changes; the sealed set grows by ten files and the chain hash changes.
- A later correction to the article is a new version of the files, a new seal and a new link in the research trail, never an edit in place.
