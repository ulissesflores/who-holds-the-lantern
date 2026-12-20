# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 3: spectrum of the caption-pairing kernel over the Flickr30k training split.

Summary
-------
Builds the image-by-image caption-pair count matrix ``W`` at several cosine
thresholds, normalises it to ``K = D^{-1/2} W D^{-1/2}`` and reports its connected
components, its non-trivial spectrum and the relative eigengaps at chosen ranks.

Purpose
-------
Descriptive study of the pairing used by the evaluated paper (no prediction). For
every threshold ``tau`` the entry ``W[i, j]`` is the number of ordered caption
pairs (one caption of image ``i``, one of image ``j``; for ``i == j`` this
includes each caption paired with itself) whose cosine similarity under a
sentence encoder is strictly greater than ``tau``. The exact same-image kernel
(``tau = 1``) keeps only the pairs inside the same image.

Conventions
-----------
* ``D`` is the diagonal of row sums of ``W``. Every degree is at least
  ``captions_per_image`` because each caption matches itself.
* ``K`` is block-diagonal over the connected components of the graph ``W > 0``.
  Each component block is a symmetric similarity transform of a row-stochastic
  matrix, so its largest eigenvalue is exactly 1 (eigenvector proportional to
  ``D^{1/2} 1`` restricted to the component). That one eigenvalue per component
  is the "constant" mode and is excluded; the remaining eigenvalues, sorted in
  descending order and 1-indexed, form the non-trivial spectrum.
* The relative eigengap at rank ``k`` is ``(lam_k - lam_{k+1}) / lam_k`` on the
  non-trivial spectrum.

Inputs
------
The annotation table of the public Flickr30k captions (columns ``filename``,
``img_id``, ``split``, ``raw`` with ``raw`` a JSON list of captions) and the
public sentence encoder ``sentence-transformers/all-MiniLM-L6-v2`` at a pinned
revision. Captions are never copied into this repository.

Outputs
-------
Pure functions returning NumPy arrays and dictionaries; the driver script
``scripts/study3_run.py`` writes ``output/study3/results.json`` and the spectra.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study3_run.py --help``
and ``pytest tests/test_study3.py``.

Status
------
registered, Study 3 (descriptive)

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import json
from collections.abc import Sequence

import numpy as np
import scipy.linalg
import scipy.sparse
import scipy.sparse.csgraph

DEFAULT_TAUS: tuple[float, ...] = (0.6, 0.7, 0.8, 0.9)
DEFAULT_RANKS: tuple[int, ...] = (32, 128, 384)
TOP_KEPT = 1000


def parse_annotations(csv_path: str, split: str = "train") -> list[list[str]]:
    """Read the caption lists of one split from the annotation table.

    Parameters
    ----------
    csv_path : str
        Path to the annotation CSV (columns ``split`` and ``raw``).
    split : str, optional
        Split name to keep, by default ``"train"``.

    Returns
    -------
    list of list of str
        One list of captions per image, in file order.

    Raises
    ------
    ValueError
        If the split is empty or images do not all have the same number of captions.
    """
    import pandas as pd

    table = pd.read_csv(csv_path)
    rows = table[table["split"] == split]
    if rows.empty:
        raise ValueError(f"no rows for split {split!r}")
    captions = [list(json.loads(raw)) for raw in rows["raw"]]
    if len({len(c) for c in captions}) != 1:
        raise ValueError("images must all carry the same number of captions")
    return captions


def embed_captions(
    captions: Sequence[str],
    model_name: str,
    revision: str | None,
    device: str,
    batch_size: int = 256,
) -> np.ndarray:
    """Embed captions with a sentence encoder and L2-normalise the result.

    Parameters
    ----------
    captions : sequence of str
        Flat list of captions.
    model_name : str
        Hub identifier of the encoder.
    revision : str or None
        Pinned commit of the encoder.
    device : str
        Torch device name (``"mps"``, ``"cpu"``).
    batch_size : int, optional
        Encoding batch size, by default 256.

    Returns
    -------
    numpy.ndarray
        Array of shape ``(n_captions, dim)``, float32, unit rows.
    """
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name, revision=revision, device=device)
    return model.encode(
        list(captions),
        batch_size=batch_size,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    ).astype(np.float32)


