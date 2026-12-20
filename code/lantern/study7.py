# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 7: census of the caption lantern, feature maps, estimator and decision rules.

Summary
-------
Pure functions for the pre-registered Study 7 (``data/STUDY7-PREREGISTRATION.md``): three
frozen text feature maps (TF-IDF + truncated SVD, BERT mean pooling, Platonic JEPA [CLS]),
the generalized eigenproblem ``P w = rho (S + eps I) w`` over same-image caption pairs, its
cross-fitted spectrum, split-half replicability (Procrustes R and largest principal angle)
with a single-cycle permuted-pairs null, cross-map agreement, a bootstrap over images for the
in-sample ``rho_k``, and the C2-C4 decision labels (C1 is descriptive and carries no label).

Purpose
-------
Measure the spectrum of the pair operator restricted to the linear span of fixed text
features (C1, descriptive), say whether its top-k subspace is identified at this sample size
(C2), whether the faithful end can be certified (C3) and whether different encoders give the
same image-level representation (C4). Everything here is deterministic given the features
and the seeds.

Conventions and choices (each marked ``Choice:`` where it is defined)
---------------------------------------------------------------------
Features are arrays of shape ``(n_images, captions_per_image, d)``. Every estimate centres the
features on the (weighted) mean over the captions in use. The projection of a caption is
linear, so the per-image mean of the projected captions equals the per-image mean feature
projected.

Inputs
------
Caption feature arrays; local directories of the two transformer encoders (no network).
The pinned dataset, model revisions and file hashes are module constants (``EXPECTED_FILES``).

Outputs
-------
Spectra, split-half R and angles, null values, bootstrap intervals, cross-map R and labels as
plain Python or NumPy objects.

How to run
----------
Imported by ``scripts/study7_run.py``; ``uv run --project . --python 3.12 --extra dev pytest
tests/test_study7.py`` exercises it on synthetic data.

Status
------
Registered (Study 7) when run with --run.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import scipy.linalg

from lantern.study2 import measure_R, whiten_states

DATASET = "nlphuji/flickr30k"
DATASET_REVISION = "2b239befc81b6e3f035ce6bd52f5f4d60f5625f7"
CSV_SHA256 = "395990db603ab8bafd5c7ab2746b22058bb1e75b78b3eb56ad755931364ac137"
N_IMAGES = 29000
CAPTIONS_PER_IMAGE = 5
BERT_NAME = "google-bert/bert-base-uncased"
BERT_REVISION = "86b5e0934494bd15c9632b12f734a8a67f723594"
BERT_WEIGHTS_SHA256 = "68d45e234eb4a928074dfd868cead0219ab85354cc53d20e772753c6bb9169d3"
JEPA_NAME = "galilai-group/platonic-captioner-photo (text_jepa/)"
JEPA_REVISION = "c93499dfd07fc19c03469074216d9ae26f409f39"
JEPA_WEIGHTS_SHA256 = "9b53aee225a56aec1339e011cb2fd53ce34b88f17b56a070d02b12f9722d83c8"
PENDING = "PENDING"
# Model key -> {file relative to the model directory: SHA-256}. ``PENDING`` entries are filled
# in (with ``scripts/study7_run.py --hash-files``) before any caption is embedded; the
# registered run refuses to start while one remains.
EXPECTED_FILES: dict[str, dict[str, str]] = {
    "bert": {
        "config.json": "7160e1553ad2ca51d8c1cb066be533db31826e12d173824c1bb0cb1a4f187d20",
        "model.safetensors": BERT_WEIGHTS_SHA256,
        "tokenizer.json": "ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98",
        "tokenizer_config.json": "a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10",
        "vocab.txt": "07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3",
    },
    "jepa": {
        "config.json": "0f09cd12b0080d1161d4f958d32dc6700be5f08767dd38a11417560001d79d14",
        "model.safetensors": JEPA_WEIGHTS_SHA256,
        "tokenizer.json": "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66",
        "tokenizer_config.json": "ea78f33ad97b515b2a75a8e12ab2731acb920ad45e75cbb8c26165d750973090",
        "mean.safetensors": "a2b8871596ed34ef633417f302b747c2688e709a1d326c1e5e052f1383c1bd63",
    },
}
KS = (32, 128)
N_SPLITS = 20
N_BOOT = 200
N_PERM = 20
RIDGE = 1e-6
SVD_COMPONENTS = 768
MAX_TOKENS = 64
BATCH = 256
BOOT_SEED = 0
FAITHFUL_ABOVE = 0.9
R_IDENTIFIED = 0.05
R_NOT_IDENTIFIED = 0.20
MIN_IMAGES_PER_TERM = 2


