# Reproducibility

This repository is a frozen research companion. Its pre-registrations, outputs and time-stamps are never edited, so
reproducibility here has two halves that are checked in different ways. This page says which is which, what you can
re-run on a laptop, and what you cannot re-run bit for bit.

## The two seals

| Seal | What it covers | How it is checked | Can it be re-run? |
| --- | --- | --- | --- |
| **Derivation seal** | Every file that is a deterministic function of other frozen files: the five decision files (`output/study2/decision.json`, `output/study2b/decision.json`, `output/study2c/decision.json`, `output/study4/decision.json`, `output/study5/results.json`), the Study 3 re-derivation, `output/table7_contrasts.json`, `output/study2/linear_optimum.json`, and the frozen predictions `data/study2b_predictions.json` and `data/study2c_predictions.json` | `python run_all.py` recomputes each in a temporary directory and compares it with the frozen file | Yes, on a CPU, without network |
| **Evidence seal** | Everything that records an event: the pre-registrations and amendments, the raw per-cell and per-run outputs, logs, code bundles, time-stamps and the research trail | `python make_provenance.py --verify` (one SHA-256 `chain_hash`, `output/SHA256SUMS.txt`, an in-toto statement); `python verify_trail.py` for the research trail, which is checked on its own and is not part of the `chain_hash` (ADR 0011); and the `ots` and `openssl ts` commands in `timestamps/README.md` | No. It proves that frozen bytes are unchanged and when they existed; it does not regenerate them |

A pass of the first seal says: the verdicts follow from the frozen raw outputs and the frozen decision code. A pass of
the second says: the raw outputs, code and documents are the bytes that were stamped. Neither says that the study asked
the right question; the pre-registrations and `docs/findings.md` state what each study can and cannot show.

## Track 1: light (minutes, CPU)

```bash
uv run --project . --python 3.12 --extra dev python run_all.py          # under 5 minutes on the machine used for the seal
python run_all.py --skip-slow                                # leaves out the Study 2c predictions regeneration
```

Without `uv`, install `requirements.txt` (the CPU build of PyTorch is enough) and run `python run_all.py`. The local
environment is pinned in `requirements.lock` and `uv.lock`; Study 4 ran on a hosted one, recorded in each `DONE.json`
under `output/study4/registered/`.

The figures are drawn from the frozen outputs by `scripts/make_figures.py`, which needs `matplotlib` 3.11 or newer
(not part of the frozen environment, so that the environment of the registered runs stays unchanged; the Hebrew
figures need the bidirectional text layout of that version):

```bash
uv run --project . --python 3.12 --with matplotlib python scripts/make_figures.py   # 4 figures x 5 languages, SVG + PNG
```

`run_all.py` does five things and stops at the first failure:

1. Re-derives the files in the first row of the table above, writing only to a temporary directory, and compares each
   with the frozen file: identical bytes, or, for floating-point linear algebra (the predictions, the linear optimum,
   the Study 3 re-derivation, the Study 4 decision), equal JSON within a relative tolerance of 1e-9, reported as such.
   The Study 2c predictions are compared the way the registered decision rule reads them (see "Study 2, 2b, 2c and 4
   across machines" below and ADR 0014).
2. Runs the test suite (`python -m pytest -q`).
3. Runs `verify_paper_numbers.py`: recomputes each of the 169 numbers listed in `data/paper_numbers.json`
   from its frozen source file, after checking the SHA-256 of that file and of the script that produced it.
4. Runs `verify_trail.py`: recomputes every link of the public research trail and matches the stamped heads.
5. Runs `make_provenance.py --verify`.

It ends with the line `provenance verified`. Last measured wall time on the machine used for the seal: 284 seconds for the full default run (of which the Study 2c predictions take about 211 seconds and the tests about 72 seconds); `--skip-slow` is faster by about the cost of the Study 2c predictions. On a 4-core x86-64 Linux laptop the Study 2c predictions alone take about 25 minutes.

## Track 2: full (hours, plus a GPU for Study 4)

Nothing below runs in the default entry point. Every registered run is guarded by an environment variable, refuses to
overwrite a result and was run once; to repeat one, write to a new directory outside `output/`.

| Study | Command or path | Cost | Notes |
| --- | --- | --- | --- |
| 1, upstream half | `scripts/study1_upstream.py` | minutes, network | Runs the upstream theory tests at the pinned commit. |
| 1, cross-check | `scripts/study1_crosscheck.py` | minutes, network | Compares upstream functions with `lantern.theory` on 60 worlds. |
| 2 | `LANTERN_RUN_REGISTERED_GRID=1 python scripts/study2_grid_parallel.py --out <dir> --workers 12` | about 6 to 8 hours on 12 CPU processes (Amendment 3) | 288 cells of 20 encoder pairs, float64, single-threaded processes (Amendment 3). |
| 2b | `LANTERN_RUN_STUDY2B=1 python scripts/study2b_parallel.py --out <dir> --workers 12` | CPU, many cells in parallel processes | Checks the predictions file hash first. |
| 2c | `LANTERN_RUN_STUDY2C=1 python scripts/study2c_parallel.py --out <dir> --workers 12` | CPU, many cells in parallel processes | 42 cells of 20 pairs. |
| 3 | `scripts/study3_run.py` | CPU | Needs the Flickr30k annotation file at the pinned revision and `sentence-transformers`. |
| 4 | `colab/study4_replication.ipynb` | six trainings on an A100 runtime; 123.73 compute units in total (Amendment 4) | Pilot mode first, then registered mode. Decision: `scripts/study4_decide.py`. |
| 7 | `LANTERN_RUN_STUDY7=1 python scripts/study7_run.py --run ...` | CPU | Needs the Flickr30k file and three local encoders at the pinned revisions; refuses files whose SHA-256 differs. |

The code that ran is the code in `bundles/`, one archive per registered run, made by `scripts/make_bundle.py`; the
SHA-256 of each archive was recorded in the research trail before its run, and `verify_trail.py` matches the archives
to the trail.

## What cannot be re-run bit for bit

- **GPU training (Study 4).** The six registered trainings ran on a hosted A100 runtime. GPU kernels are not
  deterministic across devices, drivers and library builds, so a second run will give different numbers. The decision
  rules were written with that in mind (three seeds, decision bands), and the raw outputs of the run are in
  `output/study4/registered/`. Per-run device, driver and command are recorded in each `DONE.json`.
- **The Study 4 training logs are verbatim.** The logs under `output/study4/` are the unedited console output of the
  upstream training framework. They are kept byte for byte because the registered runs' own checksum list
  (`output/study4/registered/SHA256SUMS.txt`), the seal and the time-stamped research trail commit to these bytes. They
  therefore carry what the framework prints: the ephemeral hostname of the hosted container, kernel and driver
  versions, working paths on the runtime and on the mounted drive, and pointers to the framework's own developer
  documentation. None of it identifies a person (ADR 0013).
- **Hosted runtimes.** The Colab runtime, its Python and library versions, and its time limits are outside this
  repository. The notebook records what it can.
- **Downloads.** The Flickr30k annotations, the encoders and the upstream repositories are fetched from third parties at
  pinned revisions (see `NOTICE`). Their continued availability is not under our control. Hashes of every file that
  entered Studies 3 and 7 are recorded in the corresponding results, and runs refuse files that differ.
- **Study 2, 2b, 2c and 4 across machines.** Amendment 3 states that the registered CPU results are bit-reproducible on
  CPU. On the machine used for the seal (Apple silicon, macOS) `run_all.py` reproduces every file byte for byte. On a
  second machine (x86-64 Linux, Ubuntu 24.04, OpenBLAS; Python 3.11 with numpy 2.4.6 and scipy 1.17.1, and Python 3.12
  with numpy 2.5.5 and scipy 1.18.1; measured on 2026-12-19) every decision file re-derives byte for byte except the
  Study 4 decision, and four files differ in their bytes, never in a verdict, under both versions. The Study 2c
  predictions and Study 4 decision regenerated under Python 3.12 are kept in `output/crossplatform/linux-x86_64/` with
  their environment, and `tests/test_provenance.py` asserts the Study 2c and Study 4 numbers below. The
  continuous-integration job repeats every comparison under Python 3.11 and 3.12.
  - The Study 2 linear optimum and the Study 2b predictions agree within a relative tolerance of 1e-9, as `run_all.py`
    reports; those two regenerated files are not kept.
  - The Study 4 decision differs only in four effective ranks, in the 15th significant digit (largest relative
    difference below 2e-15); every verdict and flag is identical.
  - The Study 2c predictions keep every flag, eigenvalue, gap, `sigma*` and `sigma_c`, and every value of the 55 band
    entries, the 30 band cross-modal pairs and the 7 discriminating cells, within 1e-9. 1,999 other values differ.
    1,728 of them are in cells whose spectral gap is exactly zero (the unstructured worlds at sigma 0.5 and 1): the
    operator does not determine its top eigenvectors there, each library returns its own basis (entries differ by up
    to 6.4), and the precision, `R_pred` and alternative `R` computed from that basis change with it. The other 271 are
    in cells whose smallest gap lies between 3.9e-7 and 5.2e-5, and differ by at most 1.25e-9. The band of the
    registration requires a gap of at least 0.005, so no verdict reads any of them.

  `run_all.py` therefore allows the 1e-9 tolerance only for files produced by floating-point linear algebra and says so
  when it uses it. It compares the Study 2c predictions strictly except where the gap is below the band minimum and the
  rule does not read the value; there it prints how many values differ and by how much (ADR 0014). One consequence is
  worth stating: the Study 2c decision file reports, descriptively, medians measured at training time against the frozen
  eigenvectors of every cell (`R_fit` where modality A is outside the band, and `R_fit_B`). Where the gap is zero those
  medians depend on the basis the sealing machine returned and are not properties of the operator; no verdict reads
  them. The frozen predictions, whose SHA-256 is recorded in the registration, stay the registered ones; a regenerated
  file is only compared.
- **The Study 7 embeddings.** The embedding matrices are kept outside the repository; their hashes are in
  `output/study7/results.json`.
- **Time-stamps.** They attest to dates and cannot be regenerated. All 17 OpenTimestamps proofs were anchored in a
  Bitcoin block by 2026-12-19 (see `timestamps/README.md`).

## Environment

Python 3.11 or 3.12. Tests and Track 1 need `numpy`, `scipy`, `torch`, `pandas` and `pytest`. `sentence-transformers` is
needed only to re-embed captions. Lint: `ruff`, `interrogate` (docstring coverage 100%), `reuse`. The CI workflow in
`.github/workflows/ci.yml` runs Track 1 on Python 3.11 and 3.12.