def pair_count_matrices(
    emb: np.ndarray,
    captions_per_image: int,
    taus: Sequence[float],
    chunk_images: int = 100,
    device: str = "cpu",
) -> dict[float, np.ndarray]:
    """Count, for each image pair, the caption pairs whose cosine exceeds ``tau``.

    The caption-by-caption similarity matrix is never materialised: row blocks of
    ``chunk_images`` images are multiplied against all captions and reduced to
    image-level counts immediately.

    Parameters
    ----------
    emb : numpy.ndarray
        Unit-norm caption embeddings, shape ``(n_images * captions_per_image, dim)``,
        ordered image by image.
    captions_per_image : int
        Number of captions per image (the same for every image).
    taus : sequence of float
        Thresholds; a pair counts when ``cosine > tau``.
    chunk_images : int, optional
        Images per row block, by default 100.
    device : str, optional
        Torch device for the matrix product, by default ``"cpu"``.

    Returns
    -------
    dict of float to numpy.ndarray
        For each ``tau`` an ``(n_images, n_images)`` ``uint8`` count matrix. Counts
        are at most ``captions_per_image ** 2`` (25 for five captions).

    Raises
    ------
    ValueError
        If the number of rows is not a multiple of ``captions_per_image``.
    """
    import torch

    c = captions_per_image
    if emb.shape[0] % c:
        raise ValueError("number of embeddings must be a multiple of captions_per_image")
    if c * c > 255:
        raise ValueError("uint8 counts need captions_per_image <= 15")
    n = emb.shape[0] // c
    all_emb = torch.from_numpy(np.ascontiguousarray(emb)).to(device)
    out = {float(t): np.zeros((n, n), dtype=np.uint8) for t in taus}
    for start in range(0, n, chunk_images):
        stop = min(start + chunk_images, n)
        block = all_emb[start * c : stop * c]
        sims = block @ all_emb.T
        for t in taus:
            hit = (sims > t).to(torch.float32)
            counts = hit.reshape(stop - start, c, n, c).sum(dim=(1, 3))
            out[float(t)][start:stop] = counts.cpu().numpy().astype(np.uint8)
        del sims, hit
    return out


def same_image_kernel(n_images: int, captions_per_image: int) -> np.ndarray:
    """Return the exact same-image count matrix (``tau = 1``).

    Parameters
    ----------
    n_images : int
        Number of images.
    captions_per_image : int
        Captions per image.

    Returns
    -------
    numpy.ndarray
        Diagonal ``uint8`` matrix with ``captions_per_image ** 2`` on the diagonal:
        all ordered caption pairs inside one image, nothing across images.
    """
    w = np.zeros((n_images, n_images), dtype=np.uint8)
    np.fill_diagonal(w, captions_per_image**2)
    return w


def symmetrize_counts(w: np.ndarray) -> tuple[np.ndarray, int]:
    """Make a count matrix exactly symmetric and report how many entries disagreed.

    Floating-point rounding can in principle put a borderline pair on one side of
    the threshold in ``W[i, j]`` and the other in ``W[j, i]``; the elementwise
    minimum is used in that case.

    Parameters
    ----------
    w : numpy.ndarray
        Square count matrix.

    Returns
    -------
    tuple of (numpy.ndarray, int)
        The symmetric matrix (the input object when already symmetric) and the
        number of entries with ``W[i, j] != W[j, i]``.
    """
    n_asym = int(np.count_nonzero(w != w.T))
    if n_asym == 0:
        return w, 0
    return np.minimum(w, w.T), n_asym