def pending_files(expected: dict[str, dict[str, str]] | None = None) -> list[str]:
    """List the ``model/file`` entries whose registered SHA-256 is still ``PENDING``.

    Parameters
    ----------
    expected : dict, optional
        Table in the shape of ``EXPECTED_FILES`` (defaults to the module table).

    Returns
    -------
    list of str
        Entries as ``"<model>/<relative file>"``; empty when every hash is filled in.
    """
    table = EXPECTED_FILES if expected is None else expected
    return [f"{m}/{f}" for m, files in table.items() for f, h in files.items() if h == PENDING]


# --------------------------------------------------------------------------- feature maps


def tfidf_vocabulary(
    captions: Sequence[str], captions_per_image: int = CAPTIONS_PER_IMAGE
) -> list[str]:
    """Return the terms found in the captions of at least 2 distinct images (Study 7 section 2).

    Terms are lowercase unigrams and bigrams under the scikit-learn default token pattern
    (``CountVectorizer(binary=True, ngram_range=(1, 2))``). Document frequency is counted per
    image: a term present in any caption of an image counts once for that image, so no term
    enters the vocabulary through the captions of a single image.

    Parameters
    ----------
    captions : sequence of str
        Flat list of captions in image-major order.
    captions_per_image : int, optional
        Captions per image (5).

    Returns
    -------
    list of str
        Kept terms, in the vectorizer's sorted order.
    """
    import scipy.sparse as sp
    from sklearn.feature_extraction.text import CountVectorizer

    counts = CountVectorizer(binary=True, ngram_range=(1, 2))
    X = counts.fit_transform(list(captions)).tocsr()
    n_img = X.shape[0] // captions_per_image
    owner = np.repeat(np.arange(n_img), captions_per_image)
    member = sp.csr_matrix((np.ones(len(owner)), (owner, np.arange(len(owner)))))
    per_image = (member @ X).tocsr()  # (images, terms); positive where any caption has the term
    df = np.asarray((per_image > 0).sum(axis=0)).ravel()
    terms = counts.get_feature_names_out()
    return [str(t) for t in terms[df >= MIN_IMAGES_PER_TERM]]


def tfidf_svd_features(
    captions: Sequence[str],
    n_components: int = SVD_COMPONENTS,
    captions_per_image: int = CAPTIONS_PER_IMAGE,
) -> np.ndarray:
    """Embed captions with TF-IDF followed by a truncated SVD (Study 7 section 2).

    ``TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True,
    vocabulary=tfidf_vocabulary(...))`` and ``TruncatedSVD(n_components=768, random_state=0)``,
    both fitted on all captions given (no pairing information beyond the image count used for
    the vocabulary). Choice: there is no ``min_df``; the vocabulary is the registered
    at-least-2-images rule and every other option keeps the library default.

    Parameters
    ----------
    captions : sequence of str
        Flat list of captions in image-major order.
    n_components : int, optional
        SVD rank, 768 as registered (smaller only for smoke runs).
    captions_per_image : int, optional
        Captions per image (5).

    Returns
    -------
    numpy.ndarray
        Float32 array ``(n_captions, n_components)``.
    """
    from sklearn.decomposition import TruncatedSVD
    from sklearn.feature_extraction.text import TfidfVectorizer

    vocab = tfidf_vocabulary(captions, captions_per_image)
    vec = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True, vocabulary=vocab)
    svd = TruncatedSVD(n_components=n_components, random_state=0)
    return svd.fit_transform(vec.fit_transform(list(captions))).astype(np.float32)


