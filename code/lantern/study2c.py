# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 2c, who decides what a flexible encoder learns from same-state pairs.

Summary
-------
Implements the separate registration ``data/STUDY2C-PREREGISTRATION.md``: synthetic worlds
(smooth and unstructured renderings of 36 states), the Monte Carlo confusion operator of each
modality, its top-k eigenspace, the frozen predictions derived from it, and the runner that trains
MLP encoders on same-state pairs and evaluates them against those predictions.

Purpose
-------
Test, on trained nonlinear encoders, whether the top eigenspace of the confusion operator decides
the representation where the operator has a gap, and what decides where it does not. This module
holds the worlds, operators, cell list, seeds and the per-cell runner; the decision rules live in
``scripts/study2c_decide.py``.

Inputs
------
Command-line options (see ``--help``). ``--run`` additionally requires the environment variable
``LANTERN_RUN_STUDY2C=1`` and a predictions file whose SHA-256 equals the value recorded in
section 8 of the registration; it is meant to be run exactly once.

Outputs
-------
One JSON file per cell in the output directory (``w<world>_<cell id>.json``): the raw per-state
means of both evaluation sets of every stream of every pair, the section 5 measures already
computed (R between streams, evaluation floors, fit, continuation and principal-component R),
NaN counts, timing and library versions.

How to run
----------
Development smoke run, never on the registered worlds::

    uv run --project . --python 3.12 --extra dev \
        python -m lantern.study2c --smoke --out /path/to/scratch

Status
------
Registered (Study 2c) when run with ``--run``. ``--smoke`` uses world seeds >= 9000, pair seeds
>= 900 and 50 steps, and carries no registered result.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
Choices the registration leaves open are marked ``Choice:`` in docstrings.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

from lantern import study2 as s2
from lantern.study2b import registered_predictions_hash

ROOT = Path(__file__).resolve().parents[2]
RUN_ENV = "LANTERN_RUN_STUDY2C"
PREREG_PATH = ROOT / "data" / "STUDY2C-PREREGISTRATION.md"
REGISTERED_OUT = ROOT / "output" / "study2c"
N_STATES = 36
GRID_SIDE = 6
K = 4
PAIR_SEEDS = tuple(range(300, 320))
EVAL_DRAWS = 1024
MC_DRAWS = 32_000
BAND_MIN_GAP = 0.005
BAND_MIN_LAMBDA = 0.1
BAND_MAX_PRECISION = 0.02
ALT_MIN_R = 0.1
SMOOTH_SCALE = (6.0, 1.5)
SMOOTH_ANGLES = {"A": 0.0, "B0": 0.0, "B45": np.pi / 4, "B90": np.pi / 2}
FAMILIES = {
    "smooth": {
        "world_seeds": (3201, 3202, 3203),
        "sigmas": (1.0, 2.0, 3.0, 4.0, 6.0, 10.0, 16.0),
        "modalities": ("A", "B0", "B45", "B90"),
        "streams": ("A", "Ap", "B0", "B45", "B90"),
        "stream_table": (0, 0, 1, 2, 3),
        "smoke_world_seed": 9001,
    },
    "unstructured": {
        "world_seeds": (3301, 3302, 3303),
        "sigmas": (0.5, 1.0, 2.0, 4.0, 6.0, 10.0, 16.0),
        "modalities": ("A", "B"),
        "streams": ("A", "Ap", "B"),
        "stream_table": (0, 0, 1),
        "smoke_world_seed": 9301,
    },
}
DARK_SIGMA = 16.0
SMOKE_PAIR_SEEDS = (900, 901)
SMOKE_STEPS = 50
SMOKE_MC_DRAWS = 200