def connected_components(w: np.ndarray) -> tuple[int, np.ndarray]:
    """Label the connected components of the graph ``W > 0``.

    Parameters
    ----------
    w : numpy.ndarray
        Symmetric non-negative matrix.

    Returns
    -------
    tuple of (int, numpy.ndarray)
        Number of components and the component label of each node.
    """
    graph = scipy.sparse.csr_matrix(w > 0)
    return scipy.sparse.csgraph.connected_components(graph, directed=False)


def normalized_kernel(w: np.ndarray) -> np.ndarray:
    """Return ``K = D^{-1/2} W D^{-1/2}`` as a dense float64 matrix.

    Parameters
    ----------
    w : numpy.ndarray
        Symmetric non-negative count matrix with positive row sums.

    Returns
    -------
    numpy.ndarray
        Dense float64 kernel.
    """
    deg = w.sum(axis=1, dtype=np.float64)
    inv_sqrt = 1.0 / np.sqrt(deg)
    k = w.astype(np.float64)
    k *= inv_sqrt[:, None]
    k *= inv_sqrt[None, :]
    return k


def spectrum_by_component(w: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, dict]:
    """Compute the non-trivial spectrum of ``K``, one component block at a time.

    The eigenvalues of a block-diagonal matrix are the union of the blocks'
    eigenvalues, so each connected component is diagonalised on its own, its top
    eigenvalue (the constant mode, equal to 1) is removed, and the rest are merged.
    Singleton components contribute only the removed mode.

    Parameters
    ----------
    w : numpy.ndarray
        Symmetric count matrix.
    labels : numpy.ndarray
        Component label of each node (from :func:`connected_components`).

    Returns
    -------
    tuple of (numpy.ndarray, dict)
        Non-trivial eigenvalues in descending order, and diagnostics with the
        number of removed modes and the largest deviation of a removed mode from 1.
    """
    parts: list[np.ndarray] = []
    max_dev = 0.0
    removed = 0
    n_comp = int(labels.max()) + 1 if labels.size else 0
    for comp in range(n_comp):
        idx = np.flatnonzero(labels == comp)
        removed += 1
        if idx.size == 1:
            continue
        block = w if idx.size == w.shape[0] else w[np.ix_(idx, idx)]
        k = normalized_kernel(block)
        lam = np.sort(scipy.linalg.eigvalsh(k, overwrite_a=True, check_finite=False))[::-1]
        del k
        max_dev = max(max_dev, abs(float(lam[0]) - 1.0))
        parts.append(lam[1:])
    merged = np.concatenate(parts) if parts else np.empty(0)
    merged = np.sort(merged)[::-1]
    return merged, {"removed_constant_modes": removed, "max_constant_mode_deviation": max_dev}


def relative_eigengap(lam: np.ndarray, k: int) -> float | None:
    """Return ``(lam_k - lam_{k+1}) / lam_k`` with 1-indexed ranks.

    Parameters
    ----------
    lam : numpy.ndarray
        Non-trivial eigenvalues in descending order.
    k : int
        Rank of the upper eigenvalue (1-indexed).

    Returns
    -------
    float or None
        The relative gap, or ``None`` when ``lam`` has fewer than ``k + 1`` entries
        or ``lam_k`` is not positive.
    """
    if lam.size < k + 1 or lam[k - 1] <= 0:
        return None
    return float((lam[k - 1] - lam[k]) / lam[k - 1])


