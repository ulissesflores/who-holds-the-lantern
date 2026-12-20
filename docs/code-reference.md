# Code reference

Every code and notebook file of this repository, with its purpose, inputs, outputs, how to run it, its status, author and licence.
All files carry the author `Carlos Ulisses Flores (Codex Hash Ltda.)`, ORCID 0000-0002-6034-7765.
Statuses: *registered, Study N* (written before the registered run it belongs to, and part of its record), *post hoc* (written after results existed; reports diagnosis or release tooling only), *infrastructure* (integrity, packaging and verification; not a study).
Files that are listed in a pre-registration or whose hash was recorded before a run are never edited: this page is where their behaviour is documented.
Coverage: every `.py` and `.ipynb` file under `code/`, `scripts/`, `colab/`, `tests/` and `assets/`, plus `run_all.py`, `make_provenance.py`, `verify_trail.py` and `verify_paper_numbers.py`, appears below exactly once.

| File | Status | Licence |
| --- | --- | --- |
| [`code/lantern/__init__.py`](#codelantern__init__py) | infrastructure (package of the registered and post hoc modules) | Apache-2.0 |
| [`code/lantern/kit.py`](#codelanternkitpy) | post hoc (released tool, not a registered study) | Apache-2.0 |
| [`code/lantern/study2.py`](#codelanternstudy2py) | registered, Study 2 | Apache-2.0 |
| [`code/lantern/study2b.py`](#codelanternstudy2bpy) | registered, Study 2b | Apache-2.0 |
| [`code/lantern/study2c.py`](#codelanternstudy2cpy) | registered, Study 2c | Apache-2.0 |
| [`code/lantern/study3.py`](#codelanternstudy3py) | registered, Study 3 (descriptive) | Apache-2.0 |
| [`code/lantern/study4.py`](#codelanternstudy4py) | registered, Study 4 (decision procedure) | Apache-2.0 |
| [`code/lantern/study5.py`](#codelanternstudy5py) | registered, Study 5 | Apache-2.0 |
| [`code/lantern/study7.py`](#codelanternstudy7py) | registered, Study 7 | Apache-2.0 |
| [`code/lantern/theory.py`](#codelanterntheorypy) | registered, Study 1 (re-derivation half) | Apache-2.0 |
| [`scripts/lantern_census.py`](#scriptslantern_censuspy) | post hoc (command line of the census kit) | Apache-2.0 |
| [`scripts/make_figures.py`](#scriptsmake_figurespy) | post hoc (figures of the article drawn from registered results) | Apache-2.0 |
| [`scripts/make_bundle.py`](#scriptsmake_bundlepy) | infrastructure (code bundle recorded before each registered run, Amendment 2.5) | Apache-2.0 |
| [`scripts/study1_crosscheck.py`](#scriptsstudy1_crosscheckpy) | post hoc (cross-check of Study 1) | Apache-2.0 |
| [`scripts/study1_upstream.py`](#scriptsstudy1_upstreampy) | registered, Study 1 (upstream half) | Apache-2.0 |
| [`scripts/study2_decide.py`](#scriptsstudy2_decidepy) | registered, Study 2 (decision procedure) | Apache-2.0 |
| [`scripts/study2_diagnostics.py`](#scriptsstudy2_diagnosticspy) | post hoc (development diagnostics of Study 2) | Apache-2.0 |
| [`scripts/study2_grid_parallel.py`](#scriptsstudy2_grid_parallelpy) | registered, Study 2 (execution path, Amendment 3) | Apache-2.0 |
| [`scripts/study2_linear_optimum.py`](#scriptsstudy2_linear_optimumpy) | post hoc (closed-form diagnosis after the Study 2 run) | Apache-2.0 |
| [`scripts/study2b_decide.py`](#scriptsstudy2b_decidepy) | registered, Study 2b (decision procedure) | Apache-2.0 |
| [`scripts/study2b_parallel.py`](#scriptsstudy2b_parallelpy) | registered, Study 2b (execution path) | Apache-2.0 |
| [`scripts/study2b_predict.py`](#scriptsstudy2b_predictpy) | registered, Study 2b (frozen predictions) | Apache-2.0 |
| [`scripts/study2c_decide.py`](#scriptsstudy2c_decidepy) | registered, Study 2c (decision procedure) | Apache-2.0 |
| [`scripts/study2c_parallel.py`](#scriptsstudy2c_parallelpy) | registered, Study 2c (execution path) | Apache-2.0 |
| [`scripts/study2c_predict.py`](#scriptsstudy2c_predictpy) | registered, Study 2c (frozen predictions) | Apache-2.0 |
| [`scripts/study3_rederive.py`](#scriptsstudy3_rederivepy) | registered, Study 3 (descriptive; second reading added after the run, see data/STUDY3-NOTES.md) | Apache-2.0 |
| [`scripts/study3_run.py`](#scriptsstudy3_runpy) | registered, Study 3 (descriptive) | Apache-2.0 |
| [`scripts/study4_decide.py`](#scriptsstudy4_decidepy) | registered, Study 4 (decision procedure) | Apache-2.0 |
| [`scripts/study5_run.py`](#scriptsstudy5_runpy) | registered, Study 5 | Apache-2.0 |
| [`scripts/study7_run.py`](#scriptsstudy7_runpy) | registered, Study 7 | Apache-2.0 |
| [`scripts/table7_contrasts.py`](#scriptstable7_contrastspy) | post hoc (arithmetic on the printed Table 7 of the evaluated paper) | Apache-2.0 |
| [`colab/study2_grid.ipynb`](#colabstudy2_gridipynb) | registered, Study 2 (execution path of Amendment 2.5, superseded by Amendment 3: the registered grid ran on a local CPU) | Apache-2.0 |
| [`colab/replication.ipynb`](#colabreplicationipynb) | infrastructure (zero-setup replication, Track 1) | Apache-2.0 |
| [`colab/study4_replication.ipynb`](#colabstudy4_replicationipynb) | registered, Study 4 (GPU runs) | Apache-2.0 |
| [`tests/test_kit.py`](#teststest_kitpy) | post hoc (tests of the census kit) | Apache-2.0 |
| [`tests/test_brand.py`](#teststest_brandpy) | post hoc (locks the numbers drawn in the README pictures) | Apache-2.0 |
| [`tests/test_figures.py`](#teststest_figurespy) | post hoc (locks the claim of each figure of the article) | Apache-2.0 |
| [`tests/test_paper_numbers.py`](#teststest_paper_numberspy) | post hoc (ties every number of the article to the frozen files) | Apache-2.0 |
| [`tests/test_preregistration.py`](#teststest_preregistrationpy) | infrastructure (guards the frozen pre-registration) | Apache-2.0 |
| [`tests/test_provenance.py`](#teststest_provenancepy) | infrastructure (seal and entry point) | Apache-2.0 |
| [`tests/test_study2.py`](#teststest_study2py) | registered, Study 2 (infrastructure tests) | Apache-2.0 |
| [`tests/test_study2_decide.py`](#teststest_study2_decidepy) | registered, Study 2 (decision procedure tests) | Apache-2.0 |
| [`tests/test_study2b.py`](#teststest_study2bpy) | registered, Study 2b (tests) | Apache-2.0 |
| [`tests/test_study2c.py`](#teststest_study2cpy) | registered, Study 2c (tests) | Apache-2.0 |
| [`tests/test_study3.py`](#teststest_study3py) | registered, Study 3 (tests) | Apache-2.0 |
| [`tests/test_study4.py`](#teststest_study4py) | registered, Study 4 (tests) | Apache-2.0 |
| [`tests/test_study5.py`](#teststest_study5py) | registered, Study 5 (tests) | Apache-2.0 |
| [`tests/test_study7.py`](#teststest_study7py) | registered, Study 7 (tests) | Apache-2.0 |
| [`tests/test_table7_contrasts.py`](#teststest_table7_contrastspy) | post hoc (tests of the Table 7 contrasts) | Apache-2.0 |
| [`tests/test_theory_rederived.py`](#teststest_theory_rederivedpy) | registered, Study 1 (re-derivation tests) | Apache-2.0 |
| [`tests/test_trail.py`](#teststest_trailpy) | infrastructure (guards the research trail projection) | Apache-2.0 |
| [`run_all.py`](#run_allpy) | infrastructure (single entry point) | Apache-2.0 |
| [`make_provenance.py`](#make_provenancepy) | infrastructure (integrity seal) | Apache-2.0 |
| [`verify_trail.py`](#verify_trailpy) | infrastructure (verification of the public research trail) | Apache-2.0 |
| [`verify_paper_numbers.py`](#verify_paper_numberspy) | post hoc (verification of the article; not a study) | Apache-2.0 |
| [`assets/brand/make_brand.py`](#assetsbrandmake_brandpy) | post hoc (README pictures drawn from registered results) | Apache-2.0 |

## code/

### `code/lantern/__init__.py`

- **Purpose:** Keep every number of the evaluation traceable to code in this repository.
- **Inputs:** See the individual modules.
- **Outputs:** See the individual modules.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest`
- **Status:** infrastructure (package of the registered and post hoc modules).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/kit.py`

- **Purpose:** Let anyone ask, of their own embeddings: how strongly do views of the same item co-vary inside the span of these features (restricted spectrum), is the top-k subspace identified at this sample size (C2), can the faithful end be certified (C3), and do different encoders give the same item-level representation (C4).
- **Inputs:** A dict of map name to float array `(n_items * views_per_item, d)`.
- **Outputs:** A JSON-serialisable dict (`census`) and a Markdown string (`report_markdown`).
- **How to run:** `python scripts/lantern_census.py --map a=a.npy --views-per-item 5 --out report.json`; see `docs/kit.md`.
- **Status:** post hoc (released tool, not a registered study).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study2.py`

- **Purpose:** Test thesis (a) of the pre-registration: with same-state positives the minimizer is not unique for `k < |Z| - 1`, so gradient training need not make two modalities agree. Implements `data/PREREGISTRATION.md` (Study 2) as clarified by Amendment 1.
- **Inputs:** Command-line options (see `--help`). `--grid` additionally requires the environment variable `LANTERN_RUN_REGISTERED_GRID=1` and is meant to be run exactly once.
- **Outputs:** One JSON file per cell in the output directory: the 20 R values (primary state-level and secondary literal), final losses, convergence flags, the analytic minimum, and timing.
- **How to run:** Development runs, never on the registered grid: uv run --project . --python 3.12 --extra dev python -m lantern.study2 --off-grid --out output/study2-offgrid
- **Status:** registered, Study 2.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study2b.py`

- **Purpose:** Provide the frozen cell list (156 decision and descriptive cells plus 4 secondary MLP cells), the worlds (including the new `twin` arm), the closed-form predictions, and the runner that trains three streams per pair (modality A, modality B and a second encoder A') and evaluates them as Study 2 does.
- **Inputs:** Command-line options (see `--help`). `--run` additionally requires the environment variable `LANTERN_RUN_STUDY2B=1` and a predictions file whose SHA-256 equals the value recorded in section 8 of the registration; it is meant to be run exactly once.
- **Outputs:** One JSON file per cell in the output directory (`w<world>_<cell id>.json`): the per-pair R of A-B and A-A', fixed-set losses of the three streams, convergence flags, timing and versions.
- **How to run:** Development smoke run, never on the registered worlds: uv run --project . --python 3.12 --extra dev python -m lantern.study2b --smoke --out /path/to/scratch
- **Status:** registered, Study 2b.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study2c.py`

- **Purpose:** Test, on trained nonlinear encoders, whether the top eigenspace of the confusion operator decides the representation where the operator has a gap, and what decides where it does not. This module holds the worlds, operators, cell list, seeds and the per-cell runner; the decision rules live in `scripts/study2c_decide.py`.
- **Inputs:** Command-line options (see `--help`). `--run` additionally requires the environment variable `LANTERN_RUN_STUDY2C=1` and a predictions file whose SHA-256 equals the value recorded in section 8 of the registration; it is meant to be run exactly once.
- **Outputs:** One JSON file per cell in the output directory (`w<world>_<cell id>.json`): the raw per-state means of both evaluation sets of every stream of every pair, the section 5 measures already computed (R between streams, evaluation floors, fit, continuation and principal-component R), NaN counts, timing and library versions.
- **How to run:** Development smoke run, never on the registered worlds: uv run --project . --python 3.12 --extra dev python -m lantern.study2c --smoke --out /path/to/scratch
- **Status:** registered, Study 2c.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study3.py`

- **Purpose:** Descriptive study of the pairing used by the evaluated paper (no prediction). For every threshold `tau` the entry `W[i, j]` is the number of ordered caption pairs (one caption of image `i`, one of image `j`; for `i == j` this includes each caption paired with itself) whose cosine similarity under a sentence encoder is strictly greater than `tau`.
- **Inputs:** The annotation table of the public Flickr30k captions (columns `filename`, `img_id`, `split`, `raw` with `raw` a JSON list of captions) and the public sentence encoder `sentence-transformers/all-MiniLM-L6-v2` at a pinned revision. Captions are never copied into this repository.
- **Outputs:** Pure functions returning NumPy arrays and dictionaries; the driver script `scripts/study3_run.py` writes `output/study3/results.json` and the spectra.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study3_run.py --help` and `pytest tests/test_study3.py`.
- **Status:** registered, Study 3 (descriptive).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study4.py`

- **Purpose:** Fix the decision procedure in code before any registered result exists, so that the verdicts cannot depend on the data. Conventions and choices (each marked `registered text ambiguous:` where it is defined) ---------------------------------------------------------------------------------------- Upstream prints fractions with four decimals.
- **Inputs:** A folder with one sub-folder per run, `<arm>-s<seed>` (arm `jepa` or `ntp`), each holding `align_default.txt` (stdout of `evaluate.py align` for the default read-out), for `ntp` also `align_last_token.txt`; and the embedding dumps `emb_default/embeddings/*.pt` (for `ntp` also `emb_last_token/embeddings/*.pt`) written by `evaluate.py embed`, from which the effective rank is computed here.
- **Outputs:** A plain dictionary (see `decide`); `scripts/study4_decide.py` writes it as JSON.
- **How to run:** Imported by `scripts/study4_decide.py`; `uv run --project . --python 3.12 --extra dev pytest tests/test_study4.py` exercises it on synthetic outputs.
- **Status:** registered, Study 4 (decision procedure).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study5.py`

- **Purpose:** Pre-registered Study 5: "Every number quoted from the paper is recomputed from primary quantities in its tables and parameters. Tolerance: half a unit of the last reported digit." The tolerance is applied to the printed (reported) value and is inclusive (a difference of exactly half a unit is a match). Every item gets one of three verdicts: `match`, `divergence` or `not_recomputable`.
- **Inputs:** The JSON file above. Each item names an operation from `OPS`, the input identifiers it consumes, the reported value, and its location and quotation in the paper.
- **Outputs:** A dictionary (`run`) with the summary counts and one record per item: recomputed value, tolerance, absolute difference, verdict, rounding interval and explanation flag.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study5_run.py` writes `output/study5/results.json`; `pytest tests/test_study5.py` pins every value.
- **Status:** registered, Study 5.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/study7.py`

- **Purpose:** Measure the spectrum of the pair operator restricted to the linear span of fixed text features (C1, descriptive), say whether its top-k subspace is identified at this sample size (C2), whether the faithful end can be certified (C3) and whether different encoders give the same image-level representation (C4). Everything here is deterministic given the features and the seeds.
- **Inputs:** Caption feature arrays; local directories of the two transformer encoders (no network). The pinned dataset, model revisions and file hashes are module constants (`EXPECTED_FILES`).
- **Outputs:** Spectra, split-half R and angles, null values, bootstrap intervals, cross-map R and labels as plain Python or NumPy objects.
- **How to run:** Imported by `scripts/study7_run.py`; `uv run --project . --python 3.12 --extra dev pytest tests/test_study7.py` exercises it on synthetic data.
- **Status:** registered, Study 7.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `code/lantern/theory.py`

- **Purpose:** Provide the building blocks that `tests/test_theory_rederived.py` uses to check each statement numerically: random worlds with a prescribed marginal, spectral embeddings, the objective of Proposition 1, orthogonal Procrustes, and nuisance (observation-level) worlds.
- **Inputs:** Pseudo-random generators (`numpy.random.Generator`) supplied by the caller.
- **Outputs:** Plain numpy arrays and dictionaries; no files are written.
- **How to run:** Imported by the tests: `uv run --project . --python 3.12 --extra dev pytest tests/test_theory_rederived.py`.
- **Status:** registered, Study 1 (re-derivation half).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

## scripts/

### `scripts/lantern_census.py`

- **Purpose:** Give a no-code way to apply the census to paired data (several views per item). No network access and no model loading: bring your own embeddings.
- **Inputs:** `--map name=path.npy` (repeatable): float array `(n_items * views_per_item, d)`, rows in item-major order. `--views-per-item`, `--k` (repeatable), `--splits`, `--boot`, `--seed`.
- **Outputs:** `--out` JSON file and `--markdown` report; the Markdown is also printed when neither output file is given.
- **How to run:** `python scripts/lantern_census.py --map a=a.npy --map b=b.npy --views-per-item 5 --out report.json --markdown report.md`
- **Status:** post hoc (command line of the census kit).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/make_figures.py`

- **Purpose:** Draw the four figures of the article from the frozen result files, one claim per figure (the claim map is in the module docstring), in five languages; Hebrew is drawn right to left.
- **Inputs:** `output/study2b/decision.json`, `output/study2c/decision.json`, `data/study2c_predictions.json`, `output/study7/results.json`, `output/study4/decision.json` and the texts in `scripts/figure_labels.json`.
- **Outputs:** `output/figures/<figure>-<lang>.{svg,png}`: 4 figures x 5 languages, vector SVG and 300 dpi PNG. Nothing is recomputed and nothing random changes a plotted value.
- **How to run:** `uv run --project . --python 3.12 --with matplotlib python scripts/make_figures.py` (matplotlib 3.11 or newer, which is not part of the frozen environment).
- **Status:** post hoc (figures of the article drawn from registered results).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/make_bundle.py`

- **Purpose:** Let the hash of the exact code that produces the registered results be recorded before the run, and re-verified on the hosted runtime before it starts.
- **Inputs:** The repository tree (caches and `*.egg-info` are skipped).
- **Outputs:** `<out>/lantern-study2-<first 12 hex of sha256>.tar.gz`; the full SHA-256 and the path are printed.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/make_bundle.py` with `--out <dir outside repo>`.
- **Status:** infrastructure (code bundle recorded before each registered run, Amendment 2.5).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study1_crosscheck.py`

- **Purpose:** Study 1, re-derivation half: report where two independent implementations of the same statements agree, and by how much.
- **Inputs:** Network access to the upstream repository, or `--source` (URL or path of a mirror). The clone goes into a temporary directory and HEAD is asserted to equal the pinned commit. Only numpy is needed by the upstream module, which is loaded from the file without importing its package.
- **Outputs:** `output/study1/crosscheck.json`: maximum absolute differences per quantity, number of worlds, commit, and source (`github` or `local-mirror`).
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study1_crosscheck.py [--source URL]`
- **Status:** post hoc (cross-check of Study 1).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study1_upstream.py`

- **Purpose:** Reproduce, unchanged, the authors' own checks of the paper's theory so that the independent re-derivations in `code/lantern/theory.py` have a reference point.
- **Inputs:** None. Needs network access to GitHub and the packages numpy, torch, scipy and pytest in the current interpreter. The upstream `conftest.py` and `prh/__init__.py` import the full training stack (pyarrow, transformers, PIL, stable-pretraining), which the theory tests do not use. So pytest runs with `--noconftest` and `prh` is registered as a bare namespace package, which loads `prh/theory.py` unmodified.
- **Outputs:** `output/study1/upstream.json` (commit, test-function count, case count, passed, failed, library versions) and `output/study1/upstream.log` (pytest output, temporary path replaced by `<tmp>`).
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study1_upstream.py`
- **Status:** registered, Study 1 (upstream half).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2_decide.py`

- **Purpose:** Fix the decision procedure in code before any registered result exists, so the verdict cannot depend on the data.
- **Inputs:** `--grid-dir`: directory of per-cell JSON results written by `lantern.study2 --grid`.
- **Outputs:** `output/study2/decision.json` (or `--out`): per (|Z|, arm, encoder) validity of the control cells, rendering rank and condition number, the P2.2 counted cells, pass fraction and verdict. Exit code 0 whatever the verdict; 1 if the directory is incomplete.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study2_decide.py --grid-dir <dir>`
- **Status:** registered, Study 2 (decision procedure).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2_diagnostics.py`

- **Purpose:** Provide evidence for a dated amendment to the training recipe and the sigma > 0 convergence criterion before the registered grid is run. No registered result is produced here.
- **Inputs:** Command line: one of `d1`, `d2`, `d3`.
- **Outputs:** One JSON per run in `output/study2-diagnostics/`, with the run's settings and timing.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study2_diagnostics.py d1` (also `d2`, `d3`, `recipe`)
- **Status:** post hoc (development diagnostics of Study 2).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2_grid_parallel.py`

- **Purpose:** Amendment 3 moves the registered grid from a hosted GPU to local CPU processes, because a pilot showed one CPU thread is faster per pair than a T4 in float64 and the per-pair time does not improve with more threads. Each process runs `python -m lantern.study2 --grid --shard I/N --threads 1`; shard `I` takes the cells whose index in the full grid is `I` modulo `N`.
- **Inputs:** `--out`: grid result directory (one JSON per cell). `--workers`: number of processes. The environment variable `LANTERN_RUN_REGISTERED_GRID=1` must be set, as for `--grid`.
- **Outputs:** Cell results in `--out`; one log per shard in `<out>/../logs/`. Exit code 0 only if every shard exits 0.
- **How to run:** `LANTERN_RUN_REGISTERED_GRID=1 python scripts/study2_grid_parallel.py --out output/study2/grid --workers 12` (run once; see REPRODUCIBILITY.md)
- **Status:** registered, Study 2 (execution path, Amendment 3).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2_linear_optimum.py`

- **Purpose:** Post hoc diagnosis of the registered Study 2 run (not a registered analysis). It tests whether the P2.1 failures of linear cells are a property of the design (the control is not unique once noise is added, or the shared rendering cannot represent the solution) rather than of training.
- **Inputs:** None; the world of every cell is rebuilt with the registered seed (`lantern.study2`).
- **Outputs:** `output/study2/linear_optimum.json` and a table on standard output with, per predicted cell with a linear encoder (k in {4, 8}): the predicted R at the exact optimum, the measured median R of the registered run, the optimal loss and the analytic minimum of the unrestricted problem.
- **How to run:** : uv run --project . --python 3.12 python scripts/study2_linear_optimum.py
- **Status:** post hoc (closed-form diagnosis after the Study 2 run).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2b_decide.py`

- **Purpose:** Fix the decision procedure in code before any registered result exists, so the verdict cannot depend on the data.
- **Inputs:** `--results`: directory of per-cell JSON results written by `lantern.study2b --run`. `--predictions`: `data/study2b_predictions.json`.
- **Outputs:** `--out` (default `output/study2b/decision.json`): verdict, counts, per-cell outcome of the decision cells, and the descriptive and secondary cells reported separately (never counted). Exit code 0 whatever the verdict; 1 if the grid is incomplete (verdict `incomplete`).
- **How to run:** `uv run --project . --python 3.12 python scripts/study2b_decide.py --results <dir>`
- **Status:** registered, Study 2b (decision procedure).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2b_parallel.py`

- **Purpose:** Spread the 160 cells of Study 2b over local processes without changing the registered recipe, seeds or per-cell evaluation seeds. Atomic writes and resume-by-cell come from `lantern.study2b`; no cell is ever rerun.
- **Inputs:** `--out`: result directory (one JSON per cell). `--predictions`: the frozen predictions file. `--workers`: number of processes. The environment variable `LANTERN_RUN_STUDY2B=1` must be set, as for `--run`.
- **Outputs:** Cell results in `--out`; one log per shard in `<out>/../logs-2b/`. Exit code 0 only if every shard exits 0.
- **How to run:** `LANTERN_RUN_STUDY2B=1 python scripts/study2b_parallel.py --out output/study2b/grid --workers 12`
- **Status:** registered, Study 2b (execution path).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2b_predict.py`

- **Purpose:** Freeze the prediction tested by `data/STUDY2B-PREREGISTRATION.md` (section 4) before any training on the registered worlds. The file's SHA-256 is recorded in section 8 of the registration, and the registered run refuses to start if the file differs.
- **Inputs:** None; every world is rebuilt from the registered seeds.
- **Outputs:** `data/study2b_predictions.json` (deterministic, indent 1) and a summary on standard output: cell counts, informative cells (R_pred(A-B) >= 0.01), negative controls and the range of R_pred(A-B) per arm.
- **How to run:** `uv run --project . --python 3.12 python scripts/study2b_predict.py`
- **Status:** registered, Study 2b (frozen predictions).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2c_decide.py`

- **Purpose:** Fix the decision procedure in code before any registered result exists, so the verdicts cannot depend on the data.
- **Inputs:** `--results`: directory of per-cell JSON results written by `lantern.study2c --run`. `--predictions`: `data/study2c_predictions.json`.
- **Outputs:** `--out` (default `output/study2c/decision.json`): one verdict per hypothesis (`confirmed`, `partial`, `refuted` or `not testable`) with the per-cell and per-world evidence, the cells and worlds that were not assessable, the NaN pair counts, the corrected medians of every cell and the descriptive disattenuated medians. Exit code 0 whatever the verdicts; 1 if a cell is missing (`incomplete`);
- **How to run:** `uv run --project . --python 3.12 python scripts/study2c_decide.py --results <dir>`
- **Status:** registered, Study 2c (decision procedure).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2c_parallel.py`

- **Purpose:** Spread the 42 cells of Study 2c over local processes without changing the registered recipe, seeds or per-cell evaluation seeds. Atomic writes and resume-by-cell come from `lantern.study2c`; no cell is ever rerun.
- **Inputs:** `--out`: result directory (one JSON per cell). `--predictions`: the frozen predictions file. `--workers`: number of processes. The environment variable `LANTERN_RUN_STUDY2C=1` must be set, as for `--run`.
- **Outputs:** Cell results in `--out`; one log per shard in `<out>/../logs-2c/`. Exit code 0 only if every shard exits 0.
- **How to run:** `LANTERN_RUN_STUDY2C=1 python scripts/study2c_parallel.py --out output/study2c/grid --workers 12`
- **Status:** registered, Study 2c (execution path).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study2c_predict.py`

- **Purpose:** Freeze the predictions tested by `data/STUDY2C-PREREGISTRATION.md` (section 4) before any training on the registered worlds. The file's SHA-256 is recorded in section 8 of the registration, and the registered run refuses to start if the file differs.
- **Inputs:** None; every world is rebuilt from the registered seeds.
- **Outputs:** `data/study2c_predictions.json` (deterministic, indent 1) and a summary on standard output: per world `sigma*`, band sigmas of modality A, `sigma_c` per modality, the discriminating cells and the file SHA-256.
- **How to run:** `uv run --project . --python 3.12 python scripts/study2c_predict.py`
- **Status:** registered, Study 2c (frozen predictions).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study3_rederive.py`

- **Purpose:** The pre-registration excludes only the global constant mode, so eigenvalue 1 keeps multiplicity `C - 1` when the graph has `C` components (`literal`, primary). The spectrum with one constant mode removed per component is kept as `per_component` (descriptive, not pre-registered).
- **Inputs:** `<dir>/results.json` and `<dir>/spectra.npz` as written by `study3_run.py`.
- **Outputs:** `<dir>/results.json` rewritten in place with `literal` and `per_component` blocks.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study3_rederive.py output/study3`
- **Status:** registered, Study 3 (descriptive; second reading added after the run, see data/STUDY3-NOTES.md).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study3_run.py`

- **Purpose:** Pre-registered Study 3 (descriptive): connected components, full non-trivial spectrum and relative eigengaps at k = 32, 128, 384 for tau in {0.6, 0.7, 0.8, 0.9} and tau = 1.
- **Inputs:** `--csv` annotation table, `--model-revision` and `--dataset-revision` commit hashes to record, optional `--n-images` to use only the first N training images, `--cache-dir` for the caption embeddings (kept outside the repository).
- **Outputs:** `<out>/results.json` (provenance, per-threshold summaries, top-1000 eigenvalues) and `<out>/spectra.npz` (full spectra, compressed) when the file stays under 20 MB; otherwise the full spectra go to `--spectra-dir` and only quantiles plus the top 1000 eigenvalues stay in the repository. Captions are never written.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study3_run.py --csv <annotations.csv> --dataset-revision <sha> --model-revision <sha> --out output/study3`
- **Status:** registered, Study 3 (descriptive).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study4_decide.py`

- **Purpose:** Fix the decision procedure in code before any registered run exists.
- **Inputs:** `--outputs`: the downloaded folder. Checkpoints may be left out; only `align_*.txt` and the small embedding dumps `emb_*/embeddings/*.pt` of each run are read.
- **Outputs:** `--out` (default `output/study4/decision.json`) and the verdicts on stdout. Exit code 0 when decided; 1 if any of the six registered runs is missing (nothing is written); 2 if a file cannot be parsed (nothing is written); 3 if a collapsed run still awaits its replacement run (`decision.json` is written with status `pending_replacement` and no verdict).
- **How to run:** `uv run --project . --python 3.12 python scripts/study4_decide.py --outputs <folder>`
- **Status:** registered, Study 4 (decision procedure).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study5_run.py`

- **Purpose:** Pre-registered Study 5 (arithmetic of the paper's numbers): tolerance is half a unit of the last reported digit; every divergence is listed.
- **Inputs:** `--data` path of the numbers file (default `data/study5_paper_numbers.json`).
- **Outputs:** `<out>/results.json` (summary counts, rule, data hash, one record per item) and a short table of divergences on standard output.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study5_run.py`
- **Status:** registered, Study 5.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/study7_run.py`

- **Purpose:** Pre-registered Study 7 (`data/STUDY7-PREREGISTRATION.md`): spectrum of the pair operator on the span of three frozen text feature maps, with cross-fitting, split-half replicability, a single-cycle permuted-pairs null, cross-map agreement, a bootstrap of the in-sample `rho_k` and the C2-C4 labels (C1 is descriptive).
- **Inputs:** `--csv` annotation table, `--bert-dir` and `--jepa-dir` (local encoder folders; the dataset and model revisions are pinned constants, not arguments), `--cache-dir` (outside the repository), `--out` (default `output/study7`). Three modes, exactly one per call: `--hash-files` prints the SHA-256 of every expected file (to fill the `PENDING` entries of `study7.EXPECTED_FILES`);
- **Outputs:** `<out>/results.json` with the first 300 in-sample and cross-fitted values per map, the 40 cross-fitted gaps per k, bootstrap intervals of `rho_k`, split-half R, largest principal angle and nulls per k, the cross-map R matrix, the labels, the SHA-256 of every input file, revisions, library versions and timing. Captions are never written.
- **How to run:** `uv run --project . --python 3.12 --extra dev python scripts/study7_run.py --hash-files --csv <annotations.csv> --bert-dir <dir> --jepa-dir <dir>`, then, once the table is filled in, `LANTERN_RUN_STUDY7=1 uv run --project . --python 3.12 --extra dev python scripts/study7_run.py --run --csv <annotations.csv> --bert-dir <dir> --jepa-dir <dir> --cache-dir <outside repo>`
- **Status:** registered, Study 7.
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `scripts/table7_contrasts.py`

- **Purpose:** Post hoc analysis (not part of any registered study). It quantifies how much of the reported alignment comes from which texts describe the images (who writes the descriptions) and how much from the choice of positive pairs (good or bad views), on both reported scores.
- **Inputs:** `data/paper_table7.json` (values exactly as printed).
- **Outputs:** `output/table7_contrasts.json` and a table on standard output.
- **How to run:** `uv run --project . --python 3.12 python scripts/table7_contrasts.py`
- **Status:** post hoc (arithmetic on the printed Table 7 of the evaluated paper).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

## colab/

### `colab/study2_grid.ipynb`

- **Purpose:** Run the 288-cell registered grid of Study 2 once, in float64 on a hosted GPU, from a code bundle whose SHA-256 was recorded beforehand; safe to re-run after a disconnect (cells that have a result file are skipped).
- **Inputs:** A code bundle and a Google Drive folder (mounted in the first cell).
- **Outputs:** One JSON result per cell, written to the Drive folder.
- **How to run:** Open in Google Colab and run the cells in order. Amendment 3 moved the registered run to a local CPU; this notebook was not the path of the registered results.
- **Status:** registered, Study 2 (execution path of Amendment 2.5, superseded by Amendment 3: the registered grid ran on a local CPU).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `colab/replication.ipynb`

- **Purpose:** Check on a free CPU runtime, without local setup, that every verdict and every number of the article follows from the frozen files and that those files are the sealed and time-stamped bytes.
- **Inputs:** The public repository at the reference set in the first code cell (`REF`; set it to the release tag cited by the article).
- **Outputs:** Printed checks: the commit under test, the seal, the research trail, the re-derived decision files, the tests and every number of the article next to its recomputed value. It does not rerun the Study 4 GPU trainings or the CPU grids of Studies 2, 2b and 2c (Track 2).
- **How to run:** Open it in Google Colab from the badge in the README and run all cells.
- **Status:** infrastructure (zero-setup replication, Track 1).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `colab/study4_replication.ipynb`

- **Purpose:** Execute the GPU part of Study 4: train next-token prediction and the good-view text JEPA (seeds 0, 1, 2) with the unchanged upstream recipe, embed the Flickr30k validation and test pairs with frozen DINOv2 ViT-B/14 and with every final checkpoint, and run upstream `evaluate.py align`. It runs upstream commands only and contains no analysis.
- **Inputs:** Upstream code at the pinned commits (see NOTICE), the Flickr30k annotation file at the pinned revision (SHA-256 checked), a GPU runtime and a Google Drive folder.
- **Outputs:** Raw outputs of every run on Drive (logs, alignment files, embedding dumps); `scripts/study4_decide.py` reads them afterwards.
- **How to run:** Open in Google Colab; `MODE = "pilot"` first, then `MODE = "registered"` with `CONFIRM_REGISTERED_RUN = True`.
- **Status:** registered, Study 4 (GPU runs).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

## tests/

### `tests/test_brand.py`

- **Purpose:** Assert every number drawn in the README banner and findings cards by reading the frozen files directly, then check that the picture script reads the same values, that every language has every text and that the pictures are reproducible.
- **Inputs:** `output/study2b/decision.json`, `output/study4/decision.json`, `output/study5/results.json`, `output/study7/results.json` and the folder names under `output/`.
- **Outputs:** None; pass or fail. The tests that draw are skipped when matplotlib is not installed.
- **How to run:** `uv run --project . --python 3.12 --extra dev --with matplotlib python -m pytest tests/test_brand.py -q`
- **Status:** post hoc (locks the numbers drawn in the README pictures).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_figures.py`

- **Purpose:** One test per figure claim, reading the same frozen files as `scripts/make_figures.py` (never the images), plus one test that runs the builder into a temporary folder and checks that the 40 files exist.
- **Inputs:** `output/study2b/decision.json`, `output/study2c/decision.json`, `data/study2c_predictions.json`, `output/study7/results.json`, `output/study4/decision.json`, `scripts/figure_labels.json`.
- **Outputs:** None; pass or fail. The builder test is skipped when matplotlib is not installed.
- **How to run:** `uv run --project . --python 3.12 --extra dev --with matplotlib python -m pytest tests/test_figures.py -q`
- **Status:** post hoc (locks the claim of each figure of the article).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_kit.py`

- **Purpose:** Show that the kit reports identified structure when it is planted, nothing when the data are noise, encoder independence for an invertible linear transform, partial agreement when item signals only overlap, that bad inputs fail with clear errors, and that a fixed seed gives identical output.
- **Inputs:** None (seeded generators).
- **Outputs:** Pass/fail per property.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_kit.py`
- **Status:** post hoc (tests of the census kit).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_paper_numbers.py`

- **Purpose:** One assertion per entry of `data/paper_numbers.json`: the value recomputed from its source file must equal the number printed in the article after the article's own rounding; a second test checks the recorded SHA-256 of every source file and script.
- **Inputs:** `data/paper_numbers.json` and the files it names; the recomputation logic is in `verify_paper_numbers.py`.
- **Outputs:** None; pass or fail (an entry marked `diverges` would be a strict expected failure).
- **How to run:** `uv run --project . --python 3.12 --extra dev python -m pytest tests/test_paper_numbers.py -q`
- **Status:** post hoc (ties every number of the article to the frozen files).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_preregistration.py`

- **Purpose:** the SHA-256 of `data/PREREGISTRATION.md` was timestamped (OpenTimestamps + RFC 3161) before any simulation or training ran. Editing the frozen file would silently void that proof, so this test recomputes the hash and compares it with `timestamps/preregistration.sha256`. Amendments live in `data/PREREGISTRATION-AMENDMENTS.md`, dated and timestamped separately.
- **Inputs:** `data/PREREGISTRATION.md` and `timestamps/preregistration.sha256`.
- **Outputs:** Pass or fail (assertions only).
- **How to run:** `pytest tests/test_preregistration.py`.
- **Status:** infrastructure (guards the frozen pre-registration).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_provenance.py`

- **Purpose:** The seal is only worth something if tampering is caught; these tests exercise that path on a throw-away tree so that the repository files are never modified. They also lock the comparisons of `run_all.py`, including the Study 2c rule (an exempt value, where the spectral gap is below the band minimum and no verdict reads it, may differ and is reported; a band value, a wide-gap value, a non-finite value, a flag or an eigenvalue may not), and assert every number ADR 0014 prints about the Linux regenerations in `output/crossplatform/linux-x86_64/`.
- **Inputs:** `make_provenance.py` and `run_all.py` at the repository root; `output/provenance.json` for the live check; `data/study2c_predictions.json`, `output/study4/decision.json` and `output/crossplatform/linux-x86_64/` for the comparison rules.
- **Outputs:** Pass or fail; nothing is written outside pytest's temporary directories.
- **How to run:** `uv run --project . --python 3.12 --extra dev python -m pytest tests/test_provenance.py -q`
- **Status:** infrastructure (seal and entry point).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study2.py`

- **Purpose:** Show that the whitening layer, the measure R and the class kernel behave as specified in `data/PREREGISTRATION.md` and Amendment 1 before any registered cell is run.
- **Inputs:** None (seeded generators).
- **Outputs:** Pass/fail per property.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_study2.py`
- **Status:** registered, Study 2 (infrastructure tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study2_decide.py`

- **Purpose:** Show, before any registered result exists, that the verdict depends only on the registered rules: pass, fail and undecidable cases.
- **Inputs:** None (synthetic records).
- **Outputs:** Pass/fail per case.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_study2_decide.py`
- **Status:** registered, Study 2 (decision procedure tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study2b.py`

- **Purpose:** Show, before any registered cell is run, that the cell list and seeds match `data/STUDY2B-PREREGISTRATION.md`, that the closed-form optimum is the optimum of the population objective, and that the guards and the decision rules behave as written.
- **Inputs:** None (seeded generators).
- **Outputs:** Pass/fail per property.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_study2b.py`
- **Status:** registered, Study 2b (tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study2c.py`

- **Purpose:** Show, before any registered cell is run, that worlds, seeds and operators match `data/STUDY2C-PREREGISTRATION.md`, that the guards refuse what they must, and that the decision rules behave as written on synthetic records.
- **Inputs:** Seeded generators; `data/study2c_predictions.json` and the comparison rule of `run_all.py` for the one-world check (ADR 0014).
- **Outputs:** Pass/fail per property.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_study2c.py`
- **Status:** registered, Study 2c (tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study3.py`

- **Purpose:** check, on a tiny synthetic caption set where every quantity can be derived by hand, that the pair counts, connected components, per-component spectrum and relative eigengaps are correct.
- **Inputs:** hand-built unit vectors standing in for caption embeddings (no network, no encoder).
- **Outputs:** Pass or fail (assertions only).
- **How to run:** `pytest tests/test_study3.py`.
- **Status:** registered, Study 3 (tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study4.py`

- **Purpose:** Show, before the registered run, that every branch of every rule is reachable and exact at the thresholds (D = 2.0, G = 0.25, mutual 10-NN lead = 0.03, R@1 = 0.005, rank = 10), that `R@1` is never read from `wR@1`, that collapsed runs are replaced in the registered order, and that the driver refuses a missing run.
- **Inputs:** None (synthetic data).
- **Outputs:** Pass/fail per property.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_study4.py`
- **Status:** registered, Study 4 (tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study5.py`

- **Purpose:** check the arithmetic helpers on cases that can be done by hand, pin the recomputed value and the verdict of each of the items in `data/study5_paper_numbers.json`, and re-derive the headline ratios with plain floating-point arithmetic as an independent check.
- **Inputs:** `data/study5_paper_numbers.json` (numbers exactly as printed in the paper).
- **Outputs:** Pass or fail (assertions only).
- **How to run:** `pytest tests/test_study5.py`.
- **Status:** registered, Study 5 (tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_study7.py`

- **Purpose:** Show, before the registered run, that the estimator recovers a known spectrum in closed form, that cross-fitting removes the in-sample upward bias, that split-half R and the largest principal angle are small for strong structure and large under the single-cycle permuted-pairs null, that the run is deterministic, that every branch of the decision rules (C2, C3, C4) is reachable, that the TF-IDF vocabulary counts documents per ...
- **Inputs:** None (seeded generators).
- **Outputs:** Pass/fail per property.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_study7.py`
- **Status:** registered, Study 7 (tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_table7_contrasts.py`

- **Purpose:** pin the contrasts of views and texts computed from the printed Table 7 values, and re-derive the headline differences by hand from the transcription.
- **Inputs:** `data/paper_table7.json`.
- **Outputs:** Pass or fail (assertions only).
- **How to run:** `pytest tests/test_table7_contrasts.py`.
- **Status:** post hoc (tests of the Table 7 contrasts).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_theory_rederived.py`

- **Purpose:** Study 1, re-derivation half: confirm (or refute) the statements without relying on the authors' code.
- **Inputs:** None (all worlds are drawn from seeded generators).
- **Outputs:** Pass/fail per statement.
- **How to run:** `uv run --project . --python 3.12 --extra dev pytest tests/test_theory_rederived.py`
- **Status:** registered, Study 1 (re-derivation tests).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `tests/test_trail.py`

- **Purpose:** `verify_trail.py` must accept the published trail (every Merkle root, chained head, timestamped head and code bundle checks out) and must reject any altered leaf, root, head or bundle. Inputs: `docs/research-trail/trail.public.jsonl`, `timestamps/`, `bundles/`.
- **Inputs:** `docs/research-trail/trail.public.jsonl`, `timestamps/` and `bundles/`.
- **Outputs:** none (assertions only).
- **How to run:** `pytest tests/test_trail.py`.
- **Status:** infrastructure (guards the research trail projection).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

## Root scripts

### `run_all.py`

- **Purpose:** Prove, on any computer without a GPU and without network access, that the decision files, predictions and arithmetic checks in the repository follow from the frozen outputs and the code, and that nothing frozen has changed. Nothing here trains a model or touches the network; what cannot be re-run (GPU training, downloads) is listed in `REPRODUCIBILITY.md`. Step 1 writes only to a temporary directory outside the repository.
- **Inputs:** The repository working tree. No arguments are needed.
- **Outputs:** Progress and timing on standard output, and the final line `provenance verified` when every step succeeded. Frozen files are never written.
- **How to run:** `python run_all.py` or `uv run --project . --python 3.12 --extra dev python run_all.py`; `--skip-slow` leaves out the regeneration of the Study 2c predictions (about 4 minutes on the machine used for the seal, about 25 minutes on a 4-core x86-64 Linux laptop).
- **Comparison:** identical bytes, or equal JSON within a relative tolerance of 1e-9 for files produced by floating-point linear algebra; the Study 2c predictions are compared the way the registered decision rule reads them (`compare_study2c_predictions`, ADR 0014).
- **Status:** infrastructure (single entry point).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `make_provenance.py`

- **Purpose:** The `chain_hash` is the SHA-256 of a canonical JSON document that lists the digest of every sealed file. It depends on file bytes only, never on the machine, the clock or the Python version. What does vary by machine or is upgraded after the seal (platform, Python version, git commit, lock files, OpenTimestamps proofs, figures) is recorded under "Informational (NOT hashed)" and never enters the chain.
- **Inputs:** The files selected by the declaration above and, for the informational block only, the lock files, the `.ots` proofs, any figure and the git state.
- **Outputs:** `output/hash-chain.md`, `output/provenance.json`, `output/SHA256SUMS.txt` (one line per sealed file, relative to the repository root; `shasum -a 256 -c output/SHA256SUMS.txt` must pass when run from the root) and `output/provenance.intoto.json` (an in-toto Statement v1 whose subjects are the sealed files; unsigned, claims no SLSA level).
- **How to run:** `python make_provenance.py` write the four files (seal). `python make_provenance.py --verify` recompute and exit non-zero on any changed, missing or new sealed file, or on a seal file that no longer matches the sealed digests.
- **Status:** infrastructure (integrity seal).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `verify_trail.py`

- **Purpose:** Each link of the research trail is an RFC 6962 Merkle tree over (path, SHA-256) leaves of the files registered at that step, plus one leaf that commits to the link's date, stage and note. The public projection discloses the leaves of files in this repository (paths starting with `repo/`) and of the code bundles;
- **Inputs:** `docs/research-trail/trail.public.jsonl`, `timestamps/research-trail-head*.sha256`, `bundles/*.tar.gz` and, for an informational report, the files on disk.
- **Outputs:** A report on stdout. Exit code 0 when the chain, every timestamped head and every bundle check out; 1 otherwise. The comparison of disclosed files with the files on disk is informational, because a file registered early (for example a test later extended) may legitimately change afterwards and be registered again in a later link.
- **How to run:** `python verify_trail.py` (from the repository root).
- **Status:** infrastructure (verification of the public research trail).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

### `verify_paper_numbers.py`

- **Purpose:** Check every number of the article against the frozen result files outside the test runner: verify the recorded hash of each source file and script, then recompute each number from its file. Nothing is re-run.
- **Inputs:** `data/paper_numbers.json` and the source files and scripts it names (each entry carries a `compute` expression over its source file and a `rounding` rule).
- **Outputs:** A table `id | printed | recomputed | match` on stdout and the exit code: 0 only if every hash and every number matches.
- **How to run:** `python verify_paper_numbers.py` (from the repository root; also step 3 of `run_all.py`).
- **Status:** post hoc (verification of the article; not a study).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.

## assets/

### `assets/brand/make_brand.py`

- **Purpose:** Draw the README banner, the findings cards and the dark-theme figures in the five languages of the READMEs, light and dark, plus the dark laboratory lockup. Every number is read from a frozen file (claim map in the module docstring) and locked by `tests/test_brand.py`.
- **Inputs:** `output/study2b/decision.json`, `output/study4/decision.json`, `output/study5/results.json`, `output/study7/results.json`, `output/figures/` and the laboratory lockup in `assets/brand/lab-lockup-light.png`.
- **Outputs:** `assets/brand/{banner,findings}-<lang>-{light,dark}.svg`, `assets/brand/lab-lockup-dark.png` and `assets/figures/*-dark.svg`.
- **How to run:** `uv run --project . --python 3.12 --with matplotlib python assets/brand/make_brand.py` (matplotlib 3.11 or newer).
- **Status:** post hoc (README pictures drawn from registered results).
- **Author:** Carlos Ulisses Flores (Codex Hash Ltda.), ORCID 0000-0002-6034-7765.
- **Licence:** Apache-2.0.
