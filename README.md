<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-en-dark.svg">
  <img src="assets/brand/banner-en-light.svg" width="100%" alt="Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show. The theorem is correct and conditional: the convergence it promises measures, in part, who defines the pairs, who describes the scene and where the representation is read.">
</picture>

<h3>The theorem is correct and conditional: the convergence it promises measures, in part, who defines the pairs, who describes the scene and where the representation is read.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed,_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-en-dark.svg">
  <img src="assets/brand/findings-en-light.svg" width="100%" alt="Four findings. Study 2b: a closed-form formula, frozen before training, predicted the cross-modal disagreement in 94 of 96 informative cells. Study 7: three frozen text encoders single out different subspaces of the same caption pairing, R .224 to .437 against .972 at chance, k = 32. Study 4: reading the next-token model at [SEP] instead of pooling raises R@1 from 13.9 to 22.0, against 25.2 for the good-view JEPA, D = 3.13 points, inconclusive. Study 5: 157 of 172 recomputable numbers of the evaluated paper match.">
</picture>

This repository is the companion of an evaluation of Balestriero and LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), built on the correction by Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). Eight studies were registered before they ran (Studies 1, 2, 2b, 2c, 3, 4, 5 and 7; Study 6 was designed and not run), time-stamped with OpenTimestamps and RFC 3161, and every step sits in a public hash-chained research trail. A post hoc diagnostic kit ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) runs the same census on your own paired data.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="Terminal recording: make_provenance.py --verify prints the chain hash of the sealed version, verify_trail.py ends with research trail verified, and verify_paper_numbers.py ends with every number of the article matching its frozen file.">
</picture>

<p align="center"><sub>Replay of the checks that need no download: the seal, the research trail and the numbers of the article. Scripted with <a href="https://github.com/charmbracelet/vhs">vhs</a> in <a href="assets/demo/">assets/demo/</a>; recorded after the final seal, and re-recorded after any new one.</sub></p>

> [!IMPORTANT]
> **Finding.** The theorem is correct and conditional. In synthetic worlds, a closed-form formula with predictions frozen before training matched the cross-modal disagreement of trained linear encoders in 94 of 96 informative cells (Study 2b).
>
> - On real captions, three frozen text encoders single out different subspaces of the same caption pairing: R .224 to .437 against .972 at chance, k = 32 (Study 7).
> - Reading the next-token model at [SEP] instead of pooling raises R@1 from 13.9 to 22.0, against 25.2 for the good-view JEPA; D = 3.13 points, inconclusive under the registered rule (Study 4).
> - 157 of the 172 recomputable numbers of the evaluated paper match when recomputed from its own quantities (Study 5).

## The article

