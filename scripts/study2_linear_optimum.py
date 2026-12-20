# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Exact optimum of the Study 2 objective for a linear encoder, with and without noise.

Summary
-------
For a linear encoder ``f(x) = W x + c`` the whitened objective of Study 2 has a closed-form
population optimum, so the R that gradient training should reach in the class-kernel control
cells (P2.1) can be computed without training.

Purpose
-------
Post hoc diagnosis of the registered Study 2 run (not a registered analysis). It tests whether
the P2.1 failures of linear cells are a property of the design (the control is not unique once
noise is added, or the shared rendering cannot represent the solution) rather than of training.

Derivation
----------
Modality ``m`` renders state ``z`` as ``t_m(z)`` and observes ``x = t_m(z) + sigma * eps``. With
centred table ``M`` (rows ``t_m(z) - E_p t_m``), ``S = M^T diag(p) M`` and ``P = M^T Pi M``, the
two views of a positive pair have covariance ``Sigma = S + sigma^2 I`` each and cross-covariance
``P``. Under the whitening constraint ``W Sigma W^T = I`` the loss is
``E||W(x1 - x2)||^2 = 2k - 2 tr(W P W^T)``, so the optimum is the top-``k`` generalized
eigenvectors of ``(P, Sigma)``. In function space ``g = M w`` this maximizes ``g^T Pi_c g``
subject to ``g^T D_c g + sigma^2 g^T (M M^T)^+ g = 1``: the noise term depends on the rendering of
each modality, so for ``sigma > 0`` the two modalities have different optima even under a kernel
whose noiseless optimum is unique (generically, and assuming a gap at the k-th generalized
eigenvalue). For the same-state kernels ``P = S`` and the optimum is the top-``k`` principal
components of each modality's rendering: noise selects a unique solution per modality, and that
solution is set by the rendering. Cells that are not predicted: ``sigma = 0`` with a same-state
kernel (degenerate, every subspace is optimal) and ``sigma = 0`` in the shared arm, where the
exact optimum reaches the unrestricted minimum in exact arithmetic (rank 44/44 at |Z| = 45 per
Amendment 2.1) but the rendering is so ill-conditioned (condition ~3e7 to ~1e14) that the
eigenvalue cut below would fabricate a rank deficiency.

Inputs
------
None; the world of every cell is rebuilt with the registered seed (``lantern.study2``).

Outputs
-------
``output/study2/linear_optimum.json`` and a table on standard output with, per predicted cell
with a linear encoder (k in {4, 8}): the predicted R at the exact optimum, the measured median R
of the registered run, the optimal loss and the analytic minimum of the unrestricted problem.

How to run
----------
::

    uv run --project . --python 3.12 python scripts/study2_linear_optimum.py

Status
------
Post hoc (written after the registered run of 2026-12-16); reported as diagnosis only.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from lantern import study2 as s2  # noqa: E402

TOL = 1e-10  # same relative eigenvalue cut as the registered whitening


def linear_optimum(table: np.ndarray, p: np.ndarray, Pi: np.ndarray, k: int, sigma: float):
    """Return the per-state embeddings and loss of the exact linear optimum for one modality.

    Parameters
    ----------
    table : numpy.ndarray
        Clean renderings ``(n, d)``.
    p : numpy.ndarray
        State probabilities ``(n,)``.
    Pi : numpy.ndarray
        Positive-pair probabilities ``(n, n)``.
    k : int
        Embedding dimension.
    sigma : float
        Noise standard deviation per input coordinate.

    Returns
    -------
    E : numpy.ndarray
        Noise-averaged embeddings of the states ``(n, k)``.
    loss : float
        Optimal population loss ``2k - 2 sum(top-k generalized eigenvalues)``.
    """
    M = table - p @ table
    S = M.T @ (M * p[:, None])
    P = M.T @ Pi @ M
    Sigma = S + sigma**2 * np.eye(M.shape[1])
    lam, U = np.linalg.eigh(Sigma)
    keep = lam > TOL * lam.max()
    T = U[:, keep] / np.sqrt(lam[keep])  # Sigma^{+1/2} on its support, (d, r)
    ev, V = np.linalg.eigh(T.T @ P @ T)
    top = np.argsort(ev)[::-1][:k]
    W = (T @ V[:, top]).T  # (k, d), W Sigma W^T = I
    return M @ W.T, float(2 * k - 2 * ev[top].sum())


def main() -> int:
    """Compute the table for every class-kernel linear cell and write the JSON report.

    Returns
    -------
    int
        0 on success.
    """
    grid = ROOT / "output" / "study2" / "grid"
    rows = []
    for spec in s2.grid_cells():
        if spec.encoder != "linear" or spec.k not in (4, 8):
            continue
        if spec.sigma == 0.0 and (spec.kernel != "class" or spec.arm == "shared"):
            continue  # not predicted (see module docstring)
        world = s2.build_world(spec)
        p, Pi = world["p"], world["Pi"]
        E, losses = [], []
        for m in range(2):
            e, loss = linear_optimum(world["tables"][m], p, Pi, spec.k, spec.sigma)
            E.append(e)
            losses.append(loss)
        A, ra = s2.whiten_states(E[0], p)
        B, rb = s2.whiten_states(E[1], p)
        R_pred = s2.measure_R(A, B, p)
        measured = json.loads((grid / f"{spec.cell_id}.json").read_text())
        rows.append(
            {
                "cell": spec.cell_id,
                "R_predicted": R_pred,
                "R_measured_median": statistics.median(measured["R_primary"]),
                "loss_opt_A": losses[0],
                "loss_opt_B": losses[1],
                "analytic_min": world["analytic_min"],
                "rank_A": ra,
                "rank_B": rb,
            }
        )
    out = ROOT / "output" / "study2" / "linear_optimum.json"
    out.write_text(json.dumps(rows, indent=1) + "\n")
    print("cell | R predicted | R measured (median) | loss opt A / B | analytic min")
    for r in rows:
        print(
            f"{r['cell']} | {r['R_predicted']:.4f} | {r['R_measured_median']:.4f} | "
            f"{r['loss_opt_A']:.4f} / {r['loss_opt_B']:.4f} | {r['analytic_min']:.4f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