def summarize_spectrum(lam: np.ndarray, ranks: Sequence[int] = DEFAULT_RANKS) -> dict:
    """Summarise a non-trivial spectrum for the results file.

    Parameters
    ----------
    lam : numpy.ndarray
        Non-trivial eigenvalues in descending order.
    ranks : sequence of int, optional
        Ranks ``k`` for the relative eigengap, by default (32, 128, 384).

    Returns
    -------
    dict
        Count, extremes, quantiles, the ten largest values and the relative gaps.
    """
    gaps = {str(k): relative_eigengap(lam, k) for k in ranks}
    if lam.size == 0:
        return {"n_nontrivial": 0, "relative_eigengap": gaps}
    qs = [0.0, 0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 1.0]
    return {
        "n_nontrivial": int(lam.size),
        "largest": float(lam[0]),
        "smallest": float(lam[-1]),
        "top10": [float(x) for x in lam[:10]],
        "quantiles": {str(q): float(np.quantile(lam, q)) for q in qs},
        "relative_eigengap": gaps,
    }


def literal_spectrum(lam: np.ndarray, n_components: int) -> np.ndarray:
    """Return the spectrum with only the single global constant mode removed.

    With ``C`` connected components, eigenvalue 1 of ``K`` has multiplicity ``C``.
    Removing only the global constant mode leaves ``C - 1`` eigenvalues equal to 1
    (the component-indicator directions) at the top, followed by the per-component
    non-trivial eigenvalues.

    Parameters
    ----------
    lam : numpy.ndarray
        Per-component non-trivial eigenvalues in descending order.
    n_components : int
        Number of connected components ``C``.

    Returns
    -------
    numpy.ndarray
        Descending spectrum of length ``len(lam) + C - 1``.
    """
    return np.concatenate([np.ones(max(n_components - 1, 0)), lam])


def summarize_literal(
    lam: np.ndarray, n_components: int, ranks: Sequence[int] = DEFAULT_RANKS
) -> dict:
    """Summarise the literal (global-constant-only) spectrum.

    Parameters
    ----------
    lam : numpy.ndarray
        Per-component non-trivial eigenvalues in descending order.
    n_components : int
        Number of connected components.
    ranks : sequence of int, optional
        Ranks ``k`` for the relative eigengap.

    Returns
    -------
    dict
        Spectrum summary plus the multiplicity of eigenvalue 1 (``C - 1``) and, for each
        rank, whether the top-``k`` eigenspace is unique (``lam_k > lam_{k+1}``).
    """
    full = literal_spectrum(lam, n_components)
    out = summarize_spectrum(full, ranks)
    out["multiplicity_of_eigenvalue_1"] = int(max(n_components - 1, 0))
    out["top_k_eigenspace_unique"] = {
        str(k): (bool(full[k - 1] > full[k]) if full.size > k else None) for k in ranks
    }
    out["top_eigenvalues"] = [float(x) for x in full[:TOP_KEPT]]
    return out


def analyse_kernel(w: np.ndarray, ranks: Sequence[int] = DEFAULT_RANKS) -> tuple[np.ndarray, dict]:
    """Run the full Study 3 analysis on one count matrix.

    Parameters
    ----------
    w : numpy.ndarray
        Count matrix (made symmetric internally if needed).
    ranks : sequence of int, optional
        Ranks for the relative eigengap.

    Returns
    -------
    tuple of (numpy.ndarray, dict)
        The per-component non-trivial spectrum (descending) and a JSON-serialisable
        summary with the number of components, the size of the largest one, and two
        spectrum summaries: ``literal`` (pre-registered reading, primary) and
        ``per_component`` (descriptive).
    """
    w, n_asym = symmetrize_counts(w)
    n_comp, labels = connected_components(w)
    sizes = np.bincount(labels)
    lam, diag = spectrum_by_component(w, labels)
    per_component = summarize_spectrum(lam, ranks)
    per_component["top_eigenvalues"] = [float(x) for x in lam[:TOP_KEPT]]
    summary = {
        "n_images": int(w.shape[0]),
        "n_components": int(n_comp),
        "largest_component": int(sizes.max()),
        "singleton_components": int(np.count_nonzero(sizes == 1)),
        "asymmetric_entries_before_symmetrising": n_asym,
        **diag,
        "literal": summarize_literal(lam, int(n_comp), ranks),
        "per_component": per_component,
    }
    return lam, summary