def _transformer_features(
    captions: Sequence[str], model_dir: str, pooling: str, add_pooling_layer: bool
) -> np.ndarray:
    """Embed captions with a local encoder on the CPU in float32 (shared by the two maps).

    Parameters
    ----------
    captions : sequence of str
        Flat list of captions.
    model_dir : str
        Local directory holding the weights and the tokenizer (nothing is downloaded).
    pooling : str
        ``"mean"`` (mean over non-padding tokens) or ``"cls"`` (first token).
    add_pooling_layer : bool
        Passed to the model constructor; ``False`` drops the unused pooler.

    Returns
    -------
    numpy.ndarray
        Float32 array ``(n_captions, hidden_size)``.
    """
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(model_dir, local_files_only=True)
    model = AutoModel.from_pretrained(
        model_dir,
        local_files_only=True,
        dtype=torch.float32,
        add_pooling_layer=add_pooling_layer,
    )
    model = model.to("cpu").eval()
    out: list[np.ndarray] = []
    with torch.no_grad():
        for start in range(0, len(captions), BATCH):
            enc = tok(
                list(captions[start : start + BATCH]),
                padding=True,
                truncation=True,
                max_length=MAX_TOKENS,
                return_tensors="pt",
            )
            h = model(**enc).last_hidden_state
            if pooling == "cls":
                vec = h[:, 0]
            else:
                m = enc["attention_mask"].unsqueeze(-1).to(h.dtype)
                vec = (h * m).sum(dim=1) / m.sum(dim=1)
            out.append(vec.float().numpy())
    return np.concatenate(out).astype(np.float32)


def bert_mean_features(captions: Sequence[str], model_dir: str) -> np.ndarray:
    """Embed captions with BERT: mean of the last hidden layer over non-padding tokens.

    Inputs are truncated to 64 tokens. Choice: the encoder is loaded without the
    masked-language-model head (``AutoModel``); the last hidden layer is identical and the
    vocabulary projection is skipped. The pooler is kept at its default and unused.

    Parameters
    ----------
    captions : sequence of str
        Flat list of captions.
    model_dir : str
        Local directory of ``google-bert/bert-base-uncased``.

    Returns
    -------
    numpy.ndarray
        Float32 array ``(n_captions, 768)``.
    """
    return _transformer_features(captions, model_dir, "mean", True)


def jepa_cls_features(captions: Sequence[str], model_dir: str) -> np.ndarray:
    """Embed captions with the Platonic JEPA text encoder: last-layer [CLS] token.

    ``AutoModel`` with ``add_pooling_layer=False``, 64 tokens, tokenizer from the same folder.

    Parameters
    ----------
    captions : sequence of str
        Flat list of captions.
    model_dir : str
        Local directory of the ``text_jepa/`` folder (weights and tokenizer).

    Returns
    -------
    numpy.ndarray
        Float32 array ``(n_captions, hidden_size)``.
    """
    return _transformer_features(captions, model_dir, "cls", False)


# --------------------------------------------------------------------------- estimator


def centre(X: np.ndarray, weights: np.ndarray | None = None) -> np.ndarray:
    """Subtract the (image-weighted) mean over all captions in use.

    Parameters
    ----------
    X : numpy.ndarray
        Features ``(n, c, d)``.
    weights : numpy.ndarray, optional
        Image weights ``(n,)``; uniform when omitted.

    Returns
    -------
    numpy.ndarray
        Float64 centred copy of ``X``.
    """
    X = np.asarray(X, dtype=np.float64)
    w = np.ones(len(X)) if weights is None else np.asarray(weights, dtype=np.float64)
    mu = np.einsum("n,ncd->d", w, X) / (X.shape[1] * w.sum())
    return X - mu


def covariance(X: np.ndarray, weights: np.ndarray | None = None) -> np.ndarray:
    """Return S, the covariance over captions of centred features.

    Parameters
    ----------
    X : numpy.ndarray
        Centred features ``(n, c, d)``.
    weights : numpy.ndarray, optional
        Image weights ``(n,)`` (bootstrap multiplicities); uniform when omitted.

    Returns
    -------
    numpy.ndarray
        Symmetric ``(d, d)`` matrix.
    """
    n, c, d = X.shape
    flat = X.reshape(n * c, d)
    if weights is None:
        return flat.T @ flat / (n * c)
    w = np.asarray(weights, dtype=np.float64)
    return (flat * np.repeat(w, c)[:, None]).T @ flat / (c * w.sum())


