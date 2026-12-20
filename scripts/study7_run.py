# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run Study 7 (census of the caption lantern): embed, estimate, decide, write results.

Summary
-------
Driver for ``lantern.study7``. It downloads nothing: the annotation CSV and the two
transformer encoders are read from local paths given on the command line. It checks the CSV
and every registered encoder file against the pinned SHA-256 table, checks that the ``train``
split holds exactly 29,000 images with 5 captions each, embeds the captions with the three
feature maps (cached outside the repository with their SHA-256), runs the registered
estimator and writes ``results.json``.

Purpose
-------
Pre-registered Study 7 (``data/STUDY7-PREREGISTRATION.md``): spectrum of the pair operator on
the span of three frozen text feature maps, with cross-fitting, split-half replicability, a
single-cycle permuted-pairs null, cross-map agreement, a bootstrap of the in-sample ``rho_k``
and the C2-C4 labels (C1 is descriptive).

Inputs
------
``--csv`` annotation table, ``--bert-dir`` and ``--jepa-dir`` (local encoder folders; the
dataset and model revisions are pinned constants, not arguments), ``--cache-dir`` (outside
the repository), ``--out`` (default ``output/study7``). Three modes, exactly one per call:
``--hash-files`` prints the SHA-256 of every expected file (to fill the ``PENDING`` entries of
``study7.EXPECTED_FILES``); ``--run`` is the registered run (needs ``LANTERN_RUN_STUDY7=1``,
no ``PENDING`` entry, and no existing results file); ``--smoke`` uses 300 images, 2 splits and
10 resamples, tolerates hash mismatches with a warning and refuses to write under
``output/study7``.

Outputs
-------
``<out>/results.json`` with the first 300 in-sample and cross-fitted values per map, the 40
cross-fitted gaps per k, bootstrap intervals of ``rho_k``, split-half R, largest principal
angle and nulls per k, the cross-map R matrix, the labels, the SHA-256 of every input file,
revisions, library versions and timing. Captions are never written.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study7_run.py --hash-files
--csv <annotations.csv> --bert-dir <dir> --jepa-dir <dir>``, then, once the table is filled in,
``LANTERN_RUN_STUDY7=1 uv run --project . --python 3.12 --extra dev python
scripts/study7_run.py --run --csv <annotations.csv> --bert-dir <dir> --jepa-dir <dir>
--cache-dir <outside repo>``

Status
------
Registered (Study 7) when run with --run.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from lantern import study3, study7  # noqa: E402

