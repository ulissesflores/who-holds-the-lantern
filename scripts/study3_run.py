# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run Study 3 end to end: embed captions, build the kernels, compute spectra, write results.

Summary
-------
Driver for ``lantern.study3``. Downloads nothing itself: it reads the Flickr30k
annotation CSV from a path given on the command line, embeds the captions of the
training split with a pinned sentence encoder, builds ``W`` for every threshold plus
the exact same-image kernel, and writes the results.

Purpose
-------
Pre-registered Study 3 (descriptive): connected components, full non-trivial spectrum
and relative eigengaps at k = 32, 128, 384 for tau in {0.6, 0.7, 0.8, 0.9} and tau = 1.

Inputs
------
``--csv`` annotation table, ``--model-revision`` and ``--dataset-revision`` commit
hashes to record, optional ``--n-images`` to use only the first N training images,
``--cache-dir`` for the caption embeddings (kept outside the repository).

Outputs
-------
``<out>/results.json`` (provenance, per-threshold summaries, top-1000 eigenvalues) and
``<out>/spectra.npz`` (full spectra, compressed) when the file stays under 20 MB;
otherwise the full spectra go to ``--spectra-dir`` and only quantiles plus the top 1000
eigenvalues stay in the repository. Captions are never written.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study3_run.py --csv <annotations.csv>
--dataset-revision <sha> --model-revision <sha> --out output/study3``

Status
------
registered, Study 3 (descriptive)

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

from lantern import study3  # noqa: E402

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
MAX_REPO_SPECTRA_BYTES = 20 * 1024 * 1024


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


def pick_device(requested: str) -> str:
    """Choose the torch device: the requested one, or MPS when available, else CPU.

    Parameters
    ----------
    requested : str
        ``"auto"``, ``"mps"`` or ``"cpu"``.

    Returns
    -------
    str
        Device name to use.
    """
    import torch

    if requested != "auto":
        return requested
    return "mps" if torch.backends.mps.is_available() else "cpu"


def library_versions() -> dict[str, str]:
    """Collect versions of the libraries that affect the numbers.

    Returns
    -------
    dict of str to str
        Package name to version.
    """
    import huggingface_hub
    import scipy
    import sentence_transformers
    import torch

    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "torch": torch.__version__,
        "sentence_transformers": sentence_transformers.__version__,
        "huggingface_hub": huggingface_hub.__version__,
    }