def pair_matrix(
    X: np.ndarray, weights: np.ndarray | None = None, perm: np.ndarray | None = None
) -> np.ndarray:
    """Return P, the mean of the symmetrized caption-pair products over unordered pairs.

    For image ``z`` and caption indices ``a < b`` the term is
    ``(x[z, a] y[z, b]^T + y[z, b] x[z, a]^T) / 2`` with ``y = x`` for the real pairing
    (the c(c-1)/2 = 10 same-image pairs). With ``perm`` it is the permuted-pairs null:
    ``y[z] = x[perm[z]]``, i.e. caption ``a`` of image ``z`` is paired with caption ``b`` of
    image ``perm[z]``. Choice: the null uses the same 10 index pairs ``a < b`` as the real
    estimator, with the first caption always from ``z`` and the second from ``perm[z]`` (``perm``
    is a single-cycle permutation without fixed points, see ``cyclic_permutation``);
    the sum over ``a < b`` is formed with running sums, so only ``c - 1`` products are needed.

    Parameters
    ----------
    X : numpy.ndarray
        Centred features ``(n, c, d)``.
    weights : numpy.ndarray, optional
        Image weights ``(n,)``; uniform when omitted.
    perm : numpy.ndarray, optional
        Permutation of ``range(n)`` for the null.

    Returns
    -------
    numpy.ndarray
        Symmetric ``(d, d)`` matrix.
    """
    n, c, d = X.shape
    w = np.ones(n) if weights is None else np.asarray(weights, dtype=np.float64)
    Y = X if perm is None else X[perm]
    run = np.zeros((n, d))
    G = np.zeros((d, d))
    for b in range(1, c):
        run += X[:, b - 1]
        G += (run * w[:, None]).T @ Y[:, b]
    return (G + G.T) / 2.0 / (c * (c - 1) / 2.0 * w.sum())


def pair_spectrum(S: np.ndarray, P: np.ndarray, eigvals_only: bool = False):
    """Solve ``P w = rho (S + eps I) w`` with ``eps = 1e-6 trace(S) / d``.

    Parameters
    ----------
    S, P : numpy.ndarray
        Covariance and pair matrix ``(d, d)``.
    eigvals_only : bool, optional
        Return only the eigenvalues.

    Returns
    -------
    numpy.ndarray or tuple
        Eigenvalues in descending order, and unless ``eigvals_only`` the eigenvectors as
        columns in the same order.
    """
    d = S.shape[0]
    eps = RIDGE * np.trace(S) / d
    res = scipy.linalg.eigh(P, S + eps * np.eye(d), eigvals_only=eigvals_only)
    if eigvals_only:
        return res[::-1]
    return res[0][::-1], res[1][:, ::-1]


def rayleigh_ratio(V: np.ndarray, S: np.ndarray, P: np.ndarray) -> np.ndarray:
    """Return ``w_i^T P w_i / w_i^T S w_i`` for every column of ``V`` (no ridge).

    Parameters
    ----------
    V : numpy.ndarray
        Directions as columns ``(d, m)``.
    S, P : numpy.ndarray
        Covariance and pair matrix of the evaluation sample.

    Returns
    -------
    numpy.ndarray
        Pair correlations ``(m,)``.
    """
    return np.einsum("ij,ij->j", V, P @ V) / np.einsum("ij,ij->j", V, S @ V)


