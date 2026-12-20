# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 2, which minimizer gradient training picks.

Summary
-------
Trains pairs of encoders (one per modality) with a hard-whitened mean-squared-distance
objective on positive pairs drawn from a finite world, then measures how far apart the two
learned embeddings are after the best rotation (the quantity R).

Purpose
-------
Test thesis (a) of the pre-registration: with same-state positives the minimizer is not unique
for ``k < |Z| - 1``, so gradient training need not make two modalities agree. Implements
``data/PREREGISTRATION.md`` (Study 2) as clarified by Amendment 1.

Inputs
------
Command-line options (see ``--help``). ``--grid`` additionally requires the environment variable
``LANTERN_RUN_REGISTERED_GRID=1`` and is meant to be run exactly once.

Outputs
-------
One JSON file per cell in the output directory: the 20 R values (primary state-level and
secondary literal), final losses, convergence flags, the analytic minimum, and timing.

How to run
----------
Development runs, never on the registered grid::

    uv run --project . --python 3.12 --extra dev \
        python -m lantern.study2 --off-grid --out output/study2-offgrid

Status
------
Registered (Study 2) when run with ``--grid``; ``--off-grid`` runs (|Z| = 12, pair seeds >= 100)
are development smoke runs and carry no registered result.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
Design decisions that the frozen text leaves open are marked ``Choice:`` in docstrings and
listed in the study report. Seeds follow Amendment 1.7; whitening follows Amendment 1.6.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import torch

from lantern import theory as th

GRID_ENV = "LANTERN_RUN_REGISTERED_GRID"
IN_DIM = 128
BATCH = 1024
STEPS = 5000
LR = 1e-2  # Amendment 2.2
LR_SCHEDULE = "cosine"  # Amendment 2.2: cosine decay to zero over STEPS
PAIRS = 20
EVAL_PAIRS = 16_384  # Amendment 2.3
EVAL_SEED_BASE = 7000  # Amendment 2.3
EVAL_DRAWS = 64
WORLD_SEED = 2026
RIDGE = 1e-6
KERNELS = (("same", 0.0), ("dirichlet", 0.0), ("class", 0.2), ("class", 0.5))
ARMS = ("independent", "shared")
ENCODERS = ("linear", "mlp")
SIGMAS = (0.0, 0.1, 0.5)


@dataclass(frozen=True)
class CellSpec:
    """One cell of the design.

    Attributes
    ----------
    n : int
        Number of world states ``|Z|``.
    k : int
        Embedding dimension.
    kernel : str
        ``same`` (pi = diag p, uniform p), ``dirichlet`` (same-state, p ~ Dirichlet(1)) or
        ``class`` (class kernel).
    w : float
        Class-kernel mixing weight (0 for the same-state kernels).
    arm : str
        ``independent`` or ``shared`` (shared-geometry) rendering.
    encoder : str
        ``linear`` or ``mlp``.
    sigma : float
        Noise standard deviation per input coordinate.
    """

    n: int
    k: int
    kernel: str
    w: float
    arm: str
    encoder: str
    sigma: float

    @property
    def cell_id(self) -> str:
        """Return a file-name-safe identifier of the cell."""
        kern = self.kernel if self.kernel != "class" else f"class{self.w}"
        return f"n{self.n}_k{self.k}_{kern}_{self.arm}_{self.encoder}_s{self.sigma}"


def class_count(n: int, k: int) -> int:
    """Return the number of classes ``C`` of the class kernel for a cell.

    ``C = k + 1`` when ``k < n - 1``. For ``k = n - 1`` the frozen text fixes ``C = 5``; for
    sizes not divisible by 5 (the off-grid ``|Z| = 12``) Choice: ``C = 4``.

    Parameters
    ----------
    n : int
        Number of states.
    k : int
        Embedding dimension.

    Returns
    -------
    int
        Number of equal-size classes (always a divisor of ``n``).
    """
    if k < n - 1:
        C = k + 1
    else:
        C = 5 if n % 5 == 0 else 4
    if n % C:
        raise ValueError(f"|Z|={n} is not divisible by C={C}")
    return C