def main() -> None:
    """Parse arguments and run the study."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", required=True, type=Path, help="flickr_annotations_30k.csv")
    ap.add_argument("--dataset-revision", required=True, help="dataset commit hash to record")
    ap.add_argument("--model-revision", required=True, help="encoder commit hash")
    ap.add_argument("--out", required=True, type=Path, help="output directory inside the repo")
    ap.add_argument(
        "--cache-dir", required=True, type=Path, help="embedding cache outside the repo"
    )
    ap.add_argument("--spectra-dir", type=Path, help="where full spectra go if > 20 MB")
    ap.add_argument("--n-images", type=int, help="use only the first N training images")
    ap.add_argument("--device", default="auto", choices=["auto", "mps", "cpu"])
    ap.add_argument("--chunk-images", type=int, default=100)
    args = ap.parse_args()

    t_start = time.time()
    timings: dict[str, float] = {}
    device = pick_device(args.device)

    captions = study3.parse_annotations(str(args.csv), "train")
    n_train_total = len(captions)
    if args.n_images:
        captions = captions[: args.n_images]
    c = len(captions[0])
    flat = [s for caps in captions for s in caps]
    caption_digest = hashlib.sha256("\n".join(flat).encode("utf-8")).hexdigest()
    print(
        f"train images used: {len(captions)} of {n_train_total}; captions: {len(flat)}", flush=True
    )

    args.cache_dir.mkdir(parents=True, exist_ok=True)
    emb_path = args.cache_dir / f"emb_{caption_digest[:16]}.npy"
    t0 = time.time()
    if emb_path.exists():
        emb = np.load(emb_path)
    else:
        emb = study3.embed_captions(flat, MODEL, args.model_revision, device)
        np.save(emb_path, emb)
    timings["embed_s"] = time.time() - t0
    print(f"embeddings {emb.shape} in {timings['embed_s']:.0f}s", flush=True)

    t0 = time.time()
    taus = list(study3.DEFAULT_TAUS)
    counts = study3.pair_count_matrices(emb, c, taus, args.chunk_images, device)
    timings["pair_counts_s"] = time.time() - t0
    print(f"pair counts in {timings['pair_counts_s']:.0f}s", flush=True)
    n_images = len(captions)
    del emb
    gc.collect()

    kernels = [(str(t), counts.pop(t)) for t in taus]
    kernels.append(("1.0", study3.same_image_kernel(n_images, c)))

    per_tau: dict[str, dict] = {}
    spectra: dict[str, np.ndarray] = {}
    for name, w in kernels:
        t0 = time.time()
        lam, summary = study3.analyse_kernel(w)
        summary["offdiag_nonzero_density"] = float(
            (np.count_nonzero(w) - np.count_nonzero(np.diag(w))) / max(n_images * (n_images - 1), 1)
        )
        summary["eig_s"] = time.time() - t0
        spectra[name] = lam
        per_tau[name] = summary
        print(
            f"tau={name}: components={summary['n_components']} "
            f"largest={summary['per_component'].get('largest')} "
            f"gaps={summary['literal']['relative_eigengap']} "
            f"({summary['eig_s']:.0f}s)",
            flush=True,
        )
        del w, lam
        gc.collect()

    args.out.mkdir(parents=True, exist_ok=True)
    npz_name = "spectra.npz"
    npz_path = args.out / npz_name
    np.savez_compressed(npz_path, **{f"tau_{k}": v for k, v in spectra.items()})
    size = npz_path.stat().st_size
    spectra_location = f"output/study3/{npz_name}"
    if size > MAX_REPO_SPECTRA_BYTES:
        if args.spectra_dir is None:
            raise SystemExit(f"spectra are {size} bytes (> 20 MB); pass --spectra-dir")
        args.spectra_dir.mkdir(parents=True, exist_ok=True)
        npz_path.replace(args.spectra_dir / npz_name)
        spectra_location = "outside the repository (too large)"

    results = {
        "study": "Study 3 (descriptive)",
        "subset_first_n_images": args.n_images,
        "n_train_images_in_split": n_train_total,
        "n_images_used": n_images,
        "captions_per_image": c,
        "n_captions": len(flat),
        "taus": [*map(str, taus), "1.0"],
        "ranks": list(study3.DEFAULT_RANKS),
        "conventions": {
            "W": "ordered caption pairs, strictly greater than tau, self-pairs included",
            "tau_1.0": "same-image kernel: W = captions_per_image^2 on the diagonal, 0 elsewhere",
            "literal": (
                "primary, as pre-registered: only the global constant mode is removed, so with C "
                "components eigenvalue 1 keeps multiplicity C - 1 (component indicators)"
            ),
            "per_component": (
                "descriptive, not pre-registered: the top eigenvalue of every component is "
                "removed, giving the spectrum of the within-component fluctuations only"
            ),
            "eigengap": "(lam_k - lam_{k+1}) / lam_k, 1-indexed, non-trivial spectrum",
        },
        "per_tau": per_tau,
        "spectra_file": spectra_location,
        "spectra_file_content": (
            "per-component non-trivial spectra; the literal spectrum prepends C - 1 ones"
        ),
        "spectra_file_bytes": size,
        "provenance": {
            "dataset": "nlphuji/flickr30k",
            "dataset_revision": args.dataset_revision,
            "annotations_csv_sha256": sha256_file(args.csv),
            "train_captions_sha256": caption_digest,
            "encoder": MODEL,
            "encoder_revision": args.model_revision,
            "similarity": "cosine on L2-normalised float32 embeddings",
            "device": device,
            "libraries": library_versions(),
            "machine": platform.machine(),
            "system": platform.system(),
            "timings_s": timings,
            "wall_time_s": time.time() - t_start,
        },
    }
    (args.out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"wrote {args.out / 'results.json'}; wall {results['provenance']['wall_time_s']:.0f}s")


if __name__ == "__main__":
    main()