RUN_ENV = "LANTERN_RUN_STUDY7"
SMOKE_IMAGES = 300
SMOKE_SPLITS = 2
SMOKE_BOOT = 10
SMOKE_SVD = 200
KEEP = 300


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file.

    Parameters
    ----------
    path : pathlib.Path
        File to hash.

    Returns
    -------
    str
        Hex digest.
    """
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def inside(path: Path, parent: Path) -> bool:
    """Return whether ``path`` is ``parent`` or lies under it (after resolving).

    Parameters
    ----------
    path, parent : pathlib.Path
        Paths to compare.

    Returns
    -------
    bool
        True when ``path`` is inside ``parent``.
    """
    p, q = path.resolve(), parent.resolve()
    return p == q or q in p.parents


def cached_embedding(cache_dir: Path, name: str, make) -> tuple[np.ndarray, str, float]:
    """Load a cached embedding matrix (checking its SHA-256 sidecar) or compute and store it.

    Parameters
    ----------
    cache_dir : pathlib.Path
        Cache directory outside the repository.
    name : str
        Cache key, used as the file stem.
    make : callable
        Zero-argument function returning the float32 matrix when it is not cached.

    Returns
    -------
    numpy.ndarray
        The embedding matrix.
    str
        Its file SHA-256.
    float
        Seconds spent (computing or loading).
    """
    npy, side = cache_dir / f"{name}.npy", cache_dir / f"{name}.npy.sha256"
    t0 = time.time()
    if npy.exists() and side.exists():
        digest = sha256_file(npy)
        if digest != side.read_text().strip():
            raise SystemExit(f"cached embedding {npy} does not match its SHA-256; delete it")
        return np.load(npy), digest, time.time() - t0
    F = make()
    np.save(npy, F)
    digest = sha256_file(npy)
    side.write_text(digest + "\n")
    return F, digest, time.time() - t0


def library_versions() -> dict[str, str]:
    """Collect versions of the libraries that affect the numbers.

    Returns
    -------
    dict of str to str
        Package name to version.
    """
    import scipy
    import sklearn
    import torch
    import transformers

    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "scikit-learn": sklearn.__version__,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
    }


def hash_expected_files(
    dirs: dict[str, Path], expected: dict[str, dict[str, str]]
) -> tuple[dict[str, dict[str, str | None]], list[str]]:
    """Hash every expected encoder file found under its directory.

    Parameters
    ----------
    dirs : dict
        Model key (``"bert"``, ``"jepa"``) to its local directory.
    expected : dict
        Table in the shape of ``study7.EXPECTED_FILES``.

    Returns
    -------
    dict
        Model key to ``{relative file: SHA-256 or None when the file is missing}``.
    list of str
        Problems found (missing files or hashes that differ from a filled-in entry).
    """
    found: dict[str, dict[str, str | None]] = {}
    problems: list[str] = []
    for model, files in expected.items():
        found[model] = {}
        for rel, want in files.items():
            path = dirs[model] / rel
            got = sha256_file(path) if path.is_file() else None
            found[model][rel] = got
            if got is None:
                problems.append(f"{model}/{rel} is missing")
            elif want != study7.PENDING and got != want:
                problems.append(f"{model}/{rel} SHA-256 {got} differs from the registered {want}")
    return found, problems


def map_record(res: dict, labels: dict, keep: int = KEEP) -> dict:
    """Turn one ``analyse_map`` result into the JSON record of that map.

    Parameters
    ----------
    res : dict
        Output of ``lantern.study7.analyse_map``.
    labels : dict
        Output of ``lantern.study7.label_map``.
    keep : int, optional
        Number of leading spectrum values to keep.

    Returns
    -------
    dict
        JSON-serialisable record.
    """
    # Slice first, then difference: a spectrum shorter than ``keep`` (smoke runs) stays aligned.
    ins, cf = res["in_sample"][:keep], res["crossfit_median"][:keep]
    boot = {k: {"rho": v["rho"]} for k, v in res["bootstrap"].items()}
    return {
        "in_sample_spectrum_first": ins.tolist(),
        "crossfit_median_spectrum_first": cf.tolist(),
        "in_sample_gaps_first": (ins[:-1] - ins[1:]).tolist(),
        "crossfit_median_gaps_first": (cf[:-1] - cf[1:]).tolist(),
        "crossfit_values_per_index_first": res["crossfit_all"][:, :keep].tolist(),
        "crossfit_gaps_per_k": {str(k): v for k, v in res["crossfit_gaps"].items()},
        "bootstrap_95_rho": boot,
        "split_half_R": {str(k): v for k, v in res["R"].items()},
        "split_half_R_null": {str(k): v for k, v in res["R_null"].items()},
        "split_half_max_angle_deg": {str(k): v for k, v in res["angle"].items()},
        "split_half_max_angle_deg_null": {str(k): v for k, v in res["angle_null"].items()},
        "labels": labels,
    }


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, apply the guards and run the study.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments (defaults to ``sys.argv``).

    Returns
    -------
    int
        Exit status 0 on success; guards raise ``SystemExit`` with a message.
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", required=True, type=Path, help="flickr_annotations_30k.csv")
    ap.add_argument("--bert-dir", required=True, type=Path, help="local bert-base-uncased")
    ap.add_argument("--jepa-dir", required=True, type=Path, help="local text_jepa folder")
    ap.add_argument("--cache-dir", type=Path, help="embeddings, outside the repo")
    ap.add_argument("--out", type=Path, default=Path("output/study7"))
    ap.add_argument("--run", action="store_true", help=f"registered run; needs {RUN_ENV}=1")
    ap.add_argument("--smoke", action="store_true", help="300 images, 2 splits; not registered")
    ap.add_argument("--hash-files", action="store_true", help="print SHA-256 of expected files")
    args = ap.parse_args(argv)

    if sum([args.run, args.smoke, args.hash_files]) != 1:
        raise SystemExit("pass exactly one of --run, --smoke and --hash-files")
    dirs = {"bert": args.bert_dir, "jepa": args.jepa_dir}
    if args.hash_files:
        return print_hashes(args.csv, dirs)
    if args.cache_dir is None:
        raise SystemExit("--cache-dir is required with --run and --smoke")
    if args.run and os.environ.get(RUN_ENV) != "1":
        raise SystemExit(f"--run requires the environment variable {RUN_ENV}=1")
    if args.run and study7.pending_files():
        raise SystemExit(
            "registered file hashes still PENDING (fill study7.EXPECTED_FILES): "
            + ", ".join(study7.pending_files())
        )
    if inside(args.cache_dir, ROOT):
        raise SystemExit("--cache-dir must be outside the repository")
    if args.smoke and inside(args.out, ROOT / "output" / "study7"):
        raise SystemExit("--smoke must not write under output/study7")
    results_path = args.out / "results.json"
    if args.run and results_path.exists():
        raise SystemExit(f"{results_path} already exists; the registered run is executed once")
    csv_sha = sha256_file(args.csv)
    if csv_sha != study7.CSV_SHA256:
        if args.run:
            raise SystemExit(f"CSV SHA-256 {csv_sha} differs from the registered value; stopping")
        print(f"WARNING (smoke): CSV SHA-256 {csv_sha} differs from the registered value")

    t_start = time.time()
    captions = study3.parse_annotations(str(args.csv), "train")
    n_train = len(captions)
    c = len(captions[0])
    if args.run and (n_train != study7.N_IMAGES or c != study7.CAPTIONS_PER_IMAGE):
        raise SystemExit(
            f"split train must hold exactly {study7.N_IMAGES:,} images with "
            f"{study7.CAPTIONS_PER_IMAGE} captions each; found {n_train:,} with {c}"
        )
    file_hashes, problems = hash_expected_files(dirs, study7.EXPECTED_FILES)
    if problems:
        if args.run:
            raise SystemExit(
                "encoder files do not match the registered table: " + "; ".join(problems)
            )
        print("WARNING (smoke): " + "; ".join(problems))
    if args.smoke:
        captions = captions[:SMOKE_IMAGES]
    flat = [s for caps in captions for s in caps]
    digest = hashlib.sha256("\n".join(flat).encode("utf-8")).hexdigest()
    print(f"images {len(captions)} of {n_train}; captions {len(flat)}", flush=True)

    args.cache_dir.mkdir(parents=True, exist_ok=True)
    svd = SMOKE_SVD if args.smoke else study7.SVD_COMPONENTS
    makers = {
        "tfidf_svd": (
            f"tfidf2_svd{svd}_{digest[:16]}",
            lambda: study7.tfidf_svd_features(flat, svd, c),
        ),
        "bert_mean": (
            f"bert_{study7.BERT_REVISION[:12]}_{digest[:16]}",
            lambda: study7.bert_mean_features(flat, str(args.bert_dir)),
        ),
        "jepa_cls": (
            f"jepa_{study7.JEPA_REVISION[:12]}_{digest[:16]}",
            lambda: study7.jepa_cls_features(flat, str(args.jepa_dir)),
        ),
    }
    n_splits = SMOKE_SPLITS if args.smoke else study7.N_SPLITS
    n_boot = SMOKE_BOOT if args.smoke else study7.N_BOOT
    maps, reps, hashes, timing = {}, {}, {}, {}
    for name, (key, make) in makers.items():
        F, hashes[name], timing[f"embed_{name}_s"] = cached_embedding(args.cache_dir, key, make)
        print(f"{name}: embeddings {F.shape} in {timing[f'embed_{name}_s']:.0f}s", flush=True)
        t0 = time.time()
        res, reps[name] = study7.analyse_map(F, c, study7.KS, n_splits, n_boot)
        del F
        maps[name] = (res, study7.label_map(res))
        timing[f"analyse_{name}_s"] = time.time() - t0
        print(f"{name}: analysed in {timing[f'analyse_{name}_s']:.0f}s", flush=True)

    cross = {}
    for k in study7.KS:
        R, chance = study7.cross_map_R({m: reps[m][k] for m in reps})
        cross[str(k)] = {
            "R": R,
            "chance_permuted_images": chance,
            "C4": study7.label_cross_map(R, chance),
        }
    cross_summary = study7.summarise_c4(cross[str(study7.KS[0])]["C4"])

    results = {
        "study": "Study 7 (census of the caption lantern)",
        "mode": "smoke" if args.smoke else "registered",
        "n_images": len(captions),
        "captions_per_image": c,
        "ks": list(study7.KS),
        "n_splits": n_splits,
        "n_bootstrap": n_boot,
        "bootstrap_seed": study7.BOOT_SEED,
        "maps": {m: map_record(r, lab) for m, (r, lab) in maps.items()},
        "cross_map": cross,
        "C4_summary_k32": cross_summary,
        "provenance": {
            "dataset": study7.DATASET,
            "dataset_revision": study7.DATASET_REVISION,
            "annotations_csv_sha256": csv_sha,
            "train_captions_sha256": digest,
            "embedding_sha256": hashes,
            "encoder_file_sha256": file_hashes,
            "bert": {"name": study7.BERT_NAME, "revision": study7.BERT_REVISION},
            "jepa": {"name": study7.JEPA_NAME, "revision": study7.JEPA_REVISION},
            "tfidf_svd_components": svd,
            "libraries": library_versions(),
            "machine": platform.machine(),
            "system": platform.system(),
            "timings_s": timing,
            "wall_time_s": time.time() - t_start,
        },
    }
    args.out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2) + "\n"
    with results_path.open("x" if args.run else "w") as fh:  # "x": never overwrite a registered run
        fh.write(text)
    print(f"wrote {results_path}; wall {results['provenance']['wall_time_s']:.0f}s")
    return 0


def print_hashes(csv: Path, dirs: dict[str, Path]) -> int:
    """Print the SHA-256 of the CSV and of every expected encoder file.

    Parameters
    ----------
    csv : pathlib.Path
        Annotation CSV.
    dirs : dict
        Model key to its local directory.

    Returns
    -------
    int
        0 when every file was found and none differs from a filled-in entry, else 1.
    """
    print(f"csv  {csv.name}  {sha256_file(csv)}  (registered {study7.CSV_SHA256})")
    found, problems = hash_expected_files(dirs, study7.EXPECTED_FILES)
    for model, files in found.items():
        for rel, got in files.items():
            print(f'{model}  "{rel}": "{got}",')
    for line in problems:
        print(f"PROBLEM: {line}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