The article, *Codex Hash Research Report 2026-11*, has editions in Portuguese (Brazil), English, Spanish, Italian and Hebrew. The PDF and DOCX of each edition are in [`docs/paper/`](docs/paper/); each edition has its own DOI in Zenodo, and the package has the concept DOI [10.5281/zenodo.25534302](https://doi.org/10.5281/zenodo.25534302). This README's edition: [PDF](docs/paper/paper-final-en.pdf).

| Edition | Title | PDF |
| --- | --- | --- |
| **English** | Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show | [PDF](docs/paper/paper-final-en.pdf) · [DOCX](docs/paper/paper-final-en.docx) · DOI [10.5281/zenodo.25534796](https://doi.org/10.5281/zenodo.25534796) |
| Portuguese (Brazil) | Quem segura a lanterna? O que o teorema platônico de Balestriero e LeCun prova, e o que as sombras não mostram | [PDF](docs/paper/paper-final.pdf) · [DOCX](docs/paper/paper-final.docx) · DOI [10.5281/zenodo.25534798](https://doi.org/10.5281/zenodo.25534798) |
| Spanish | ¿Quién sostiene la linterna? Lo que demuestra el teorema platónico de Balestriero y LeCun, y lo que las sombras no muestran | [PDF](docs/paper/paper-final-es.pdf) · [DOCX](docs/paper/paper-final-es.docx) · DOI [10.5281/zenodo.25534800](https://doi.org/10.5281/zenodo.25534800) |
| Italian | Chi regge la lanterna? Che cosa dimostra il teorema platonico di Balestriero e LeCun, e che cosa le ombre non mostrano | [PDF](docs/paper/paper-final-it.pdf) · [DOCX](docs/paper/paper-final-it.docx) · DOI [10.5281/zenodo.25534802](https://doi.org/10.5281/zenodo.25534802) |
| Hebrew | מי מחזיק בפנס? מה שהמשפט האפלטוני של Balestriero ושל LeCun מוכיח, ומה שהצללים אינם מראים | [PDF](docs/paper/paper-final-he.pdf) · [DOCX](docs/paper/paper-final-he.docx) · DOI [10.5281/zenodo.25534804](https://doi.org/10.5281/zenodo.25534804) |

## What this contributes

1. A closed-form account of how far two linear encoders of different modalities disagree, tested with predictions frozen before training (94 of 96 informative cells, Study 2b), and a test of an operator account for flexible encoders in synthetic worlds (Study 2c).
2. A census of the caption-pair operator on three frozen text encoders (Study 7) and a read-out audit of next-token prediction against a joint-embedding text model (Study 4): two places where the convergence the theorem promises depends on choices outside the theorem.
3. A record anyone can check: pre-registrations time-stamped with OpenTimestamps and RFC 3161, a public hash-chained research trail, one SHA-256 chain hash, 668 tests that lock the decision rules and every number the article cites, and a post hoc diagnostic kit.

## At a glance

| | |
| --- | --- |
| What it is | Companion repository of an evaluation of arXiv:2610.39302, built on arXiv:2611.16182; version 1.0.0 |
| Studies | Eight, registered before they ran: 1, 2, 2b, 2c, 3, 4, 5 and 7; Study 6 was designed and not run ([`docs/findings.md`](docs/findings.md)) |
| Time-stamps | 17 OpenTimestamps proofs (Bitcoin) and RFC 3161 receipts (FreeTSA) over the pre-registrations and the heads of the research trail ([`timestamps/README.md`](timestamps/README.md)) |
| Decisions | 16 architecture decision records ([`docs/adr/`](docs/adr/README.md)) |
| Tests | 668 tests lock the decision rules and every number the article cites |
| Reproduce | Track 1: minutes on a CPU, no network. Track 2: hours, and a GPU for Study 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| Environment | Python 3.11 or 3.12; the exact environment of the frozen runs is in [`requirements.lock`](requirements.lock) |
| Not distributed | Flickr30k images and captions, encoder weights and the upstream code (fetched at pinned revisions, see [`NOTICE`](NOTICE)) |

## Quick start

Re-derive the decision files from the frozen outputs, run the tests, check the article's numbers and the research trail, and verify the seal (no model is trained and no network is used):

```bash
uv run --project . --python 3.12 --extra dev python run_all.py
```

or, without `uv`, install [`requirements.txt`](requirements.txt) and run `python run_all.py`. Expected output, abridged (timings vary):

```text
== re-derive from frozen outputs (temporary directory)
  ok   Study 2 decision: identical bytes (output/study2/decision.json) [1s]
  ok   Study 2b decision: identical bytes (output/study2b/decision.json) [1s]
  ...
  ok   Study 2c predictions (slow): identical bytes (data/study2c_predictions.json) [210s]
== tests
664 passed, 4 skipped in 71s
== article numbers
hashes: 0 problem(s) in the source files and scripts
  ...
169 of 169 numbers match; 0 do not
== research trail
  ...
research trail verified
== verify seal
seal holds: chain_hash 2d8848de7fcf9ad18a64629afb559538b5497f89a09bd51c7c9bd2ade83c74c6
provenance verified
```

On another operating system or linear-algebra library some of these lines read `bytes differ, ...` instead of `identical bytes`, and the Study 2c line counts the values that differ in cells whose spectral gap is below the band minimum, which no verdict reads; [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) gives what was measured on Linux and why no decision changes (ADR 0014).

The figures of the article are redrawn from the frozen files by [`scripts/make_figures.py`](scripts/make_figures.py), and the pictures of this page by [`assets/brand/make_brand.py`](assets/brand/make_brand.py); both need `matplotlib` 3.11 or newer, which is not part of the frozen environment.

## Results

Each row is read from the frozen file named in the last column; [`docs/findings.md`](docs/findings.md) has the details and the limits. Study 6 was designed and not run.

| Study | Question | Result | Frozen file |
| --- | --- | --- | --- |
| 1 | Does the theory of the paper reproduce at the pinned upstream commit? | 37 of 37 upstream test cases pass; the largest difference from the independent re-derivations is 5.3e-8 | `output/study1/` |
| 2 | Which minimizer does gradient training pick? | All eight combinations are `faulty` (a control cell fails) and the 80% rule is `undecidable` | `output/study2/decision.json` |
| 2b | Does a closed-form optimum predict linear encoders under observation noise? | `formula_verified`: 94 of 96 informative cells and 36 of 36 negative controls confirm | `output/study2b/decision.json` |
| 2c | What decides what a flexible encoder learns from same-state pairs? | Five hypotheses confirmed in synthetic worlds, one encoder family; nothing is said about real modalities | `output/study2c/decision.json` |
| 3 | What is the spectrum of the caption-pair kernel? (descriptive) | 29,000 images and 145,000 captions of Flickr30k; no verdict | `output/study3/results.json` |
| 4 | Does the read-out audit replicate? (GPU, three seeds) | D = 3.13 points, `inconclusive` under the registered bands; the mutual 10-NN audit replicates | `output/study4/decision.json` |
| 5 | Do the numbers quoted in the paper follow from its own quantities? | 172 of 185 items are recomputable; 157 match and 15 diverge (13 by rounding, 2 not explained) | `output/study5/results.json` |
| 7 | Do different encoders single out the same subspace of the caption pairing? | `the encoder decides` at k = 32: R .224 to .437 between encoders against .972 at chance | `output/study7/results.json` |

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-en-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-en.svg" width="100%" alt="Figure 1: predicted against measured R, log-log, with the registered tolerance band; 94 of 96 informative cells and 36 of 36 controls confirm">
</picture></p>

The closed-form prediction of R holds in 94 of 96 informative cells and 36 of 36 negative controls; the two cells that do not confirm sit just outside the registered tolerance band (Study 2b).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-en-dark.svg">
  <img src="output/figures/fig2-who-decides-en.svg" width="100%" alt="Figure 2: seed disagreement against observation noise in smooth and unstructured worlds, and cross-modal prediction against measurement">
</picture></p>

(a) In unstructured worlds the seed disagreement at the faithful end is .578 to .628 and lowest near the noise level of the largest operator gap; (b) the band cross-modal cells match the operator prediction in 30 of 30 (Study 2c, synthetic).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-en-dark.svg">
  <img src="output/figures/fig3-census-en.svg" width="100%" alt="Figure 3: split-half R at k = 32 and 128 against a permuted pairing, and R between the subspaces of three encoders against chance">
</picture></p>

At k = 32 the caption pairing identifies a subspace in each of three frozen encoders (split-half R about .04 against about .71 under a permuted pairing), and the subspaces of different encoders differ: R .224 to .437 against .972 at chance (Study 7).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-en-dark.svg">
  <img src="output/figures/fig4-readout-en.svg" width="100%" alt="Figure 4: R@1 and mutual 10-NN per seed for the good-view JEPA and the next-token model read at [SEP] or pooled; D = 3.13 points">
</picture></p>

Reading the next-token model at [SEP] leaves D = 3.13 points to the good-view JEPA, inconclusive under the registered 2.0-point band; G_s is above .25 in every seed; the mutual 10-NN audit replicates (Study 4).

The figures are drawn from the frozen files by [`scripts/make_figures.py`](scripts/make_figures.py) in the five languages of this page, with the claim each one carries named in the script and locked by [`tests/test_figures.py`](tests/test_figures.py).

## What is and isn't claimed

**Claimed**

- The convergence promised by the theorem is conditional: for linear encoders in the registered synthetic worlds, a closed-form formula predicted the cross-modal disagreement in 94 of 96 informative cells.
- On the caption pairing of one dataset, three frozen text encoders single out different subspaces at k = 32 (R .224 to .437, against .972 at chance).
- Reading the next-token model at [SEP] narrows the gap to the good-view JEPA to 3.13 points; with three seeds the registered rule is inconclusive.
- 157 of the 172 recomputable numbers of the evaluated paper match; two divergences are not explained by rounding.

**Not claimed**

- **That the theorem is wrong.** It is reproduced (Study 1) and found correct and conditional.
- **That the findings extend to real modalities or other encoder families.** Studies 2b and 2c are synthetic; Study 2c covers one encoder family.
- **That captions identify their image.** The census of Study 7 does not test it and covers the text side of one dataset.
- **That Study 4 replicates or refutes the paper's read-out audit.** Three seeds give a test of low power and the registered verdict is `inconclusive`.
- **Anything from the post hoc kit or the contrasts on the printed Table 7.** They are labelled post hoc and no claim rests on them.
- **Study 6.** It was designed and not run.

**Frozen, not re-runnable bit for bit**

- GPU training of Study 4 (hosted A100 runtime), the hosted runtimes themselves and the third-party downloads at pinned revisions.
- Time-stamps: they attest to dates and cannot be regenerated.
- The Study 7 embedding matrices are kept outside the repository; their hashes are in `output/study7/results.json`.

## Integrity

One SHA-256 `chain_hash` seals the code, the tests, the frozen evidence and the frozen results. The `chain_hash` below is the one of this version (read from [`output/provenance.json`](output/provenance.json)); it changes whenever a sealed file changes.

```text
2d8848de7fcf9ad18a64629afb559538b5497f89a09bd51c7c9bd2ade83c74c6
```

```bash
python make_provenance.py --verify          # recompute the seal
shasum -a 256 -c output/SHA256SUMS.txt      # every sealed file, with standard tools
python verify_trail.py                      # the public research trail
python verify_paper_numbers.py              # every number of the article, from its frozen file
```

`verify_trail.py` also lists the repository files that changed since their latest registration; that list is informational, and the command ends with `research trail verified`. The README, the documents under `docs/` other than the trail, the pictures and the recordings are outside the seal. To check a time-stamp yourself (the `ots` client is `pip install opentimestamps-client`; `ots verify` needs a Bitcoin node or block explorer):

```bash
cd timestamps
openssl ts -verify -in preregistration.sha256.tsr -queryfile preregistration.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt    # last line: Verification: OK
ots info preregistration.sha256.ots                        # attestations are listed offline with `ots info`
ots verify preregistration.sha256.ots
```

What each stamp seals is in [`timestamps/README.md`](timestamps/README.md); the research trail is explained in [`docs/research-trail/README.md`](docs/research-trail/README.md).

## Documentation

| Document | What it answers |
| --- | --- |
| [`docs/findings.md`](docs/findings.md) | What each study found, with the file of every number |
| [`docs/adr/`](docs/adr/README.md) | Why the repository is built the way it is: sixteen decision records |
| [`docs/kit.md`](docs/kit.md) | How to run the caption census on your own data (post hoc) |
| [`docs/code-reference.md`](docs/code-reference.md) | File by file: purpose, inputs, outputs of the sealed code |
| [`docs/research-trail/`](docs/research-trail/README.md) | The public projection of the hash-chained research trail |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | What re-runs, what cannot, and the two seals |
| [`timestamps/README.md`](timestamps/README.md) | What each time-stamp seals and how to verify it |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to report an error or propose a correction |
| [`SECURITY.md`](SECURITY.md) | How to report a security problem |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | The rules for taking part, in five languages |

The documents under `docs/`, the pre-registrations and the frozen outputs are in English only: dated documents and frozen files are not translated.

## Layout

```text
code/lantern/ the package: theory, the studies, the post hoc kit
scripts/      the scripts that ran each study; figures as code
tests/        decision rules and every number of the article, as assertions
data/         pre-registrations, amendments, frozen predictions, errata
output/       frozen results, the seal, the figures of the article
timestamps/   OpenTimestamps and RFC 3161 proofs
bundles/      the code that ran each registered run, hashed before the run
docs/         findings, the kit, the code reference, decision records, the research trail
colab/        replication notebook (opens in Google Colab) and the notebooks of Studies 2 and 4
assets/       banner, cards, figures for dark pages, the laboratory mark, terminal recordings
run_all.py, make_provenance.py, verify_trail.py, verify_paper_numbers.py
```

## Author

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores** — Codex Hash Research Laboratory (Codex Hash Ltda.)

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/Website-ulissesflores.com-1f6feb)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes%20CV-CNPq-0a7d3c)](http://lattes.cnpq.br/6905246706890561)

## Citation

Cite the article and the package separately, as below: the article by the DOI of its English edition, the package by its concept DOI. [`CITATION.cff`](CITATION.cff) holds the citation metadata in a form that citation tools read.

```bibtex
@techreport{flores2026lanternarticle,
  author      = {Flores, Carlos Ulisses},
  title       = {Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show},
  institution = {Codex Hash Research Laboratory},
  type        = {Codex Hash Research Report 2026-11},
  year        = {2026},
  doi         = {10.5281/zenodo.25534796},
  url         = {https://doi.org/10.5281/zenodo.25534796}
}

@software{flores2026lantern,
  author  = {Flores, Carlos Ulisses},
  title   = {Who Holds the Lantern? Replication package},
  year    = {2026},
  version = {1.0.0},
  doi     = {10.5281/zenodo.25534302},
  url     = {https://doi.org/10.5281/zenodo.25534302}
}
```

## License

Source code under **Apache-2.0** ([`LICENSE`](LICENSE)); documents, data, figures and frozen outputs under **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)). The laboratory mark in `assets/brand/` is outside both licences. Third-party material and terms are in [`NOTICE`](NOTICE); [`REUSE.toml`](REUSE.toml) states the policy file by file.

## Anchor references

- Evaluated paper: <https://arxiv.org/abs/2610.39302>
- Correction it builds on: <https://arxiv.org/abs/2611.16182>
- Upstream code: <https://github.com/galilai-group/prh-proof>
- OpenTimestamps: <https://opentimestamps.org>
- FreeTSA (RFC 3161): <https://freetsa.org>