def build_pi(spec: CellSpec, p_dirichlet: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Build the marginal and the positive-pair matrix of a cell.

    Parameters
    ----------
    spec : CellSpec
        The cell.
    p_dirichlet : numpy.ndarray
        The seeded Dirichlet(1) marginal used by the ``dirichlet`` kernel.

    Returns
    -------
    p : numpy.ndarray
        Marginal over states.
    Pi : numpy.ndarray
        Symmetric pair probabilities with both marginals equal to ``p``.
    """
    n = spec.n
    if spec.kernel == "dirichlet":
        p = p_dirichlet
    else:
        p = np.full(n, 1.0 / n)
    if spec.kernel in ("same", "dirichlet"):
        return p, np.diag(p)
    C = class_count(n, spec.k)
    n_c = n // C
    cls = np.arange(n) // n_c
    same_class = (cls[:, None] == cls[None, :]).astype(float)
    return p, p[:, None] * ((1 - spec.w) * np.eye(n) + spec.w * same_class / n_c)


def build_world(spec: CellSpec) -> dict:
    """Draw the world quantities of a cell with seed 2026 (Amendment 1.7).

    Choice: every quantity is drawn in a fixed order (Dirichlet marginal, ``u``, ``R_A``,
    ``R_B``, then ``omega_A, b_A, omega_B, b_B``) whatever the arm or kernel, so cells differing
    only in arm or kernel share the unused draws.

    Parameters
    ----------
    spec : CellSpec
        The cell.

    Returns
    -------
    dict
        ``p``, ``Pi``, ``tables`` (clean renderings, shape ``(2, n, 128)``), ``mu`` (centred
        eigenvalues) and ``analytic_min``.
    """
    rng = np.random.default_rng(WORLD_SEED)
    n = spec.n
    p_dir = rng.dirichlet(np.ones(n))
    u = rng.uniform(size=(n, 2))
    R = [rng.normal(size=(IN_DIM, n)) for _ in range(2)]
    fourier = []
    for _ in range(2):
        omega = rng.normal(scale=3.0, size=(IN_DIM, 2))
        b = rng.uniform(0.0, 2 * np.pi, size=IN_DIM)
        fourier.append((omega, b))
    if spec.arm == "independent":
        tables = np.stack([R[m].T for m in range(2)])
    else:
        tables = np.stack([np.sqrt(2.0) * np.cos(u @ om.T + b) for om, b in fourier])
    p, Pi = build_pi(spec, p_dir)
    _, mu, _ = th.centred_eigensystem(Pi)
    return {
        "p": p,
        "Pi": Pi,
        "tables": tables,
        "mu": mu,
        "analytic_min": th.optimal_value(mu, spec.k),
    }


def whiten_joint(Y: torch.Tensor) -> torch.Tensor:
    """Whiten batched embeddings by Cholesky of the batch covariance plus ``1e-6 I``.

    One matrix per leading index is estimated from all rows of ``Y`` (both views) and applied to
    every row (Amendment 1.6). Gradients flow through the mean and the covariance.

    Parameters
    ----------
    Y : torch.Tensor
        Embeddings of shape ``(S, N, k)``.

    Returns
    -------
    torch.Tensor
        ``(Y - mean) L^{-T}`` with ``L L^T = cov + 1e-6 I``; covariance is the identity up to the
        ridge.
    """
    N, k = Y.shape[1], Y.shape[2]
    Yc = Y - Y.mean(dim=1, keepdim=True)
    cov = Yc.transpose(1, 2) @ Yc / N + RIDGE * torch.eye(k, dtype=Y.dtype, device=Y.device)
    L, info = torch.linalg.cholesky_ex(cov)
    L = torch.where(
        info.view(-1, 1, 1) > 0, torch.full_like(L, float("nan")), L
    )  # failed -> NaN run
    return torch.linalg.solve_triangular(L, Yc.transpose(1, 2), upper=False).transpose(1, 2)


def init_params(encoder: str, k: int, seeds: list[int], device: str = "cpu") -> list[torch.Tensor]:
    """Create stacked encoder parameters, one default-initialized network per seed.

    Parameters
    ----------
    encoder : {"linear", "mlp"}
        ``Linear(128, k)`` or ``Linear(128, 128)-ReLU-Linear(128, k)``.
    k : int
        Embedding dimension.
    seeds : list of int
        One encoder seed per stream; the network is built with ``torch.manual_seed(seed)`` and
        PyTorch's default layer initialization (always drawn on the CPU, so the initial weights are
        identical on every device).
    device : str, optional
        Device the parameters are moved to.

    Returns
    -------
    list of torch.Tensor
        Leaf tensors requiring gradients: weights ``(S, out, in)`` and biases ``(S, out)``
        for each layer.
    """
    stacks: list[list[torch.Tensor]] = []
    for s in seeds:
        torch.manual_seed(s)
        if encoder == "linear":
            net = torch.nn.Sequential(torch.nn.Linear(IN_DIM, k))
        else:
            net = torch.nn.Sequential(
                torch.nn.Linear(IN_DIM, IN_DIM), torch.nn.ReLU(), torch.nn.Linear(IN_DIM, k)
            )
        stacks.append([t.detach().clone() for t in net.parameters()])
    return [torch.stack(ts).to(device).requires_grad_(True) for ts in zip(*stacks, strict=True)]


def forward(params: list[torch.Tensor], X: torch.Tensor) -> torch.Tensor:
    """Apply the stacked encoders to batched inputs.

    Parameters
    ----------
    params : list of torch.Tensor
        Output of :func:`init_params` (or a slice of it along the first axis).
    X : torch.Tensor
        Inputs of shape ``(S, N, 128)``.

    Returns
    -------
    torch.Tensor
        Embeddings of shape ``(S, N, k)``.
    """
    h = X @ params[0].transpose(1, 2) + params[1].unsqueeze(1)
    if len(params) == 4:
        h = torch.relu(h) @ params[2].transpose(1, 2) + params[3].unsqueeze(1)
    return h


def whitening_matrix(C: np.ndarray) -> tuple[np.ndarray, int]:
    """Return a symmetric pseudo-inverse square root of a covariance matrix.

    Parameters
    ----------
    C : numpy.ndarray
        Symmetric positive semi-definite matrix ``(k, k)``.

    Returns
    -------
    T : numpy.ndarray
        ``C^{+1/2}``; eigenvalues below ``1e-10`` times the largest are dropped.
    rank : int
        Number of retained eigenvalues.
    """
    lam, U = np.linalg.eigh(C)
    keep = lam > 1e-10 * max(lam.max(), 1e-300)
    inv = np.where(keep, 1.0 / np.sqrt(np.where(keep, lam, 1.0)), 0.0)
    return (U * inv) @ U.T, int(keep.sum())


def whiten_states(E: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, int]:
    """Centre and whiten per-state embeddings under ``w`` (rank-safe).

    Parameters
    ----------
    E : numpy.ndarray
        Per-state embeddings ``(n, k)``.
    w : numpy.ndarray
        State probabilities ``(n,)``.

    Returns
    -------
    numpy.ndarray
        Whitened embeddings (zero weighted mean, identity weighted covariance on their span).
    int
        Rank of the weighted covariance.
    """
    Ec = E - w @ E
    T, rank = whitening_matrix((Ec * w[:, None]).T @ Ec)
    return Ec @ T, rank


def measure_R(A: np.ndarray, B: np.ndarray, w: np.ndarray) -> float:
    """Return ``R = min_Q E_w ||Q A - B||^2 / (2k)`` by orthogonal Procrustes (SVD).

    Parameters
    ----------
    A, B : numpy.ndarray
        Embeddings of the states, shape ``(n, k)``.
    w : numpy.ndarray
        State probabilities ``(n,)``.

    Returns
    -------
    float
        0 for identical embeddings up to rotation; at most 1 for whitened embeddings.
    """
    return th.procrustes_min_sqerr(A, B, w) / (2.0 * A.shape[1])


def measure_pair(EA: np.ndarray, EB: np.ndarray, p: np.ndarray) -> dict:
    """Compute the primary and secondary R of one pair (Amendment 1.5).

    Primary: per-state means over the noisy renderings, centred and whitened under ``p`` over
    states. Secondary (never used for a decision): whiten over all observations, then take
    per-state means without re-whitening. Choice: observations are weighted ``p(z) / draws``
    (the observation law under ``p``); this equals uniform weights when ``p`` is uniform.

    Parameters
    ----------
    EA, EB : numpy.ndarray
        Embeddings of every rendering, shape ``(draws, n, k)``.
    p : numpy.ndarray
        State probabilities.

    Returns
    -------
    dict
        ``R_primary``, ``R_literal``, and the ranks of the two whitened state-mean covariances.
    """
    k = EA.shape[2]
    A, ra = whiten_states(EA.mean(axis=0), p)
    B, rb = whiten_states(EB.mean(axis=0), p)
    lit = []
    for E in (EA, EB):
        draws = E.shape[0]
        m = np.einsum("z,dzk->k", p, E) / draws
        Ec = E - m
        C = np.einsum("z,dzk,dzl->kl", p, Ec, Ec) / draws
        T, _ = whitening_matrix(C)
        lit.append((E.mean(axis=0) - m) @ T)
    return {
        "R_primary": measure_R(A, B, p),
        "R_literal": measure_R(lit[0], lit[1], p),
        "rank_A": ra,
        "rank_B": rb,
        "k": k,
    }


def train_streams(
    spec: CellSpec,
    world: dict,
    mod_index: list[int],
    init_seeds: list[int],
    batch_seeds: list[int],
    steps: int,
    batch: int = BATCH,
    log_every: int | None = None,
    log_fn=None,
    lr: float = LR,
    lr_schedule: str = LR_SCHEDULE,
    device: str = "cpu",
) -> tuple[list[torch.Tensor], np.ndarray, list[torch.Generator], list]:
    """Train independent encoders in parallel (one stream per encoder).

    Each stream has its own initialization, its own positive-pair batches and its own noise.
    Streams are coupled only through the summed loss, whose gradient separates per stream, and
    Adam is element-wise, so this equals training each encoder alone.

    Parameters
    ----------
    spec : CellSpec
        The cell.
    world : dict
        Output of :func:`build_world`.
    mod_index : list of int
        Modality (0 = A, 1 = B) of each stream.
    init_seeds, batch_seeds : list of int
        Encoder seed and batch-and-noise seed of each stream.
    steps : int
        Number of Adam steps.
    batch : int, optional
        Positive pairs per step.
    log_every : int, optional
        If given together with ``log_fn``, call ``log_fn(step, params)`` after every
        ``log_every``-th step (diagnostics only; the default records nothing and changes nothing).
    log_fn : callable, optional
        Diagnostic hook; its return values are collected in ``log``.
    lr : float, optional
        Adam learning rate (1e-2 registered, Amendment 2.2).
    lr_schedule : {"constant", "cosine"}, optional
        ``cosine`` (registered) decays the rate to zero over ``steps``; ``constant`` is for
        diagnostics.
    device : str, optional
        ``cpu`` or ``cuda``; every tensor and generator lives there, in float64.

    Returns
    -------
    params : list of torch.Tensor
        Trained stacked parameters.
    trace : numpy.ndarray
        Per-step batch loss, shape ``(S, steps)``.
    gens : list of torch.Generator
        Generators after training (reused for the evaluation noise).
    log : list
        ``(step, log_fn(step, params))`` pairs; empty unless logging was requested.
    """
    n, k, sigma = spec.n, spec.k, spec.sigma
    S = len(init_seeds)
    params = init_params(spec.encoder, k, init_seeds, device)
    gens = [torch.Generator(device=device).manual_seed(s) for s in batch_seeds]
    tab = torch.from_numpy(world["tables"]).to(device)[torch.tensor(mod_index, device=device)]
    probs = torch.from_numpy(world["Pi"].reshape(-1)).to(device)
    opt = torch.optim.Adam(params, lr=lr)
    sched = None
    if lr_schedule == "cosine":
        sched = torch.optim.lr_scheduler.LambdaLR(
            opt, lambda t: 0.5 * (1.0 + math.cos(math.pi * min(t, steps) / steps))
        )
    elif lr_schedule != "constant":
        raise ValueError(f"unknown lr_schedule {lr_schedule!r}")
    rows = torch.arange(S, device=device)[:, None]
    trace = torch.empty(S, steps, dtype=torch.float64, device=device)
    log: list = []
    for t in range(steps):
        idx = torch.stack([torch.multinomial(probs, batch, True, generator=g) for g in gens])
        z1, z2 = idx // n, idx % n
        if sigma == 0.0:  # clean inputs take n values: embed the table, then gather (exact)
            H = forward(params, tab)
            a = H[rows, z1]
            b = H[rows, z2]
        else:
            noise = torch.stack(
                [
                    torch.randn(2, batch, IN_DIM, generator=g, dtype=torch.float64, device=device)
                    for g in gens
                ]
            )
            x = torch.cat(
                [tab[rows, z1] + sigma * noise[:, 0], tab[rows, z2] + sigma * noise[:, 1]], 1
            )
            H = forward(params, x)
            a, b = H[:, :batch], H[:, batch:]
        Z = whiten_joint(torch.cat([a, b], 1))
        loss = ((Z[:, :batch] - Z[:, batch:]) ** 2).sum(-1).mean(1)
        opt.zero_grad()
        loss.sum().backward()
        opt.step()
        if sched is not None:
            sched.step()
        trace[:, t] = loss.detach()
        if log_every and log_fn is not None and (t + 1) % log_every == 0:
            log.append((t + 1, log_fn(t + 1, params)))
    return params, trace.cpu().numpy(), gens, log


def population_loss(E: np.ndarray, p: np.ndarray, Pi: np.ndarray) -> float:
    """Exact objective of Proposition 1 for per-state embeddings whitened under ``p``.

    Choice: the loss used for the sigma = 0 convergence test is this population value, because
    the loss of a single sampled batch has sampling noise far above the 1e-3 tolerance.

    Parameters
    ----------
    E : numpy.ndarray
        Per-state embeddings ``(n, k)``.
    p : numpy.ndarray
        State probabilities.
    Pi : numpy.ndarray
        Pair probabilities.

    Returns
    -------
    float
        ``E_{(z,z')~pi} ||h(z) - h(z')||^2`` with ``h`` the centred whitened embedding.
    """
    h, _ = whiten_states(E, p)
    return th.objective(h, Pi)


def make_eval_set(spec: CellSpec, world: dict, cell_index: int, device: str = "cpu") -> list:
    """Draw the fixed evaluation set of Amendment 2.3 (once per cell).

    For each modality (A, then B, from one generator seeded ``7000 + cell_index``) the set holds
    16,384 positive pairs drawn from the pair law and the noise of both views. The same set is
    used for all 20 pairs of the cell.

    Choice: one generator seeded ``7000 + cell index`` supplies modality A's pairs and noise
    first and modality B's second; ``cell_index`` is the position in the list of cells run
    (``grid_cells()`` for the registered grid).

    Parameters
    ----------
    spec : CellSpec
        The cell.
    world : dict
        Output of :func:`build_world`.
    cell_index : int
        Position of the cell in the run's cell list.
    device : str, optional
        Device of the returned tensors.

    Returns
    -------
    list
        Two ``(z1, z2, noise)`` triples (modality A, B); ``noise`` has shape
        ``(2, 16384, 128)``.
    """
    g = torch.Generator(device=device).manual_seed(EVAL_SEED_BASE + cell_index)
    probs = torch.from_numpy(world["Pi"].reshape(-1)).to(device)
    sets = []
    for _ in range(2):
        idx = torch.multinomial(probs, EVAL_PAIRS, True, generator=g)
        noise = torch.randn(2, EVAL_PAIRS, IN_DIM, generator=g, dtype=torch.float64, device=device)
        sets.append((idx // spec.n, idx % spec.n, noise))
    return sets


def fixed_set_losses(
    params: list[torch.Tensor],
    world: dict,
    spec: CellSpec,
    mod_index: list[int],
    eval_set: list,
    device: str = "cpu",
) -> list[float]:
    """Loss of every stream on the fixed evaluation set, whitened jointly as in training.

    Parameters
    ----------
    params : list of torch.Tensor
        Stacked encoder parameters.
    world : dict
        Output of :func:`build_world`.
    spec : CellSpec
        The cell (``sigma > 0``).
    mod_index : list of int
        Modality of each stream.
    eval_set : list
        Output of :func:`make_eval_set`.
    device : str, optional
        Device of the tensors.

    Returns
    -------
    list of float
        Mean squared distance between the whitened views, per stream (NaN if non-finite).
    """
    tab = torch.from_numpy(world["tables"]).to(device)
    out = []
    with torch.no_grad():
        for i, m in enumerate(mod_index):
            z1, z2, noise = eval_set[m]
            x = torch.cat(
                [tab[m][z1] + spec.sigma * noise[0], tab[m][z2] + spec.sigma * noise[1]], 0
            )[None]
            Z = whiten_joint(forward([t[i : i + 1] for t in params], x))
            out.append(float(((Z[:, :EVAL_PAIRS] - Z[:, EVAL_PAIRS:]) ** 2).sum(-1).mean()))
    return out


def table_diagnostics(world: dict) -> list[dict]:
    """Rank and condition number of the centred rendering table of each modality.

    Centring subtracts the unweighted mean over states. Rank is counted at relative tolerance
    1e-6 and 1e-10 of the largest singular value; the condition number is the largest singular
    value over the ``|Z| - 1``-th (Amendment 2.1).

    Parameters
    ----------
    world : dict
        Output of :func:`build_world`.

    Returns
    -------
    list of dict
        One entry per modality.
    """
    out = []
    for T in world["tables"]:
        sv = np.linalg.svd(T - T.mean(0), compute_uv=False)
        out.append(
            {
                "rank_tol_1e-6": int((sv > 1e-6 * sv[0]).sum()),
                "rank_tol_1e-10": int((sv > 1e-10 * sv[0]).sum()),
                "condition_top_Z_minus_1": float(sv[0] / sv[len(T) - 2]),
                "n_states": len(T),
            }
        )
    return out


def device_info(device: str) -> dict:
    """Describe the compute device and library versions for the cell record.

    Parameters
    ----------
    device : str
        ``cpu`` or ``cuda``.

    Returns
    -------
    dict
        Device, GPU name (or None), torch, CUDA, numpy and Python versions.
    """
    on_gpu = device.startswith("cuda")
    return {
        "device": device,
        "gpu_name": torch.cuda.get_device_name(torch.device(device)) if on_gpu else None,
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "numpy": np.__version__,
        "python": sys.version.split()[0],
    }


def convergence(
    trace: np.ndarray,
    sigma: float,
    pop: np.ndarray,
    analytic: float,
    fixed: tuple[np.ndarray, np.ndarray] | None = None,
) -> dict:
    """Apply the convergence rules of the pre-registration and Amendments 1.4 and 2.3.

    sigma = 0: ``|population loss - analytic minimum| < 1e-3``. sigma > 0 with a fixed
    evaluation set (Amendment 2.3): ``|L_end - L_prev| <= max(1e-3, 0.02 L_end)`` and no NaN,
    with ``L_prev`` and ``L_end`` the fixed-set losses 1,000 steps apart. Without one
    (diagnostics only), the window-mean rule of Amendment 1.4.

    Parameters
    ----------
    trace : numpy.ndarray
        Per-step batch loss ``(S, steps)``.
    sigma : float
        Noise level.
    pop : numpy.ndarray
        Population loss per stream (sigma = 0) or NaN.
    analytic : float
        Analytic minimum ``2 sum_{i<=k} (1 - mu_i)``.
    fixed : tuple of numpy.ndarray, optional
        ``(L_prev, L_end)`` fixed-set losses per stream.

    Returns
    -------
    dict
        ``converged`` (per stream), ``last250``, ``prev250`` (window means), ``finite`` and
        ``criterion``.
    """
    last, prev = trace[:, -250:].mean(1), trace[:, -500:-250].mean(1)
    finite = np.isfinite(trace).all(1)
    if sigma == 0.0:
        ok, criterion = np.abs(pop - analytic) < 1e-3, "population_loss_sigma0"
    elif fixed is not None:
        l_prev, l_end = fixed
        finite = finite & np.isfinite(l_prev) & np.isfinite(l_end)
        ok = np.abs(l_end - l_prev) <= np.maximum(1e-3, 0.02 * l_end)
        criterion = "fixed_set_amendment2"
    else:
        d = np.abs(last - prev)
        ok, criterion = (d < 0.01 * np.abs(prev)) | (d < 1e-3), "window_means_amendment1"
    return {
        "converged": (ok & finite),
        "last250": last,
        "prev250": prev,
        "finite": finite,
        "criterion": criterion,
    }


def run_cell(
    spec: CellSpec,
    pair_seeds: list[int],
    steps: int = STEPS,
    batch: int = BATCH,
    log_every: int | None = None,
    log_fn=None,
    lr: float = LR,
    lr_schedule: str = LR_SCHEDULE,
    device: str = "cpu",
    eval_index: int | None = None,
) -> dict:
    """Train and measure all pairs of one cell.

    Pair ``s`` uses encoder seeds ``1000 + 2s`` (A) and ``1001 + 2s`` (B) and batch-and-noise
    seeds ``5000 + 2s`` (A) and ``5001 + 2s`` (B) (Amendment 1.7). Evaluation noise continues
    each stream's generator after training (Choice). Random streams are device-specific: the
    same seeds give different batches on CPU and CUDA, so the device is part of the record.

    Parameters
    ----------
    spec : CellSpec
        The cell.
    pair_seeds : list of int
        Pair indices (``0-19`` on the registered grid, ``>= 100`` off the grid).
    steps : int, optional
        Training steps (5,000 registered).
    batch : int, optional
        Positive pairs per step (1,024 registered).
    log_every : int, optional
        Diagnostic logging interval in steps (off by default).
    log_fn : callable, optional
        Diagnostic hook ``log_fn(step, params, world, mod_index)``; results go to
        ``diagnostic_log`` in the record.
    lr : float, optional
        Adam learning rate (1e-2 registered).
    lr_schedule : {"constant", "cosine"}, optional
        Learning-rate schedule (``cosine`` registered).
    device : str, optional
        ``cpu`` or ``cuda`` (float64 on both).
    eval_index : int, optional
        Cell index for the fixed evaluation set of Amendment 2.3 (sigma > 0 cells). Without
        it, the sigma > 0 criterion falls back to the window means of Amendment 1.4. Needs
        ``steps`` to be a multiple of 1,000 and at least 1,000.

    Returns
    -------
    dict
        JSON-serializable record of the cell.
    """
    torch.set_default_dtype(torch.float64)
    t0 = time.perf_counter()
    world = build_world(spec)
    P = len(pair_seeds)
    mod_index = [0] * P + [1] * P
    init_seeds = [1000 + 2 * s for s in pair_seeds] + [1001 + 2 * s for s in pair_seeds]
    batch_seeds = [5000 + 2 * s for s in pair_seeds] + [5001 + 2 * s for s in pair_seeds]
    use_fixed = spec.sigma > 0.0 and eval_index is not None
    if use_fixed:
        if log_fn is not None or steps < 1000 or steps % 1000:
            raise ValueError("fixed-set criterion needs steps % 1000 == 0 and no custom log_fn")
        eval_set = make_eval_set(spec, world, eval_index, device)
        marks = {steps - 1000, steps}
        log_every = 1000
        hook = lambda step, params: (  # noqa: E731
            {"fixed_set_loss": fixed_set_losses(params, world, spec, mod_index, eval_set, device)}
            if step in marks
            else {}
        )
    else:
        hook = (
            None
            if log_fn is None
            else (lambda step, params: log_fn(step, params, world, mod_index))
        )
    params, trace, gens, log = train_streams(
        spec,
        world,
        mod_index,
        init_seeds,
        batch_seeds,
        steps,
        batch,
        log_every,
        hook,
        lr,
        lr_schedule,
        device,
    )
    t_train = time.perf_counter() - t0
    p, Pi = world["p"], world["Pi"]
    n = spec.n
    tab = torch.from_numpy(world["tables"]).to(device)
    pop = np.full(2 * P, np.nan)
    embeds = []
    with torch.no_grad():
        for i in range(2 * P):
            sl = [t[i : i + 1] for t in params]
            clean = tab[mod_index[i]][None]
            if spec.sigma == 0.0:
                E = forward(sl, clean)[0].cpu().numpy()[None]  # (1, n, k)
                pop[i] = population_loss(E[0], p, Pi)
            else:
                noise = torch.randn(
                    EVAL_DRAWS, n, IN_DIM, generator=gens[i], dtype=torch.float64, device=device
                )
                X = (clean + spec.sigma * noise).reshape(1, EVAL_DRAWS * n, IN_DIM)
                E = forward(sl, X)[0].reshape(EVAL_DRAWS, n, spec.k).cpu().numpy()
            embeds.append(E)
    meas = [measure_pair(embeds[s], embeds[P + s], p) for s in range(P)]
    fixed = None
    if use_fixed:
        by_step = {st: v["fixed_set_loss"] for st, v in log if v}
        fixed = (np.array(by_step[steps - 1000]), np.array(by_step[steps]))
    conv = convergence(trace, spec.sigma, pop, world["analytic_min"], fixed)
    cA, cB = conv["converged"][:P], conv["converged"][P:]
    degenerate = spec.sigma == 0.0 and spec.kernel in ("same", "dirichlet")
    R_primary = [m["R_primary"] for m in meas]
    window = np.stack([c.mean(1) for c in np.array_split(trace, min(20, steps), axis=1)], 1)
    return {
        "cell": asdict(spec),
        "cell_id": spec.cell_id,
        "cell_index": eval_index,
        "pair_seeds": list(pair_seeds),
        "steps": steps,
        "batch": batch,
        "lr": lr,
        "lr_schedule": lr_schedule,
        "classes": class_count(spec.n, spec.k) if spec.kernel == "class" else None,
        "analytic_min": world["analytic_min"],
        "degenerate_sigma0_same_state": degenerate,
        "convergence_criterion": conv["criterion"],
        "R_primary": R_primary,
        "R_literal": [m["R_literal"] for m in meas],
        "rank_A": [m["rank_A"] for m in meas],
        "rank_B": [m["rank_B"] for m in meas],
        "loss_last250_A": conv["last250"][:P].tolist(),
        "loss_last250_B": conv["last250"][P:].tolist(),
        "loss_prev250_A": conv["prev250"][:P].tolist(),
        "loss_prev250_B": conv["prev250"][P:].tolist(),
        "fixed_set_loss_prev_A": None if fixed is None else fixed[0][:P].tolist(),
        "fixed_set_loss_prev_B": None if fixed is None else fixed[0][P:].tolist(),
        "fixed_set_loss_end_A": None if fixed is None else fixed[1][:P].tolist(),
        "fixed_set_loss_end_B": None if fixed is None else fixed[1][P:].tolist(),
        "loss_population_A": None if spec.sigma else pop[:P].tolist(),
        "loss_population_B": None if spec.sigma else pop[P:].tolist(),
        "loss_windows_A": window[:P].tolist(),
        "loss_windows_B": window[P:].tolist(),
        "converged_A": cA.tolist(),
        "converged_B": cB.tolist(),
        "pair_converged": (cA & cB).tolist(),
        "n_pairs_R_below_0.05_and_converged": int(
            sum(1 for r, c in zip(R_primary, cA & cB, strict=True) if c and r < 0.05)
        ),
        "any_nan": bool(not np.isfinite(R_primary).all() or not conv["finite"].all()),
        "rendering_tables": table_diagnostics(world),
        "diagnostic_log": [{"step": st, **v} for st, v in log] if not use_fixed else [],
        "seconds_train": t_train,
        "seconds_total": time.perf_counter() - t0,
        **device_info(device),
        "dtype": "float64",
    }


def grid_cells() -> list[CellSpec]:
    """Return the 288 cells of the registered grid.

    Returns
    -------
    list of CellSpec
        ``|Z| in {45, 90}`` x ``k in {4, 8, |Z|-1}`` x 4 kernels x 2 arms x 2 encoders x 3 sigmas.
    """
    return [
        CellSpec(n, k, kern, w, arm, enc, sig)
        for n in (45, 90)
        for k in (4, 8, n - 1)
        for (kern, w) in KERNELS
        for arm in ARMS
        for enc in ENCODERS
        for sig in SIGMAS
    ]


def off_grid_cells(n: int = 12, all_k: bool = False) -> list[CellSpec]:
    """Return development cells off the registered grid.

    Every kernel x arm x encoder x sigma combination appears at least once; ``k`` cycles through
    ``{3, 5, 11}`` (for ``n = 12``) unless ``all_k`` asks for the full product.

    Parameters
    ----------
    n : int, optional
        Number of states (12 by default).
    all_k : bool, optional
        If true, cross every combination with every ``k``.

    Returns
    -------
    list of CellSpec
        The cells.
    """
    ks = (3, 5, n - 1)
    combos = list(itertools.product(KERNELS, ARMS, ENCODERS, SIGMAS))
    cells = []
    for i, ((kern, w), arm, enc, sig) in enumerate(combos):
        for k in ks if all_k else (ks[i % len(ks)],):
            cells.append(CellSpec(n, k, kern, w, arm, enc, sig))
    return cells


def write_atomic(path: Path, record: dict) -> None:
    """Write a JSON record atomically (temporary file, then ``os.replace``).

    Parameters
    ----------
    path : pathlib.Path
        Final file.
    record : dict
        JSON-serializable record.
    """
    tmp = path.with_suffix(".json.tmp")
    with open(tmp, "w") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        Exit code: 0 on success, 2 on refused or invalid invocation.
    """
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--off-grid", action="store_true", help="development cells, |Z|=12, pair seeds >= 100"
    )
    mode.add_argument("--grid", action="store_true", help=f"registered grid; needs {GRID_ENV}=1")
    ap.add_argument("--out", type=Path, required=True, help="output directory")
    ap.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    ap.add_argument("--steps", type=int, default=STEPS)
    ap.add_argument("--pairs", type=int, default=PAIRS)
    ap.add_argument("--lr", type=float, default=LR)
    ap.add_argument("--lr-schedule", choices=["constant", "cosine"], default=LR_SCHEDULE)
    ap.add_argument("--n", type=int, default=12, help="off-grid |Z|")
    ap.add_argument("--first-seed", type=int, default=100, help="off-grid first pair seed (>= 100)")
    ap.add_argument("--all-k", action="store_true", help="off-grid: cross with every k")
    ap.add_argument(
        "--limit", type=int, default=None, help="off-grid: run only the first LIMIT cells"
    )
    ap.add_argument(
        "--only", default=None, help="off-grid: comma-separated cell ids to run (others skipped)"
    )
    ap.add_argument("--force", action="store_true", help="off-grid: recompute existing cells")
    ap.add_argument(
        "--shard",
        default="0/1",
        help="I/N: run only cells whose grid index is I modulo N (Amendment 3 parallel run)",
    )
    ap.add_argument("--threads", type=int, default=None, help="torch intra-op threads")
    args = ap.parse_args(argv)
    try:
        shard, n_shards = (int(x) for x in args.shard.split("/"))
    except ValueError:
        sys.stderr.write("refused: --shard must look like I/N\n")
        return 2
    if n_shards < 1 or not 0 <= shard < n_shards:
        sys.stderr.write("refused: --shard needs N >= 1 and 0 <= I < N\n")
        return 2
    if args.threads is not None:
        torch.set_num_threads(args.threads)
    if args.device == "cuda" and not torch.cuda.is_available():
        sys.stderr.write("refused: --device cuda but CUDA is not available\n")
        return 2
    if args.grid:
        if os.environ.get(GRID_ENV) != "1":
            sys.stderr.write(
                f"refused: the registered grid runs once; set {GRID_ENV}=1 to confirm\n"
            )
            return 2
        registered = (args.steps, args.pairs, args.lr, args.lr_schedule) == (
            STEPS,
            PAIRS,
            LR,
            LR_SCHEDULE,
        )
        if not registered or args.force:
            sys.stderr.write("refused: --grid takes only the registered recipe and never --force\n")
            return 2
        cells, seeds, steps = grid_cells(), list(range(PAIRS)), STEPS
    else:
        if args.first_seed < 100 or args.n in (45, 90):
            sys.stderr.write(
                "refused: off-grid runs need pair seeds >= 100 and |Z| not in {45, 90}\n"
            )
            return 2
        cells = off_grid_cells(args.n, args.all_k)[: args.limit]
        seeds, steps = list(range(args.first_seed, args.first_seed + args.pairs)), args.steps
    args.out.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only and not args.grid else None
    for index, spec in enumerate(cells):
        # Sharding only selects which process runs a cell; the index (and so the evaluation
        # seed 7000 + index) is the cell's position in the full list, identical for every N.
        if index % n_shards != shard:
            continue
        if only is not None and spec.cell_id not in only:
            continue
        path = args.out / f"{spec.cell_id}.json"
        if path.exists() and (args.grid or not args.force):
            continue  # resume: a cell with a result is never rerun
        rec = run_cell(
            spec,
            seeds,
            steps,
            lr=args.lr,
            lr_schedule=args.lr_schedule,
            device=args.device,
            eval_index=index if steps % 1000 == 0 and steps >= 1000 else None,
        )
        if args.grid and path.exists():
            sys.stderr.write(f"not overwriting {path.name}\n")
            continue
        write_atomic(path, rec)
        R = np.array(rec["R_primary"])
        print(
            f"{spec.cell_id}: median R={np.median(R):.4f} max R={R.max():.4f} "
            f"converged={sum(rec['pair_converged'])}/{len(seeds)} {rec['seconds_total']:.1f}s",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