def build_world(family: str, world_seed: int) -> dict[str, np.ndarray]:
    """Draw the clean renderings of every modality of a world (section 3).

    Smooth: one generator ``default_rng(world_seed)`` draws, in this order, ``G`` (128 x 2
    standard normal) and then ``b`` (128 uniform on ``[0, 2 pi)``) for A (angle 0), B0 (0), B45
    (``pi / 4``) and B90 (``pi / 2``). With ``Omega = (G diag(6, 1.5)) R(theta)^T`` the rendering
    is ``sqrt(2) cos(Omega u + b)`` at ``u = (i / 5, j / 5)`` for state ``z = 6 i + j``.
    Unstructured: the same generator draws A and then B, each 36 x 128 standard normal.

    Parameters
    ----------
    family : {"smooth", "unstructured"}
        World family.
    world_seed : int
        World seed.

    Returns
    -------
    dict of str to numpy.ndarray
        Modality name to table ``(36, 128)``, in table-index order.
    """
    rng = np.random.default_rng(world_seed)
    if family == "unstructured":
        return {m: rng.normal(size=(N_STATES, s2.IN_DIM)) for m in FAMILIES[family]["modalities"]}
    if family != "smooth":
        raise ValueError(f"unknown family {family!r}")
    z = np.arange(N_STATES)
    u = np.stack([z // GRID_SIDE, z % GRID_SIDE], axis=1) / (GRID_SIDE - 1)
    tables = {}
    for name in FAMILIES[family]["modalities"]:
        G = rng.normal(size=(s2.IN_DIM, 2))
        b = rng.uniform(0.0, 2.0 * np.pi, size=s2.IN_DIM)
        c, s = np.cos(SMOOTH_ANGLES[name]), np.sin(SMOOTH_ANGLES[name])
        Omega = (G * np.array(SMOOTH_SCALE)) @ np.array([[c, -s], [s, c]]).T
        tables[name] = np.sqrt(2.0) * np.cos(u @ Omega.T + b)
    return tables


def confusion_operator(
    table: np.ndarray, sigma: float, draws: int, seed_seq: list[int], symmetrize: bool = True
) -> np.ndarray:
    """Estimate the symmetrized confusion operator of one modality by Monte Carlo.

    For each state ``z`` (in order) ``draws`` observations ``x = t(z) + sigma eps`` are drawn from
    ``default_rng(seed_seq)``; the row is the mean over draws of the posterior ``P(z' | x)`` under
    the uniform prior, computed with a log-sum-exp (the part of the squared distance that does not
    depend on ``z'`` is dropped). Choice: one generator, one ``normal(size=(draws, d))`` call per
    state in state order.

    Parameters
    ----------
    table : numpy.ndarray
        Clean renderings ``(n, d)``.
    sigma : float
        Observation noise.
    draws : int
        Draws per state (32,000 registered).
    seed_seq : list of int
        ``[world_seed, modality index, round(1000 sigma), replicate]``.
    symmetrize : bool, optional
        Return ``(C + C^T) / 2`` (registered); ``False`` returns the row-stochastic ``C``.

    Returns
    -------
    numpy.ndarray
        The operator ``(n, n)``.
    """
    rng = np.random.default_rng(seed_seq)
    n, d = table.shape
    sq = (table**2).sum(1)
    C = np.zeros((n, n))
    for z in range(n):
        x = table[z] + sigma * rng.normal(size=(draws, d))
        logit = (2.0 * x @ table.T - sq[None, :]) / (2.0 * sigma**2)
        logit -= logit.max(axis=1, keepdims=True)
        post = np.exp(logit)
        post /= post.sum(axis=1, keepdims=True)
        C[z] = post.mean(axis=0)
    return (C + C.T) / 2.0 if symmetrize else C


def top_k(C: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Return the spectrum of ``H C H`` and its top-k eigenvectors scaled by ``sqrt(n)``.

    Choice: each eigenvector's sign is fixed so that its largest-magnitude entry is positive (R
    does not depend on it; it makes the frozen file reproducible).

    Parameters
    ----------
    C : numpy.ndarray
        Symmetric operator ``(n, n)``.
    k : int
        Number of eigenvectors.

    Returns
    -------
    eigenvalues : numpy.ndarray
        All ``n`` eigenvalues, descending.
    V : numpy.ndarray
        ``(n, k)`` eigenvectors times ``sqrt(n)`` (identity covariance under uniform weights).
    """
    n = C.shape[0]
    H = np.eye(n) - 1.0 / n
    w, U = np.linalg.eigh(H @ C @ H)
    order = np.argsort(w)[::-1]
    return w[order], _fix_sign(U[:, order[:k]]) * np.sqrt(n)


def _fix_sign(V: np.ndarray) -> np.ndarray:
    """Flip each column so that its largest-magnitude entry is positive.

    Parameters
    ----------
    V : numpy.ndarray
        Matrix ``(n, k)``.

    Returns
    -------
    numpy.ndarray
        The matrix with the sign convention applied column by column.
    """
    return V * np.where(V[np.abs(V).argmax(axis=0), np.arange(V.shape[1])] < 0, -1.0, 1.0)


def pca_k(table: np.ndarray, k: int) -> np.ndarray:
    """Return the top-k principal components of a clean table as per-state coordinates.

    The columns are the top-k left singular vectors of the column-centred table times
    ``sqrt(n)`` (zero mean and identity covariance under uniform weights), with the sign
    convention of :func:`top_k`.

    Parameters
    ----------
    table : numpy.ndarray
        Clean renderings ``(n, d)``.
    k : int
        Number of components.

    Returns
    -------
    numpy.ndarray
        ``(n, k)`` coordinates.
    """
    n = table.shape[0]
    U, _, _ = np.linalg.svd(table - table.mean(axis=0), full_matrices=False)
    return _fix_sign(U[:, :k]) * np.sqrt(n)


def sigma_star(sigmas, gaps_rep1, gaps_rep2) -> float:
    """Return the sigma with the largest mean of the two replicates' ``gap_k`` (first on a tie).

    Parameters
    ----------
    sigmas : sequence of float
        Grid in order.
    gaps_rep1, gaps_rep2 : sequence of float
        ``gap_k`` of modality A per sigma, replicate 1 and 2.

    Returns
    -------
    float
        The selected sigma.
    """
    mean = (np.asarray(gaps_rep1, dtype=float) + np.asarray(gaps_rep2, dtype=float)) / 2.0
    return sigmas[int(np.argmax(mean))]


def study2c_cells() -> list[tuple[str, int, float]]:
    """Return the 42 cells ``(family, world_seed, sigma)`` in registered order.

    The position in this list is the global cell index used for sharding.

    Returns
    -------
    list of tuple
        Smooth worlds first, each world over its sigma grid, then the unstructured worlds.
    """
    return [
        (fam, ws, sg)
        for fam, f in FAMILIES.items()
        for ws in f["world_seeds"]
        for sg in f["sigmas"]
    ]


def cell_spec(family: str, sigma: float) -> s2.CellSpec:
    """Build the Study 2 cell specification of a Study 2c cell.

    Parameters
    ----------
    family : str
        World family (used as the arm label).
    sigma : float
        Observation noise.

    Returns
    -------
    lantern.study2.CellSpec
        Same-state kernel, MLP encoder, ``k = 4``, ``n = 36``.
    """
    return s2.CellSpec(N_STATES, K, "same", 0.0, family, "mlp", sigma)


def cell_file(world_seed: int, spec: s2.CellSpec) -> str:
    """Return the result file name of a cell.

    Parameters
    ----------
    world_seed : int
        World seed.
    spec : lantern.study2.CellSpec
        The cell.

    Returns
    -------
    str
        ``w<world>_<cell id>.json``.
    """
    return f"w{world_seed}_{spec.cell_id}.json"


def stream_layout(family: str, pairs) -> dict:
    """Return the stream layout of a cell: pair-major, streams within a pair in registered order.

    Stream ``j`` of pair ``s`` has encoder seed ``100000 + 10 s + j``, batch-and-noise seed
    ``200000 + 10 s + j`` and evaluation generators ``300000 + 10 s + j`` and
    ``400000 + 10 s + j``.

    Parameters
    ----------
    family : str
        World family.
    pairs : iterable of int
        Pair seeds.

    Returns
    -------
    dict
        ``names`` (stream names), and per global stream ``pair``, ``stream`` (index within the
        pair), ``mod_index``, ``init``, ``batch``, ``eval1`` and ``eval2`` seeds.
    """
    f = FAMILIES[family]
    out: dict = {k: [] for k in ("pair", "stream", "mod_index", "init", "batch", "eval1", "eval2")}
    for s in pairs:
        for j, table_index in enumerate(f["stream_table"]):
            out["pair"].append(s)
            out["stream"].append(j)
            out["mod_index"].append(table_index)
            out["init"].append(100_000 + 10 * s + j)
            out["batch"].append(200_000 + 10 * s + j)
            out["eval1"].append(300_000 + 10 * s + j)
            out["eval2"].append(400_000 + 10 * s + j)
    return {"names": list(f["streams"]), **out}


def _sig(x):
    """Round floats (recursively through lists) to 12 decimals, turning ``-0.0`` into ``0.0``.

    Parameters
    ----------
    x : float or list
        Value or nested list.

    Returns
    -------
    float or list
        Rounded value of the same shape.
    """
    if isinstance(x, list):
        return [_sig(v) for v in x]
    return round(float(x), 12) + 0.0


def is_band(entry: dict) -> bool:
    """Apply the band conditions of section 4 to one modality entry.

    Parameters
    ----------
    entry : dict
        With ``gap_k``, ``eigenvalues`` (``lambda_k`` is element ``k - 1``) and ``precision``.

    Returns
    -------
    bool
        ``gap_k >= 0.005`` and ``lambda_k >= 0.1`` and ``precision <= 0.02``.
    """
    return bool(
        entry["gap_k"] >= BAND_MIN_GAP
        and entry["eigenvalues"][K - 1] >= BAND_MIN_LAMBDA
        and entry["precision"] <= BAND_MAX_PRECISION
    )


def world_predictions(family: str, world_seed: int, draws: int = MC_DRAWS) -> dict:
    """Compute the frozen prediction entry of one world (section 4).

    For every sigma of the grid and every modality, two Monte Carlo operators (last seed
    component 1 and 2, modality index = table index) give the eigenvalues
    ``lambda_1 .. lambda_(k+1)`` and ``gap_k`` of both replicates, the precision
    ``R(V_k, V_k')`` and ``V_k`` (from the first estimate), and the predicted
    ``R(V_k(C_A), V_k(C_B))`` for every cross pair. Per world, ``PCA_k`` of modality A is stored;
    per sigma, the two alternatives of H1 for modality A (``R(V_k(sigma), V_k(sigma_c))`` and
    ``R(V_k(sigma), PCA_k)``) with their ``applies`` flags (``R >= 0.1``) and whether the band
    cell is discriminating. Numbers are rounded to 12 decimals; band and alternative flags are
    computed before rounding. Choice: ``sigma*`` is taken from the rounded ``gap_k`` values, so it
    can be recomputed from the stored file.

    Parameters
    ----------
    family : str
        World family.
    world_seed : int
        World seed.
    draws : int, optional
        Monte Carlo draws per state (32,000 registered).

    Returns
    -------
    dict
        JSON-serializable world entry with ``sigma_star``, ``sigma_c`` per modality, ``PCA_k`` and
        ``per_sigma`` entries.
    """
    f = FAMILIES[family]
    tables = build_world(family, world_seed)
    p = np.full(N_STATES, 1.0 / N_STATES)
    per_sigma, raw_a = [], []
    for sigma in f["sigmas"]:
        mods, raw = {}, {}
        for m_index, name in enumerate(f["modalities"]):
            (w, V), (w2, V2) = (
                top_k(
                    confusion_operator(
                        tables[name], sigma, draws, [world_seed, m_index, round(1000 * sigma), rep]
                    ),
                    K,
                )
                for rep in (1, 2)
            )
            mod = {
                "eigenvalues": w[: K + 1].tolist(),
                "gap_k": float(w[K - 1] - w[K]),
                "eigenvalues_rep2": w2[: K + 1].tolist(),
                "gap_k_rep2": float(w2[K - 1] - w2[K]),
                "precision": s2.measure_R(V, V2, p),
            }
            mod["band"] = is_band(mod)
            raw[name] = V
            mods[name] = {**_sig_dict(mod), "band": mod["band"], "V_k": _sig(V.tolist())}
        cross = {
            name: {
                "R_pred": _sig(s2.measure_R(raw["A"], raw[name], p)),
                "band": bool(mods["A"]["band"] and mods[name]["band"]),
            }
            for name in f["modalities"][1:]
        }
        raw_a.append(raw["A"])
        per_sigma.append({"sigma": sigma, "modalities": mods, "cross": cross})
    sigma_c = {
        name: next((e["sigma"] for e in per_sigma if e["modalities"][name]["band"]), None)
        for name in f["modalities"]
    }
    pca = pca_k(tables["A"], K)
    c_idx = None if sigma_c["A"] is None else list(f["sigmas"]).index(sigma_c["A"])
    for e, v in zip(per_sigma, raw_a, strict=True):
        r_cont = None if c_idx is None else s2.measure_R(v, raw_a[c_idx], p)
        r_pca = s2.measure_R(v, pca, p)
        applies = {
            "continuation": r_cont is not None and bool(r_cont >= ALT_MIN_R),
            "pca": bool(r_pca >= ALT_MIN_R),
        }
        e["alternatives"] = {
            "continuation": {
                "R": None if r_cont is None else _sig(r_cont),
                "applies": applies["continuation"],
            },
            "pca": {"R": _sig(r_pca), "applies": applies["pca"]},
            "discriminating": bool(e["modalities"]["A"]["band"] and any(applies.values())),
        }
    return {
        "family": family,
        "world_seed": world_seed,
        "modalities": list(f["modalities"]),
        "faithful_sigma": f["sigmas"][0],
        "dark_sigma": DARK_SIGMA,
        "sigma_star": sigma_star(
            f["sigmas"],
            [e["modalities"]["A"]["gap_k"] for e in per_sigma],
            [e["modalities"]["A"]["gap_k_rep2"] for e in per_sigma],
        ),
        "sigma_c": sigma_c,
        "PCA_k": _sig(pca.tolist()),
        "per_sigma": per_sigma,
    }


def _sig_dict(d: dict) -> dict:
    """Round the numeric fields of a modality entry (eigenvalues, gaps and precision).

    Parameters
    ----------
    d : dict
        Entry with those keys.

    Returns
    -------
    dict
        New dict with the rounded values.
    """
    keys = ("eigenvalues", "gap_k", "eigenvalues_rep2", "gap_k_rep2", "precision")
    return {k: _sig(d[k]) for k in keys}


def sigma_entry(world_pred: dict, sigma: float) -> dict:
    """Return the ``per_sigma`` entry of a world at a grid sigma.

    Parameters
    ----------
    world_pred : dict
        Output of :func:`world_predictions` (or its parsed JSON).
    sigma : float
        Grid sigma.

    Returns
    -------
    dict
        The entry.
    """
    return next(e for e in world_pred["per_sigma"] if e["sigma"] == sigma)


def frozen_for_cell(world_pred: dict, sigma: float) -> dict:
    """Extract what a cell needs from its world's predictions.

    Parameters
    ----------
    world_pred : dict
        World prediction entry.
    sigma : float
        Cell sigma.

    Returns
    -------
    dict
        ``V_fit`` (modality name to ``V_k(C_m)`` at the cell sigma, every modality), ``PCA_k``
        (principal components of modality A), ``sigma_c`` (of modality A, or ``None``) and
        ``V_cont`` (``V_k(C_A)`` at ``sigma_c``, or ``None``).
    """
    sc = world_pred["sigma_c"]["A"]
    return {
        "V_fit": {
            m: np.array(v["V_k"]) for m, v in sigma_entry(world_pred, sigma)["modalities"].items()
        },
        "PCA_k": np.array(world_pred["PCA_k"]),
        "sigma_c": sc,
        "V_cont": None
        if sc is None
        else np.array(sigma_entry(world_pred, sc)["modalities"]["A"]["V_k"]),
    }


def _whiten_or_none(E: np.ndarray, p: np.ndarray) -> np.ndarray | None:
    """Centre and whiten per-state means, or return ``None`` if they are not finite.

    Parameters
    ----------
    E : numpy.ndarray
        Per-state means ``(n, k)``.
    p : numpy.ndarray
        State probabilities.

    Returns
    -------
    numpy.ndarray or None
        Whitened means, or ``None`` for NaN or infinite input.
    """
    return s2.whiten_states(E, p)[0] if np.isfinite(E).all() else None


def _R(A: np.ndarray | None, B: np.ndarray | None, p: np.ndarray) -> float:
    """Return ``R`` between two whitened embeddings, NaN if either is missing.

    Parameters
    ----------
    A, B : numpy.ndarray or None
        Whitened per-state embeddings.
    p : numpy.ndarray
        State probabilities.

    Returns
    -------
    float
        Procrustes R, or NaN.
    """
    return float("nan") if A is None or B is None else s2.measure_R(A, B, p)


def eval_means(
    params: list[torch.Tensor], i: int, table: torch.Tensor, sigma: float, seed: int
) -> np.ndarray:
    """Per-state mean embedding of one stream over fresh noisy renderings.

    Parameters
    ----------
    params : list of torch.Tensor
        Stacked trained parameters.
    i : int
        Global stream index.
    table : torch.Tensor
        Clean rendering table of the stream, ``(n, d)``.
    sigma : float
        Observation noise.
    seed : int
        Seed of the evaluation generator (never used in training).

    Returns
    -------
    numpy.ndarray
        ``(n, k)`` means over ``EVAL_DRAWS`` renderings per state.
    """
    g = torch.Generator().manual_seed(seed)
    n, d = table.shape
    X = table[None] + sigma * torch.randn(EVAL_DRAWS, n, d, generator=g, dtype=torch.float64)
    with torch.no_grad():
        E = s2.forward([t[i : i + 1] for t in params], X.reshape(1, EVAL_DRAWS * n, d))
    return E[0].reshape(EVAL_DRAWS, n, -1).mean(0).numpy()


def run_cell_2c(
    family: str,
    world_seed: int,
    sigma: float,
    frozen: dict,
    pairs=PAIR_SEEDS,
    steps: int = s2.STEPS,
) -> dict:
    """Train and measure all pairs of one Study 2c cell (all streams trained together).

    Training uses :func:`lantern.study2.train_streams` with the Study 2 recipe (kernel ``same``,
    uniform ``p``, ``Pi = diag p``, MLP encoder). Evaluation follows section 3: two independent
    sets of 1,024 noisy renderings per state per stream; per-state means; the first set gives
    every R, the R between the two sets of one stream is its floor. Choice: a stream with
    non-finite means gets NaN R values (counted in ``nan_pairs``), nothing is excluded. Choice:
    ``R_fit``, ``R_cont`` and ``R_PCA`` compare modality A's whitened means with the frozen ``V_k``
    or ``PCA_k`` as stored (their columns already have identity covariance under uniform
    weights); ``R_fit_B`` does the same for every B stream against its own modality's ``V_k``.

    Parameters
    ----------
    family : {"smooth", "unstructured"}
        World family.
    world_seed : int
        World seed.
    sigma : float
        Observation noise.
    frozen : dict
        Output of :func:`frozen_for_cell`.
    pairs : iterable of int, optional
        Pair seeds (300-319 registered).
    steps : int, optional
        Training steps (5,000 registered).

    Returns
    -------
    dict
        JSON-serializable record.
    """
    torch.set_default_dtype(torch.float64)
    t0 = time.perf_counter()
    spec = cell_spec(family, sigma)
    tables = build_world(family, world_seed)
    p = np.full(N_STATES, 1.0 / N_STATES)
    world = {"p": p, "Pi": np.diag(p), "tables": np.stack(list(tables.values()))}
    ps = list(pairs)
    lay = stream_layout(family, ps)
    names = lay["names"]
    params, trace, _, _ = s2.train_streams(
        spec, world, lay["mod_index"], lay["init"], lay["batch"], steps
    )
    t_train = time.perf_counter() - t0
    tab = torch.from_numpy(world["tables"])
    n_s = len(names)
    E1 = [
        eval_means(params, i, tab[m], sigma, lay["eval1"][i])
        for i, m in enumerate(lay["mod_index"])
    ]
    E2 = [
        eval_means(params, i, tab[m], sigma, lay["eval2"][i])
        for i, m in enumerate(lay["mod_index"])
    ]
    W1 = [_whiten_or_none(e, p) for e in E1]
    W2 = [_whiten_or_none(e, p) for e in E2]
    P = len(ps)
    at = lambda s, name: s * n_s + names.index(name)  # noqa: E731
    floors = {nm: [_R(W1[at(s, nm)], W2[at(s, nm)], p) for s in range(P)] for nm in names}
    Vf, Vc, Vp = frozen["V_fit"], frozen["V_cont"], frozen["PCA_k"]
    others = [nm for nm in names if nm not in ("A", "Ap")]
    rec = {
        "family": family,
        "world_seed": world_seed,
        "sigma": sigma,
        "cell": {k: getattr(spec, k) for k in spec.__dataclass_fields__},
        "cell_id": spec.cell_id,
        "pair_seeds": ps,
        "stream_names": names,
        "stream_table_index": list(FAMILIES[family]["stream_table"]),
        "init_seeds": lay["init"],
        "batch_seeds": lay["batch"],
        "eval_seeds_set1": lay["eval1"],
        "eval_seeds_set2": lay["eval2"],
        "steps": steps,
        "batch": s2.BATCH,
        "lr": s2.LR,
        "lr_schedule": s2.LR_SCHEDULE,
        "eval_draws": EVAL_DRAWS,
        "sigma_c": frozen["sigma_c"],
        "eval_means_layout": "[pair][stream in stream_names order][state][dim]",
        "eval_means_set1": [[E1[at(s, nm)].tolist() for nm in names] for s in range(P)],
        "eval_means_set2": [[E2[at(s, nm)].tolist() for nm in names] for s in range(P)],
        "floor": floors,
        "R_AAprime": [_R(W1[at(s, "A")], W1[at(s, "Ap")], p) for s in range(P)],
        "R_AB": {nm: [_R(W1[at(s, "A")], W1[at(s, nm)], p) for s in range(P)] for nm in others},
        "R_fit": [_R(W1[at(s, "A")], Vf["A"], p) for s in range(P)],
        "R_fit_B": {nm: [_R(W1[at(s, nm)], Vf[nm], p) for s in range(P)] for nm in others},
        "R_PCA": [_R(W1[at(s, "A")], Vp, p) for s in range(P)],
        "R_cont": None if Vc is None else [_R(W1[at(s, "A")], Vc, p) for s in range(P)],
        "nan_streams": int(sum(w is None for w in W1) + sum(w is None for w in W2)),
        "nan_pairs": int(
            sum(
                any(W1[at(s, nm)] is None or W2[at(s, nm)] is None for nm in names)
                for s in range(P)
            )
        ),
        "nonfinite_train_streams": int((~np.isfinite(trace).all(1)).sum()),
        "seconds_train": t_train,
        "seconds_total": time.perf_counter() - t0,
        **s2.device_info("cpu"),
        "dtype": "float64",
    }
    return rec


def _smoke_cells(limit: int) -> list[tuple[int, str, int, float]]:
    """Pick ``limit`` cells spread over the smoke worlds (one per family, 7 sigmas each).

    Parameters
    ----------
    limit : int
        Number of cells.

    Returns
    -------
    list of tuple
        ``(index, family, smoke world seed, sigma)``.
    """
    cells = [
        (1000 + i, fam, f["smoke_world_seed"], sg)
        for i, (fam, f, sg) in enumerate(
            (fam, f, sg) for fam, f in FAMILIES.items() for sg in f["sigmas"]
        )
    ]
    stride = max(len(cells) // limit, 1)
    return cells[::stride][:limit]


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 on success, 2 on a refused or invalid invocation.
    """
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", action="store_true", help=f"registered run; needs {RUN_ENV}=1")
    mode.add_argument("--smoke", action="store_true", help="development smoke run (50 steps)")
    ap.add_argument("--out", type=Path, required=True, help="output directory")
    ap.add_argument("--predictions", type=Path, default=ROOT / "data" / "study2c_predictions.json")
    ap.add_argument("--shard", default="0/1", help="I/N: cells whose global index is I modulo N")
    ap.add_argument("--threads", type=int, default=None, help="torch intra-op threads")
    ap.add_argument("--limit", type=int, default=2, help="smoke: number of cells")
    args = ap.parse_args(argv)
    try:
        shard, n_shards = (int(x) for x in args.shard.split("/"))
    except ValueError:
        sys.stderr.write("refused: --shard must look like I/N\n")
        return 2
    if n_shards < 1 or not 0 <= shard < n_shards:
        sys.stderr.write("refused: --shard needs N >= 1 and 0 <= I < N\n")
        return 2
    if args.run:
        if os.environ.get(RUN_ENV) != "1":
            sys.stderr.write(f"refused: the registered run happens once; set {RUN_ENV}=1\n")
            return 2
        want = registered_predictions_hash(PREREG_PATH)
        if want is None:
            sys.stderr.write("refused: no predictions hash is recorded in section 8\n")
            return 2
        if not args.predictions.is_file():
            sys.stderr.write("refused: predictions file not found\n")
            return 2
        if hashlib.sha256(args.predictions.read_bytes()).hexdigest() != want:
            sys.stderr.write("refused: predictions file differs from the registered SHA-256\n")
            return 2
    elif args.out.resolve().is_relative_to(REGISTERED_OUT.resolve()):
        sys.stderr.write("refused: --smoke must not write to the registered output directory\n")
        return 2
    if args.threads is not None:
        torch.set_num_threads(args.threads)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.run:
        worlds = {
            (w["family"], w["world_seed"]): w
            for w in json.loads(args.predictions.read_text())["worlds"]
        }
        jobs = [(i, *c) for i, c in enumerate(study2c_cells())]
        pairs, steps = PAIR_SEEDS, s2.STEPS
    else:
        jobs = _smoke_cells(args.limit)
        worlds = {}
        pairs, steps = SMOKE_PAIR_SEEDS, SMOKE_STEPS
    for index, family, ws, sigma in jobs:
        if index % n_shards != shard:
            continue
        spec = cell_spec(family, sigma)
        path = args.out / cell_file(ws, spec)
        if path.exists():
            continue  # resume: a cell with a result is never rerun
        if (family, ws) not in worlds:
            if args.run:
                sys.stderr.write(f"refused: no prediction entry for world {ws}\n")
                return 2
            worlds[(family, ws)] = world_predictions(family, ws, SMOKE_MC_DRAWS)
        rec = run_cell_2c(
            family, ws, sigma, frozen_for_cell(worlds[(family, ws)], sigma), pairs, steps
        )
        rec["cell_index"] = index
        rec["smoke"] = bool(args.smoke)
        s2.write_atomic(path, rec)
        print(
            f"{path.stem}: median R(A-A')={np.nanmedian(rec['R_AAprime']):.4f} "
            f"nan_pairs={rec['nan_pairs']} {rec['seconds_total']:.1f}s",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