def split_halves(n: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Split ``range(n)`` at random into two halves (the second has the extra image if odd).

    Parameters
    ----------
    n : int
        Number of images.
    seed : int
        Split seed.

    Returns
    -------
    tuple of numpy.ndarray
        Sorted indices of the two halves.
    """
    p = np.random.default_rng(seed).permutation(n)
    h = n // 2
    return np.sort(p[:h]), np.sort(p[h:])


def cyclic_permutation(m: int, rng: np.random.Generator) -> np.ndarray:
    """Return a uniformly random single-cycle permutation of ``range(m)`` (no fixed point).

    Choice: a single cycle (one cycle through all ``m`` images in random order), so the
    permutation has no fixed point and no image is ever paired with itself in the null.

    Parameters
    ----------
    m : int
        Size (at least 2).
    rng : numpy.random.Generator
        Source of randomness.

    Returns
    -------
    numpy.ndarray
        ``perm`` with ``perm[z] != z`` for all ``z``.
    """
    order = rng.permutation(m)
    perm = np.empty(m, dtype=np.int64)
    perm[order] = np.roll(order, -1)
    return perm


def principal_angle_max(A: np.ndarray, B: np.ndarray) -> float:
    """Return the largest principal angle in degrees between two whitened representations.

    Choice: both representations are whitened with uniform image weights, so the principal
    cosines are the singular values of ``A^T B / n``; a rank-deficient representation gives
    zero singular values and hence an angle of 90 degrees.

    Parameters
    ----------
    A, B : numpy.ndarray
        Whitened per-image representations ``(n, k)`` (uniform weights).

    Returns
    -------
    float
        ``arccos`` of the smallest singular value, in degrees.
    """
    cos = np.linalg.svd(A.T @ B / len(A), compute_uv=False)
    return float(np.degrees(np.arccos(np.clip(cos.min(), 0.0, 1.0))))


def subspace_R(Xbar: np.ndarray, VA: np.ndarray, VB: np.ndarray, k: int) -> tuple[float, float]:
    """Return the Study 2 Procrustes R and the largest principal angle of two top-k subspaces.

    Parameters
    ----------
    Xbar : numpy.ndarray
        Per-image mean features ``(n, d)`` (mean over the captions of each image).
    VA, VB : numpy.ndarray
        Direction matrices ``(d, >= k)``; the first ``k`` columns are used.
    k : int
        Subspace dimension.

    Returns
    -------
    float
        ``R`` after centring and whitening both representations with uniform weights.
    float
        Largest principal angle (degrees) between the two whitened representations.
    """
    w = np.full(len(Xbar), 1.0 / len(Xbar))
    A, _ = whiten_states(Xbar @ VA[:, :k], w)
    B, _ = whiten_states(Xbar @ VB[:, :k], w)
    return float(measure_R(A, B, w)), principal_angle_max(A, B)


def split_analysis(
    X: np.ndarray, Xbar: np.ndarray, seed: int, ks: Sequence[int] = KS, null: bool = True
) -> dict:
    """Run one split: cross-fitted pair correlations, split-half R and angle, and the null.

    Choice: the null uses the same halves as the real split; within each half the pairing
    is replaced by a random single-cycle permutation of the half's images (a permutation
    without fixed points, generator seeded by ``(seed, 1000 + half)``), directions are
    re-solved with the unchanged S, and R and the largest principal angle are measured on
    all images exactly as for the real split.

    Parameters
    ----------
    X : numpy.ndarray
        Features ``(n, c, d)``, centred on all captions.
    Xbar : numpy.ndarray
        Per-image mean of ``X`` ``(n, d)``.
    seed : int
        Split seed.
    ks : sequence of int, optional
        Subspace dimensions for R.
    null : bool, optional
        Also compute the null values.

    Returns
    -------
    dict
        ``rho_tilde`` (2, d) cross-fitted pair correlations (A->B, B->A); ``R`` and
        ``angle`` (degrees) mapping k to a float, and the same two under ``R_null`` and
        ``angle_null`` when ``null`` is set.
    """
    halves = split_halves(len(X), seed)
    Xs = [centre(X[i]) for i in halves]
    S = [covariance(x) for x in Xs]
    P = [pair_matrix(x) for x in Xs]
    V = [pair_spectrum(S[h], P[h])[1] for h in (0, 1)]
    rho = np.stack([rayleigh_ratio(V[0], S[1], P[1]), rayleigh_ratio(V[1], S[0], P[0])])
    real = {k: subspace_R(Xbar, V[0], V[1], k) for k in ks}
    out = {
        "rho_tilde": rho,
        "R": {k: v[0] for k, v in real.items()},
        "angle": {k: v[1] for k, v in real.items()},
    }
    if null:
        Vn = []
        for h in (0, 1):
            rng = np.random.default_rng((seed, 1000 + h))
            Pn = pair_matrix(Xs[h], perm=cyclic_permutation(len(Xs[h]), rng))
            Vn.append(pair_spectrum(S[h], Pn)[1])
        nul = {k: subspace_R(Xbar, Vn[0], Vn[1], k) for k in ks}
        out["R_null"] = {k: v[0] for k, v in nul.items()}
        out["angle_null"] = {k: v[1] for k, v in nul.items()}
    return out


def bootstrap_spectrum(
    X: np.ndarray, ks: Sequence[int] = KS, n_boot: int = N_BOOT, seed: int = BOOT_SEED
) -> dict:
    """Bootstrap images for the in-sample ``rho_k`` only (95% percentile interval).

    Each resample draws ``n`` images with replacement (generator seeded by ``seed``) and is
    handled through multiplicity weights, centred on the weighted mean. No interval is
    formed for the gaps.

    Parameters
    ----------
    X : numpy.ndarray
        Features ``(n, c, d)``.
    ks : sequence of int, optional
        Ranks to report.
    n_boot : int, optional
        Number of resamples.
    seed : int, optional
        Resampling seed.

    Returns
    -------
    dict
        For each k (string key): ``rho`` with ``lo`` and ``hi``, and the draws ``rho_draws``.
    """
    rng = np.random.default_rng(seed)
    n = len(X)
    rho = {k: [] for k in ks}
    for _ in range(n_boot):
        counts = np.bincount(rng.integers(0, n, n), minlength=n)
        keep = np.flatnonzero(counts)
        w = counts[keep].astype(np.float64)
        Xb = centre(X[keep], w)
        lam = pair_spectrum(covariance(Xb, w), pair_matrix(Xb, w), eigvals_only=True)
        for k in ks:
            rho[k].append(lam[k - 1])
    out = {}
    for k in ks:
        r = np.array(rho[k])
        out[str(k)] = {
            "rho": {"lo": float(np.percentile(r, 2.5)), "hi": float(np.percentile(r, 97.5))},
            "rho_draws": r.tolist(),
        }
    return out


def analyse_map(
    F: np.ndarray,
    captions_per_image: int = CAPTIONS_PER_IMAGE,
    ks: Sequence[int] = KS,
    n_splits: int = N_SPLITS,
    n_boot: int = N_BOOT,
) -> tuple[dict, dict]:
    """Run the full Study 7 estimator on one feature map.

    Parameters
    ----------
    F : numpy.ndarray
        Caption features ``(n_images * captions_per_image, d)``, image-major order.
    captions_per_image : int, optional
        Captions per image (5).
    ks : sequence of int, optional
        Ranks for R, angles, cross-fitted gaps and intervals.
    n_splits : int, optional
        Number of split seeds ``0 .. n_splits - 1`` (20 as registered), real and null.
    n_boot : int, optional
        Bootstrap resamples (seed ``BOOT_SEED``).

    Returns
    -------
    dict
        ``in_sample`` and ``crossfit_median`` spectra, ``crossfit_all`` (the ``2 * n_splits``
        values per index), ``crossfit_gaps`` (per k, the ``2 * n_splits`` values of
        ``rho_tilde_k - rho_tilde_(k+1)``), ``R``/``R_null`` and ``angle``/``angle_null`` per
        k (lists over splits), ``bootstrap`` (in-sample ``rho_k`` only).
    dict
        Whitened in-sample top-k per-image representations per k, for the cross-map step.
    """
    X = centre(np.asarray(F).reshape(-1, captions_per_image, F.shape[1]))
    Xbar = X.mean(axis=1)
    lam, V = pair_spectrum(covariance(X), pair_matrix(X))
    w = np.full(len(X), 1.0 / len(X))
    reps = {k: whiten_states(Xbar @ V[:, :k], w)[0] for k in ks}
    runs = [split_analysis(X, Xbar, s, ks) for s in range(n_splits)]
    cf = np.concatenate([r["rho_tilde"] for r in runs])
    result = {
        "in_sample": lam,
        "crossfit_median": np.median(cf, axis=0),
        "crossfit_all": cf,
        "crossfit_gaps": {k: (cf[:, k - 1] - cf[:, k]).tolist() for k in ks},
        "bootstrap": bootstrap_spectrum(X, ks, n_boot, BOOT_SEED),
    }
    for key in ("R", "R_null", "angle", "angle_null"):
        result[key] = {k: [r[key][k] for r in runs] for k in ks}
    return result, reps


def cross_map_R(
    reps: dict[str, np.ndarray], n_perm: int = N_PERM
) -> tuple[dict[str, dict[str, float]], dict[str, float]]:
    """Return R between every two maps and the image-permuted chance reference per map.

    The chance reference is the median over ``n_perm`` seeds of R between a map's whitened
    representation and the same representation with images permuted. Choice: one reference
    per map (not per pair), permutation seeds ``0 .. n_perm - 1``.

    Parameters
    ----------
    reps : dict
        Map name to whitened per-image representation ``(n, k)``.
    n_perm : int, optional
        Number of permutations.

    Returns
    -------
    dict
        ``R[a][b]`` for each ordered pair of maps (diagonal 0).
    dict
        Chance reference per map.
    """
    names = list(reps)
    n = len(next(iter(reps.values())))
    w = np.full(n, 1.0 / n)
    R = {a: {b: float(measure_R(reps[a], reps[b], w)) for b in names} for a in names}
    chance = {}
    for a in names:
        vals = [
            measure_R(reps[a], reps[a][np.random.default_rng(s).permutation(n)], w)
            for s in range(n_perm)
        ]
        chance[a] = float(np.median(vals))
    return R, chance


# --------------------------------------------------------------------------- decisions


def decide(rho_cf: float, r_median: float, null_p5: float) -> dict:
    """Apply the Study 7 decision rules C2 and C3 for one feature map and one k.

    C1 is descriptive and has no label. Choices: "below the 5th percentile" is strict
    (``<``); the faithful end needs ``rho_cf > 0.9`` strictly; otherwise C3 is reported as a
    lower bound with its value.

    Parameters
    ----------
    rho_cf : float
        Cross-fitted pair correlation at rank k (median over the 40 values).
    r_median : float
        Median split-half R over the 20 splits.
    null_p5 : float
        5th percentile of the null R over the 20 null splits.

    Returns
    -------
    dict
        ``C2`` ("identified", "weakly identified" or "not identified"), ``C3`` ("faithful
        end" or "lower bound; position of the unrestricted operator undetermined") and
        ``C3_value`` (the cross-fitted median ``rho_tilde_k``).
    """
    below = r_median < null_p5
    if r_median <= R_IDENTIFIED and below:
        c2 = "identified"
    elif r_median >= R_NOT_IDENTIFIED or not below:
        c2 = "not identified"
    else:
        c2 = "weakly identified"
    if rho_cf > FAITHFUL_ABOVE:
        c3 = "faithful end"
    else:
        c3 = "lower bound; position of the unrestricted operator undetermined"
    return {"C2": c2, "C3": c3, "C3_value": float(rho_cf)}


def label_map(result: dict, ks: Sequence[int] = KS) -> dict[str, dict]:
    """Apply ``decide`` to an ``analyse_map`` result at every k.

    Parameters
    ----------
    result : dict
        Output of ``analyse_map``.
    ks : sequence of int, optional
        Ranks to label.

    Returns
    -------
    dict
        Rank (string key) to the labels of ``decide``.
    """
    return {
        str(k): decide(
            float(result["crossfit_median"][k - 1]),
            float(np.median(result["R"][k])),
            float(np.percentile(result["R_null"][k], 5)),
        )
        for k in ks
    }


def decide_c4_pair(r: float, chance_a: float, chance_b: float) -> str:
    """Label one pair of maps for C4.

    Parameters
    ----------
    r : float
        R between the two maps' per-image representations.
    chance_a, chance_b : float
        Image-permuted chance references of the two maps.

    Returns
    -------
    str
        "encoder-independent" if ``r <= 0.05``; "encoder-dependent" if ``r >= 0.20`` and
        ``r`` is strictly below both chance references; otherwise "mixed".
    """
    if r <= R_IDENTIFIED:
        return "encoder-independent"
    if r >= R_NOT_IDENTIFIED and r < chance_a and r < chance_b:
        return "encoder-dependent"
    return "mixed"


def label_cross_map(R: dict, chance: dict[str, float]) -> dict:
    """Apply C4 to every unordered pair of maps at one k.

    Parameters
    ----------
    R : dict
        ``R[a][b]`` as returned by ``cross_map_R``.
    chance : dict
        Chance reference per map as returned by ``cross_map_R``.

    Returns
    -------
    dict
        ``pairs`` mapping ``"a|b"`` to its label (maps in the order given).
    """
    names = list(R)
    pairs = {
        f"{a}|{b}": decide_c4_pair(R[a][b], chance[a], chance[b])
        for i, a in enumerate(names)
        for b in names[i + 1 :]
    }
    return {"pairs": pairs}


def summarise_c4(labels_k32: dict) -> str:
    """Summarise C4 from the pair labels at k = 32.

    Parameters
    ----------
    labels_k32 : dict
        Output of ``label_cross_map`` at k = 32.

    Returns
    -------
    str
        "the encoder decides" if every pair is encoder-dependent; "the captions decide" if
        every pair is encoder-independent; otherwise "mixed".
    """
    vals = set(labels_k32["pairs"].values())
    if vals == {"encoder-dependent"}:
        return "the encoder decides"
    if vals == {"encoder-independent"}:
        return "the captions decide"
    return "mixed"
