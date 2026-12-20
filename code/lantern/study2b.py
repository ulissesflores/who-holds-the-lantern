# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 2b, linear encoders under observation noise: cells, worlds, predictions and runner.

Summary
-------
Implements the separate registration ``data/STUDY2B-PREREGISTRATION.md``. It tests, on worlds
and seeds never used before, whether gradient training of a linear encoder reaches the closed-form
population optimum of the Study 2 objective, by comparing the measured R between modalities (and
between two encoders of one modality) with the R predicted from that optimum.

Purpose
-------
Provide the frozen cell list (156 decision and descriptive cells plus 4 secondary MLP cells), the
worlds (including the new ``twin`` arm), the closed-form predictions, and the runner that trains
three streams per pair (modality A, modality B and a second encoder A') and evaluates them as
Study 2 does.

Inputs
------
Command-line options (see ``--help``). ``--run`` additionally requires the environment variable
``LANTERN_RUN_STUDY2B=1`` and a predictions file whose SHA-256 equals the value recorded in
section 8 of the registration; it is meant to be run exactly once.

Outputs
-------
One JSON file per cell in the output directory (``w<world>_<cell id>.json``): the per-pair R of
A-B and A-A', fixed-set losses of the three streams, convergence flags, timing and versions.

How to run
----------
Development smoke run, never on the registered worlds::

    uv run --project . --python 3.12 --extra dev \
        python -m lantern.study2b --smoke --out /path/to/scratch

Status
------
Registered (Study 2b) when run with ``--run``. ``--smoke`` uses world seeds >= 9000, pair seeds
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
import functools
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

from lantern import study2 as s2

ROOT = Path(__file__).resolve().parents[2]
RUN_ENV = "LANTERN_RUN_STUDY2B"
PREREG_PATH = ROOT / "data" / "STUDY2B-PREREGISTRATION.md"
REGISTERED_OUT = ROOT / "output" / "study2b"
WORLD_SEEDS = (3101, 3102, 3103)
TWIN_SEED_OFFSET = 50_000
PAIR_SEEDS = tuple(range(200, 220))
EVAL_SEED_BASE_2B = 8000
PRED_DRAWS = 200
PRED_SEED_BASE = 9_000_000
INFORMATIVE_MIN_R = 0.01
SMOKE_WORLD_SEED = 9001
SMOKE_PAIR_SEEDS = (900, 901)
SMOKE_STEPS = 50


def _spec(n: int, k: int, kern: str, w: float, arm: str, sigma: float, enc: str = "linear"):
    """Build a Study 2 cell specification.

    Parameters
    ----------
    n, k : int
        Number of states and embedding dimension.
    kern : str
        Kernel name.
    w : float
        Class-kernel weight.
    arm : str
        ``independent``, ``shared`` or ``twin``.
    sigma : float
        Observation noise.
    enc : str, optional
        Encoder, ``linear`` by default.

    Returns
    -------
    lantern.study2.CellSpec
        The cell.
    """
    return s2.CellSpec(n, k, kern, w, arm, enc, sigma)


def world_cells() -> list[s2.CellSpec]:
    """Return the 52 cells of one world, in registered order (section 3).

    Returns
    -------
    list of lantern.study2.CellSpec
        Independent arm (16), shared arm (8), twin arm (8), sigma 0.1 (8), negative control (4),
        descriptive shared class cells (8).
    """
    ns, ks = (45, 90), (4, 8)
    same = [(kern, w) for kern, w in s2.KERNELS if kern != "class"]
    cls = [(kern, w) for kern, w in s2.KERNELS if kern == "class"]
    out = [
        _spec(n, k, kern, w, "independent", 0.5) for kern, w in s2.KERNELS for n in ns for k in ks
    ]
    out += [_spec(n, k, kern, w, "shared", 0.5) for kern, w in same for n in ns for k in ks]
    out += [_spec(45, k, kern, w, "twin", 0.5) for kern, w in s2.KERNELS for k in ks]
    out += [
        _spec(n, k, "same", 0.0, arm, 0.1)
        for arm in ("independent", "shared")
        for n in ns
        for k in ks
    ]
    out += [_spec(n, k, "class", 0.2, "independent", 0.0) for n in ns for k in ks]
    out += [_spec(n, k, kern, w, "shared", 0.5) for kern, w in cls for n in ns for k in ks]
    return out


def study2b_cells() -> list[tuple[int, s2.CellSpec]]:
    """Return the ordered list of ``(world_seed, spec)`` of Study 2b.

    The position in this list is the global cell index: it fixes the evaluation seed
    ``8000 + index`` and the sharding. The first 156 entries are three worlds of 52 cells, the
    last 4 are the secondary MLP cells of section 6 (world 3101).

    Returns
    -------
    list of tuple
        160 entries.
    """
    cells = [(ws, spec) for ws in WORLD_SEEDS for spec in world_cells()]
    cells += [
        (WORLD_SEEDS[0], _spec(45, k, kern, w, "independent", 0.5, "mlp"))
        for kern, w in (("same", 0.0), ("class", 0.2))
        for k in (4, 8)
    ]
    return cells


def cell_role(spec: s2.CellSpec) -> str:
    """Classify a cell as ``primary`` (decision), ``descriptive`` or ``secondary``.

    Parameters
    ----------
    spec : lantern.study2.CellSpec
        The cell.

    Returns
    -------
    str
        ``secondary`` for MLP cells, ``descriptive`` for shared-arm class cells, else ``primary``.
    """
    if spec.encoder != "linear":
        return "secondary"
    if spec.arm == "shared" and spec.kernel == "class":
        return "descriptive"
    return "primary"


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


def stream_layout(pairs) -> tuple[list[int], list[int], list[int]]:
    """Return modality, encoder seeds and batch-and-noise seeds of the 3 streams of each pair.

    Streams are ordered all A, then all B, then all A'. Pair ``s``: A uses ``1000 + 2s`` and
    ``5000 + 2s``, B uses ``1001 + 2s`` and ``5001 + 2s``, A' (second encoder of modality A) uses
    ``2000 + s`` and ``6000 + s``.

    Parameters
    ----------
    pairs : iterable of int
        Pair seeds.

    Returns
    -------
    mod_index, init_seeds, batch_seeds : list of int
        One entry per stream.
    """
    ps = list(pairs)
    P = len(ps)
    mod = [0] * P + [1] * P + [0] * P
    init = [1000 + 2 * s for s in ps] + [1001 + 2 * s for s in ps] + [2000 + s for s in ps]
    batch = [5000 + 2 * s for s in ps] + [5001 + 2 * s for s in ps] + [6000 + s for s in ps]
    return mod, init, batch


def haar_orthogonal(seed: int, dim: int = s2.IN_DIM) -> np.ndarray:
    """Draw a Haar-random orthogonal matrix (QR of a Gaussian matrix with sign correction).

    Parameters
    ----------
    seed : int
        Seed of ``numpy.random.default_rng``.
    dim : int, optional
        Matrix size.

    Returns
    -------
    numpy.ndarray
        Orthogonal ``(dim, dim)`` matrix.
    """
    Q, R = np.linalg.qr(np.random.default_rng(seed).normal(size=(dim, dim)))
    return Q * np.where(np.diag(R) < 0, -1.0, 1.0)


def world_2b(world_seed: int, spec: s2.CellSpec) -> dict:
    """Build the world of a cell for an arbitrary world seed, including the ``twin`` arm.

    The Study 2 world is drawn by ``lantern.study2.build_world`` with the module global
    ``WORLD_SEED`` set to ``world_seed`` for the duration of the call (restored afterwards). The
    ``twin`` arm is the independent arm whose modality B table is replaced by modality A's table
    times a Haar-random orthogonal matrix drawn from ``world_seed + 50000``.

    Parameters
    ----------
    world_seed : int
        World seed.
    spec : lantern.study2.CellSpec
        The cell (arm ``independent``, ``shared`` or ``twin``).

    Returns
    -------
    dict
        As :func:`lantern.study2.build_world`.
    """
    base = replace(spec, arm="independent") if spec.arm == "twin" else spec
    saved = s2.WORLD_SEED
    s2.WORLD_SEED = world_seed
    try:
        world = s2.build_world(base)
    finally:
        s2.WORLD_SEED = saved
    if spec.arm == "twin":
        A = world["tables"][0]
        world["tables"] = np.stack([A, A @ haar_orthogonal(world_seed + TWIN_SEED_OFFSET)])
    return world


@functools.lru_cache(maxsize=1)
def _linear_optimum_fn():
    """Load ``linear_optimum`` from ``scripts/study2_linear_optimum.py`` (the one copy of the math).

    Returns
    -------
    callable
        ``linear_optimum(table, p, Pi, k, sigma) -> (E, loss)``.
    """
    path = ROOT / "scripts" / "study2_linear_optimum.py"
    spec = importlib.util.spec_from_file_location("_study2_linear_optimum", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.linear_optimum


def optimum_details(table: np.ndarray, p: np.ndarray, Pi: np.ndarray, k: int, sigma: float) -> dict:
    """Return the exact linear optimum of one modality with its weights and eigengap.

    Everything comes from ``linear_optimum`` (no second copy of the math). The weights ``W``
    (``k x d``) are recovered by appending to the table one zero row and the ``d`` unit rows with
    zero probability: they leave ``S`` and ``P`` unchanged and their embeddings are
    ``W[:, j] - c`` against ``-c`` for the zero row. The generalized eigengap is
    ``(L_{k+1} - 2 L_k + L_{k-1}) / 2`` from the optimal losses at ``k - 1, k, k + 1``.

    Parameters
    ----------
    table : numpy.ndarray
        Clean renderings ``(n, d)``.
    p, Pi : numpy.ndarray
        State probabilities and pair probabilities.
    k : int
        Embedding dimension.
    sigma : float
        Noise standard deviation.

    Returns
    -------
    dict
        ``E`` (per-state embeddings ``(n, k)``), ``W`` ``(k, d)``, ``loss`` and ``eigengap``.
    """
    lin = _linear_optimum_fn()
    n, d = table.shape
    ext = np.vstack([table, np.zeros((1, d)), np.eye(d)])
    p_ext = np.concatenate([p, np.zeros(1 + d)])
    Pi_ext = np.zeros((n + 1 + d, n + 1 + d))
    Pi_ext[:n, :n] = Pi
    E_ext, loss = lin(ext, p_ext, Pi_ext, k, sigma)
    W = (E_ext[n + 1 :] - E_ext[n]).T
    loss_lo = lin(table, p, Pi, k - 1, sigma)[1]
    loss_hi = lin(table, p, Pi, k + 1, sigma)[1]
    return {
        "E": E_ext[:n],
        "W": W,
        "loss": float(loss),
        "eigengap": float((loss_hi - 2.0 * loss + loss_lo) / 2.0),
    }


def _sig(x: float) -> float:
    """Round to 12 decimals so the predictions file does not depend on the last bits.

    Parameters
    ----------
    x : float
        Value.

    Returns
    -------
    float
        Rounded value.
    """
    return round(float(x), 12) + 0.0  # + 0.0 turns -0.0 into 0.0


def predict_cell(world_seed: int, spec: s2.CellSpec, index: int, draws: int = PRED_DRAWS) -> dict:
    """Return the frozen prediction entry of one cell (section 4).

    For a linear encoder: optimum loss and generalized eigengap of each modality, ``R_pop`` of
    the exact optimum (infinite draws), and ``R_pred`` = median over ``draws`` simulated
    evaluations (generator ``default_rng(9_000_000 + index)``) of the measured estimator: per-state
    embeddings ``(T + sigma * noise) @ W.T`` of modality A, modality B and a second modality-A
    encoder A' with independent noise, whitened under ``p``. Choice: the mean of 64 iid
    ``N(0, I)`` noise vectors per state is drawn directly as ``N(0, I / 64)``, which has the same
    law and is 64 times cheaper. MLP cells get null predictions.

    Parameters
    ----------
    world_seed : int
        World seed.
    spec : lantern.study2.CellSpec
        The cell.
    index : int
        Global cell index.
    draws : int, optional
        Number of simulated evaluations (200 registered).

    Returns
    -------
    dict
        JSON-serializable entry.
    """
    entry = {
        "world_seed": world_seed,
        "cell_id": spec.cell_id,
        "index": index,
        "role": cell_role(spec),
        "encoder": spec.encoder,
        "n": spec.n,
        "k": spec.k,
        "kernel": spec.kernel,
        "w": spec.w,
        "arm": spec.arm,
        "sigma": spec.sigma,
    }
    keys = (
        "loss_opt_A",
        "loss_opt_B",
        "eigengap_A",
        "eigengap_B",
        "R_pop_AB",
        "R_pop_AAprime",
        "R_pred_AB",
        "R_pred_AAprime",
    )
    if spec.encoder != "linear":
        return {**entry, **dict.fromkeys(keys)}
    world = world_2b(world_seed, spec)
    p, Pi, tables = world["p"], world["Pi"], world["tables"]
    opt = [optimum_details(tables[m], p, Pi, spec.k, spec.sigma) for m in range(2)]
    A, _ = s2.whiten_states(opt[0]["E"], p)
    B, _ = s2.whiten_states(opt[1]["E"], p)
    rng = np.random.default_rng(PRED_SEED_BASE + index)
    scale = spec.sigma / np.sqrt(s2.EVAL_DRAWS)
    r_ab, r_aa = [], []
    for _ in range(draws):
        emb = []
        for m in (0, 1, 0):  # streams A, B, A'
            noise = scale * rng.standard_normal(tables[m].shape)
            emb.append(s2.whiten_states((tables[m] + noise) @ opt[m]["W"].T, p)[0])
        r_ab.append(s2.measure_R(emb[0], emb[1], p))
        r_aa.append(s2.measure_R(emb[0], emb[2], p))
    vals = {
        "loss_opt_A": opt[0]["loss"],
        "loss_opt_B": opt[1]["loss"],
        "eigengap_A": opt[0]["eigengap"],
        "eigengap_B": opt[1]["eigengap"],
        "R_pop_AB": s2.measure_R(A, B, p),
        "R_pop_AAprime": s2.measure_R(A, A, p),
        "R_pred_AB": float(np.median(r_ab)),
        "R_pred_AAprime": float(np.median(r_aa)),
    }
    return {**entry, **{key: _sig(v) for key, v in vals.items()}}


def registered_predictions_hash(prereg: Path | None = None) -> str | None:
    """Parse the predictions SHA-256 recorded in section 8 of the registration.

    Parameters
    ----------
    prereg : pathlib.Path, optional
        Registration document (default :data:`PREREG_PATH`).

    Returns
    -------
    str or None
        The 64-hex-digit value, or ``None`` if the line is missing or still a placeholder.
    """
    text = (prereg or PREREG_PATH).read_text()
    m = re.search(r"Predictions:.*SHA-256 `([^`]*)`", text)
    value = m.group(1).strip() if m else ""
    return value if re.fullmatch(r"[0-9a-f]{64}", value) else None


def plateau_flags(l_prev: np.ndarray, l_end: np.ndarray) -> np.ndarray:
    """Amendment 2.3 plateau test per stream on two fixed-set losses 1,000 steps apart.

    Parameters
    ----------
    l_prev, l_end : numpy.ndarray
        Fixed-set losses at ``steps - window`` and ``steps``.

    Returns
    -------
    numpy.ndarray
        ``|L_end - L_prev| <= max(1e-3, 0.02 L_end)`` and both finite.
    """
    ok = np.abs(l_end - l_prev) <= np.maximum(1e-3, 0.02 * l_end)
    return ok & np.isfinite(l_prev) & np.isfinite(l_end)


def run_cell_2b(
    world_seed: int,
    spec: s2.CellSpec,
    index: int,
    predictions_entry: dict | None,
    pairs=PAIR_SEEDS,
    steps: int = s2.STEPS,
    device: str = "cpu",
) -> dict:
    """Train and measure all pairs of one Study 2b cell (three streams per pair).

    Training uses ``lantern.study2.train_streams`` with the Study 2 recipe. Evaluation follows
    ``lantern.study2.run_cell``: 64 noisy renderings per state with each stream's generator
    continued after training (a single clean rendering when sigma is 0), primary R from
    ``lantern.study2.measure_pair``. Convergence (section 5): the fixed-set loss at the last step
    is within ``max(5% of the predicted optimum loss, 0.01)`` of it and nothing is NaN; streams A
    and A' compare with modality A's optimum. The Amendment 2.3 plateau flag compares the
    fixed-set losses at ``steps - 1000`` and ``steps`` (``steps // 2`` apart when ``steps`` is
    below 2,000, smoke runs only). Choice: the fixed set is drawn by
    ``lantern.study2.make_eval_set`` with ``cell_index = 1000 + index``, so its seed is
    ``8000 + index``; stream A' uses modality A's set. Without a predictions entry (or for MLP
    cells) convergence is reported as not assessed.

    Parameters
    ----------
    world_seed : int
        World seed.
    spec : lantern.study2.CellSpec
        The cell.
    index : int
        Global cell index (evaluation seed ``8000 + index``).
    predictions_entry : dict or None
        Entry of the predictions file for this cell.
    pairs : iterable of int, optional
        Pair seeds (200-219 registered).
    steps : int, optional
        Training steps (5,000 registered).
    device : str, optional
        ``cpu`` or ``cuda`` (float64).

    Returns
    -------
    dict
        JSON-serializable record.
    """
    torch.set_default_dtype(torch.float64)
    t0 = time.perf_counter()
    world = world_2b(world_seed, spec)
    ps = list(pairs)
    P = len(ps)
    mod_index, init_seeds, batch_seeds = stream_layout(ps)
    window = 1000 if steps >= 2000 and steps % 1000 == 0 else max(steps // 2, 1)
    if steps % window:
        raise ValueError("steps must be a multiple of the plateau window")
    eval_set = s2.make_eval_set(spec, world, EVAL_SEED_BASE_2B - s2.EVAL_SEED_BASE + index, device)
    marks = {steps - window, steps}

    def hook(step, params):
        """Record the fixed-set losses of every stream at the two marks."""
        if step not in marks:
            return {}
        return {
            "fixed_set_loss": s2.fixed_set_losses(params, world, spec, mod_index, eval_set, device)
        }

    params, trace, gens, log = s2.train_streams(
        spec,
        world,
        mod_index,
        init_seeds,
        batch_seeds,
        steps,
        s2.BATCH,
        window,
        hook,
        s2.LR,
        s2.LR_SCHEDULE,
        device,
    )
    t_train = time.perf_counter() - t0
    by_step = {st: np.array(v["fixed_set_loss"]) for st, v in log if v}
    l_prev, l_end = by_step[steps - window], by_step[steps]
    p = world["p"]
    tab = torch.from_numpy(world["tables"]).to(device)
    embeds = []
    with torch.no_grad():
        for i in range(3 * P):
            sl = [t[i : i + 1] for t in params]
            clean = tab[mod_index[i]][None]
            if spec.sigma == 0.0:
                E = forward_np(sl, clean)[None]
            else:
                noise = torch.randn(
                    s2.EVAL_DRAWS,
                    spec.n,
                    s2.IN_DIM,
                    generator=gens[i],
                    dtype=torch.float64,
                    device=device,
                )
                X = (clean + spec.sigma * noise).reshape(1, s2.EVAL_DRAWS * spec.n, s2.IN_DIM)
                E = s2.forward(sl, X)[0].reshape(s2.EVAL_DRAWS, spec.n, spec.k).cpu().numpy()
            embeds.append(E)
    ab = [s2.measure_pair(embeds[s], embeds[P + s], p) for s in range(P)]
    aa = [s2.measure_pair(embeds[s], embeds[2 * P + s], p) for s in range(P)]
    finite = np.isfinite(trace).all(1) & np.isfinite(l_prev) & np.isfinite(l_end)
    assessed = predictions_entry is not None and predictions_entry.get("loss_opt_A") is not None
    conv = None
    pair_conv = None
    if assessed:
        opt = np.repeat([predictions_entry["loss_opt_A"], predictions_entry["loss_opt_B"]], P)
        opt = np.concatenate([opt, np.full(P, predictions_entry["loss_opt_A"])])
        conv = (np.abs(l_end - opt) <= np.maximum(0.05 * opt, 0.01)) & finite
        pair_conv = (conv[:P] & conv[P : 2 * P] & conv[2 * P :]).tolist()
    plateau = plateau_flags(l_prev, l_end)
    R_ab = [m["R_primary"] for m in ab]
    R_aa = [m["R_primary"] for m in aa]
    return {
        "world_seed": world_seed,
        "cell": {k: getattr(spec, k) for k in spec.__dataclass_fields__},
        "cell_id": spec.cell_id,
        "cell_index": index,
        "role": cell_role(spec),
        "eval_seed": EVAL_SEED_BASE_2B + index,
        "pair_seeds": ps,
        "stream_order": "A, B, A-prime (each in pair order)",
        "init_seeds": init_seeds,
        "batch_seeds": batch_seeds,
        "steps": steps,
        "batch": s2.BATCH,
        "lr": s2.LR,
        "lr_schedule": s2.LR_SCHEDULE,
        "plateau_window": window,
        "prediction": predictions_entry,
        "convergence_criterion": "fixed_set_within_max(5%_of_optimum,0.01)"
        if assessed
        else "not_assessed",
        "R_AB": R_ab,
        "R_AAprime": R_aa,
        "R_literal_AB": [m["R_literal"] for m in ab],
        "R_literal_AAprime": [m["R_literal"] for m in aa],
        "rank_A": [m["rank_A"] for m in ab],
        "rank_B": [m["rank_B"] for m in ab],
        "rank_Aprime": [m["rank_B"] for m in aa],
        "fixed_set_loss_prev": {
            "A": l_prev[:P].tolist(),
            "B": l_prev[P : 2 * P].tolist(),
            "Aprime": l_prev[2 * P :].tolist(),
        },
        "fixed_set_loss_end": {
            "A": l_end[:P].tolist(),
            "B": l_end[P : 2 * P].tolist(),
            "Aprime": l_end[2 * P :].tolist(),
        },
        "stream_converged": None
        if conv is None
        else {
            "A": conv[:P].tolist(),
            "B": conv[P : 2 * P].tolist(),
            "Aprime": conv[2 * P :].tolist(),
        },
        "pair_converged": pair_conv,
        "stream_plateau": {
            "A": plateau[:P].tolist(),
            "B": plateau[P : 2 * P].tolist(),
            "Aprime": plateau[2 * P :].tolist(),
        },
        "pair_plateau": (plateau[:P] & plateau[P : 2 * P] & plateau[2 * P :]).tolist(),
        "any_nan": bool(not np.isfinite(R_ab + R_aa).all() or not finite.all()),
        "rendering_tables": s2.table_diagnostics(world),
        "seconds_train": t_train,
        "seconds_total": time.perf_counter() - t0,
        **s2.device_info(device),
        "dtype": "float64",
    }


def forward_np(params: list[torch.Tensor], X: torch.Tensor) -> np.ndarray:
    """Embed clean inputs with one stream and return a ``(n, k)`` array.

    Parameters
    ----------
    params : list of torch.Tensor
        Parameters of one stream (leading axis of size 1).
    X : torch.Tensor
        Clean inputs ``(1, n, d)``.

    Returns
    -------
    numpy.ndarray
        Embeddings ``(n, k)``.
    """
    return s2.forward(params, X)[0].cpu().numpy()


def _smoke_cells(limit: int) -> list[tuple[int, int, s2.CellSpec]]:
    """Pick ``limit`` cells spread over the registered list, moved to the smoke world.

    Parameters
    ----------
    limit : int
        Number of cells.

    Returns
    -------
    list of tuple
        ``(index, smoke_world_seed, spec)`` with index ``>= 1000`` (evaluation seed ``>= 9000``).
    """
    cells = study2b_cells()
    stride = max(len(cells) // limit, 1)
    return [(1000 + i, SMOKE_WORLD_SEED, cells[i][1]) for i in range(0, len(cells), stride)][:limit]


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
    ap.add_argument("--predictions", type=Path, default=ROOT / "data" / "study2b_predictions.json")
    ap.add_argument("--shard", default="0/1", help="I/N: cells whose global index is I modulo N")
    ap.add_argument("--threads", type=int, default=None, help="torch intra-op threads")
    ap.add_argument("--limit", type=int, default=3, help="smoke: number of cells")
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
        want = registered_predictions_hash()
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
        preds = {
            (e["world_seed"], e["cell_id"]): e
            for e in json.loads(args.predictions.read_text())["cells"]
        }
        jobs = [(i, ws, spec) for i, (ws, spec) in enumerate(study2b_cells())]
        pairs, steps = PAIR_SEEDS, s2.STEPS
    else:
        jobs = _smoke_cells(args.limit)
        preds = {(ws, spec.cell_id): predict_cell(ws, spec, i) for i, ws, spec in jobs}
        pairs, steps = SMOKE_PAIR_SEEDS, SMOKE_STEPS
    for index, ws, spec in jobs:
        if index % n_shards != shard:
            continue
        path = args.out / cell_file(ws, spec)
        if path.exists():
            continue  # resume: a cell with a result is never rerun
        entry = preds.get((ws, spec.cell_id))
        if entry is None:
            sys.stderr.write(f"refused: no prediction entry for {path.name}\n")
            return 2
        rec = run_cell_2b(ws, spec, index, entry, pairs, steps)
        rec["smoke"] = bool(args.smoke)
        s2.write_atomic(path, rec)
        R = np.array(rec["R_AB"])
        conv = rec["pair_converged"]
        print(
            f"{path.stem}: median R(A-B)={np.median(R):.4f} "
            f"converged={'n/a' if conv is None else sum(conv)}/{len(pairs)} "
            f"{rec['seconds_total']:.1f}s",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
