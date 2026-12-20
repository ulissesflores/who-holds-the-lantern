# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the Study 2 machinery (whitening, measurement, kernels, convergence).

Summary
-------
Checks the pieces of ``lantern.study2`` that the registered simulation relies on, on small
off-grid worlds only. The registered grid is never run here.

Purpose
-------
Show that the whitening layer, the measure R and the class kernel behave as specified in
``data/PREREGISTRATION.md`` and Amendment 1 before any registered cell is run.

Inputs
------
None (seeded generators).

Outputs
-------
Pass/fail per property.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_study2.py``

Status
------
Registered (Study 2 infrastructure); see ``data/PREREGISTRATION.md`` and Amendment 1.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import numpy as np
import pytest
import torch

from lantern import study2 as s2
from lantern import theory as th


def _two_views(seed: int, k: int = 5, rows: int = 1024):
    """Draw two correlated, badly conditioned views.

    Parameters
    ----------
    seed : int
        Generator seed.
    k : int, optional
        Embedding dimension.
    rows : int, optional
        Rows per view.

    Returns
    -------
    tuple of torch.Tensor
        Views ``(a, b)`` of shape ``(1, rows, k)`` in float64.
    """
    g = np.random.default_rng(seed)
    M = g.normal(size=(k, k)) * np.exp(g.normal(size=k))
    a = g.normal(size=(rows, k)) @ M + 3.0
    b = a + 0.5 * g.normal(size=(rows, k))
    return torch.from_numpy(a)[None], torch.from_numpy(b)[None]


def test_joint_batch_whitening_has_identity_covariance():
    """Amendment 1.6.

    Whitening by Cholesky of cov + 1e-6 I gives zero mean and identity covariance.
    """
    a, b = _two_views(0)
    Z = s2.whiten_joint(torch.cat([a, b], 1))[0].numpy()
    assert np.allclose(Z.mean(0), 0.0, atol=1e-10)
    assert np.allclose(Z.T @ Z / len(Z), np.eye(Z.shape[1]), atol=1e-5)


def test_cholesky_and_zca_whitening_give_equal_losses():
    """Amendment 1.6: with one matrix for both views, Cholesky and ZCA losses are identical."""
    for seed in range(5):
        a, b = _two_views(seed)
        Y = torch.cat([a, b], 1)[0].numpy()
        Yc = Y - Y.mean(0)
        cov = Yc.T @ Yc / len(Y) + s2.RIDGE * np.eye(Y.shape[1])
        lam, U = np.linalg.eigh(cov)
        zca = Yc @ (U / np.sqrt(lam)) @ U.T
        loss_zca = np.mean(np.sum((zca[: len(a[0])] - zca[len(a[0]) :]) ** 2, axis=1))
        Z = s2.whiten_joint(torch.cat([a, b], 1))[0].numpy()
        loss_chol = np.mean(np.sum((Z[: len(a[0])] - Z[len(a[0]) :]) ** 2, axis=1))
        assert loss_chol == pytest.approx(loss_zca, rel=1e-9)


def test_R_is_zero_for_a_rotated_copy_and_at_most_one():
    """Pre-registration (Measure): R = 0 for a rotated copy and R <= 1 for whitened maps."""
    rng = np.random.default_rng(0)
    n, k = 30, 6
    p = th.random_marginal(n, rng)
    A, _ = s2.whiten_states(rng.normal(size=(n, k)), p)
    Q, _ = np.linalg.qr(rng.normal(size=(k, k)))
    assert s2.measure_R(A, A @ Q.T, p) == pytest.approx(0.0, abs=1e-10)
    for _ in range(50):
        B, _ = s2.whiten_states(rng.normal(size=(n, k)), p)
        r = s2.measure_R(A, B, p)
        assert -1e-10 <= r <= 1.0 + 1e-10
    low = s2.measure_R(A, B, p)
    assert low > 0.1  # unrelated random maps are far from aligned


def test_class_kernel_centred_spectrum():
    """Pre-registration (kernel iii).

    Centred spectrum is 1 with multiplicity C - 1, and 1 - w elsewhere.
    """
    for n, k, w in [
        (12, 3, 0.2),
        (12, 5, 0.5),
        (12, 11, 0.5),
        (45, 8, 0.2),
        (90, 4, 0.5),
        (45, 44, 0.2),
    ]:
        spec = s2.CellSpec(n, k, "class", w, "independent", "linear", 0.0)
        p, Pi = s2.build_pi(spec, np.full(n, 1 / n))
        C = s2.class_count(n, k)
        assert np.allclose(Pi, Pi.T) and np.allclose(Pi.sum(0), p) and np.isclose(Pi.sum(), 1.0)
        _, mu, _ = th.centred_eigensystem(Pi)
        assert np.allclose(mu[: C - 1], 1.0, atol=1e-12)
        assert np.allclose(mu[C - 1 :], 1.0 - w, atol=1e-12)


def test_class_count_rules():
    """Pre-registration.

    C = k + 1, except C = 5 for k = |Z| - 1 (C = 4 off-grid when 5 does not divide |Z|).
    """
    assert s2.class_count(45, 4) == 5 and s2.class_count(90, 8) == 9
    assert s2.class_count(45, 44) == 5 and s2.class_count(90, 89) == 5
    assert s2.class_count(12, 3) == 4 and s2.class_count(12, 5) == 6 and s2.class_count(12, 11) == 4


def test_grid_has_288_cells_and_off_grid_covers_every_combination():
    """Amendment 1.2.

    288 registered cells; the off-grid smoke covers every kernel x arm x encoder x sigma.
    """
    assert len(s2.grid_cells()) == 288
    cells = s2.off_grid_cells()
    assert {(c.kernel, c.w, c.arm, c.encoder, c.sigma) for c in cells} == {
        (kern, w, arm, enc, sig)
        for (kern, w) in s2.KERNELS
        for arm in s2.ARMS
        for enc in s2.ENCODERS
        for sig in s2.SIGMAS
    }
    assert all(c.n == 12 for c in cells)


def test_registered_grid_is_guarded(monkeypatch, tmp_path):
    """The registered grid refuses to run without the confirmation variable.

    And off-grid refuses seeds < 100.
    """
    monkeypatch.delenv(s2.GRID_ENV, raising=False)
    assert s2.main(["--grid", "--out", str(tmp_path)]) == 2
    assert s2.main(["--off-grid", "--first-seed", "0", "--out", str(tmp_path)]) == 2
    assert s2.main(["--off-grid", "--n", "45", "--out", str(tmp_path)]) == 2
    assert not list(tmp_path.iterdir())


def test_k_equals_Z_minus_one_gives_R_zero_for_any_two_whitened_maps():
    """Amendment 1.3 (P2.3): a centred whitened map into |Z| - 1 dims spans everything, so R = 0."""
    rng = np.random.default_rng(1)
    for n in (6, 12, 20):
        p = th.random_marginal(n, rng)
        A, ra = s2.whiten_states(rng.normal(size=(n, n - 1)), p)
        B, rb = s2.whiten_states(np.tanh(rng.normal(size=(n, n - 1))), p)
        assert ra == rb == n - 1
        assert s2.measure_R(A, B, p) == pytest.approx(0.0, abs=1e-10)


def test_sigma0_class_kernel_converges_to_the_analytic_minimum():
    """Pre-registration (Convergence).

    A small sigma = 0 class-kernel cell reaches 2 sum(1 - mu_i) within 1e-3.
    """
    spec = s2.CellSpec(12, 11, "class", 0.5, "independent", "linear", 0.0)  # C = 4 classes
    rec = s2.run_cell(spec, [100, 101], steps=5000)
    assert rec["analytic_min"] == pytest.approx(8.0)  # 3 eigenvalues at 1, 8 at 1 - w = 0.5
    for key in ("loss_population_A", "loss_population_B"):
        assert np.allclose(rec[key], rec["analytic_min"], atol=1e-3)
    assert all(rec["pair_converged"])


def test_sigma0_k_equals_C_minus_1_reaches_zero_loss_and_aligns():
    """Prediction P2.1 in miniature.

    K = C - 1 at sigma = 0 reaches loss 0 and the two modalities agree.
    """
    spec = s2.CellSpec(12, 3, "class", 0.5, "independent", "linear", 0.0)
    rec = s2.run_cell(spec, [100, 101], steps=5000)
    assert rec["analytic_min"] == pytest.approx(0.0, abs=1e-12)
    assert all(rec["pair_converged"])
    assert max(rec["R_primary"]) < 0.05


def test_grid_refuses_non_registered_recipe_and_force(monkeypatch, tmp_path):
    """Amendment 2.2 and 2.5: --grid takes only the registered recipe and never --force."""

    def boom(*args, **kwargs):
        """Fail loudly if a cell would be run.

        Parameters
        ----------
        *args, **kwargs
            Ignored.
        """
        raise AssertionError("a registered cell must not run in this test")

    monkeypatch.setattr(s2, "run_cell", boom)
    monkeypatch.setenv(s2.GRID_ENV, "1")
    for extra in (
        ["--lr", "0.001"],
        ["--lr-schedule", "constant"],
        ["--steps", "300"],
        ["--pairs", "4"],
        ["--force"],
    ):
        assert s2.main(["--grid", "--out", str(tmp_path), *extra]) == 2
    assert not list(tmp_path.iterdir())


def test_registered_defaults_follow_amendment_2():
    """Amendment 2.2 and 2.3: registered recipe and evaluation-set constants."""
    assert (s2.LR, s2.LR_SCHEDULE, s2.STEPS, s2.BATCH) == (1e-2, "cosine", 5000, 1024)
    assert (s2.EVAL_PAIRS, s2.EVAL_SEED_BASE, s2.PAIRS) == (16_384, 7000, 20)


def test_write_atomic_leaves_no_temporary_file(tmp_path):
    """Amendment 2.5: a result appears under its final name only, with no temporary file left."""
    path = tmp_path / "cell.json"
    s2.write_atomic(path, {"a": 1})
    assert path.exists() and [p.name for p in tmp_path.iterdir()] == ["cell.json"]


def test_rendering_table_diagnostics_reproduce_amendment_2_table():
    """Amendment 2.1: rendering-table rank and condition at |Z| = 45 match the table."""
    ind = s2.table_diagnostics(
        s2.build_world(s2.CellSpec(45, 4, "class", 0.2, "independent", "linear", 0.0))
    )
    sh = s2.table_diagnostics(
        s2.build_world(s2.CellSpec(45, 4, "class", 0.2, "shared", "linear", 0.0))
    )
    assert [d["rank_tol_1e-6"] for d in ind] == [44, 44] and 3.4 < ind[0][
        "condition_top_Z_minus_1"
    ] < 3.6
    assert [d["rank_tol_1e-6"] for d in sh] == [38, 38] and 2.9e7 < sh[0][
        "condition_top_Z_minus_1"
    ] < 3.1e7


def test_shards_partition_cells_and_keep_the_global_evaluation_index(monkeypatch, tmp_path):
    """Amendment 3: shards are disjoint, cover every cell and keep index-based evaluation seeds."""
    calls = []

    def fake_run_cell(spec, seeds, steps, **kwargs):
        """Record which cell ran with which evaluation index, without training.

        Parameters
        ----------
        spec : CellSpec
            The cell.
        seeds, steps
            Ignored.
        **kwargs
            Keyword arguments of ``run_cell``; ``eval_index`` is recorded.

        Returns
        -------
        dict
            Minimal record accepted by ``main``.
        """
        calls.append((spec.cell_id, kwargs["eval_index"]))
        return {"R_primary": [0.0], "pair_converged": [True], "seconds_total": 0.0}

    monkeypatch.setattr(s2, "run_cell", fake_run_cell)
    expected = [(c.cell_id, i) for i, c in enumerate(s2.off_grid_cells(12))]
    for i in range(3):
        assert s2.main(["--off-grid", "--out", str(tmp_path / str(i)), "--shard", f"{i}/3"]) == 0
    assert sorted(calls) == sorted(expected)
    assert len(set(calls)) == len(expected)
    for bad in ("3/3", "-1/2", "1/0", "x"):
        assert s2.main(["--off-grid", "--out", str(tmp_path / "bad"), f"--shard={bad}"]) == 2


def test_parallel_launcher_builds_one_single_threaded_grid_command_per_shard():
    """Amendment 3: the launcher runs N `--grid --shard I/N --threads 1` processes."""
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "scripts" / "study2_grid_parallel.py"
    spec = importlib.util.spec_from_file_location("study2_grid_parallel", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cmds = mod.shard_commands(Path("out"), 4)
    assert [c[c.index("--shard") + 1] for c in cmds] == ["0/4", "1/4", "2/4", "3/4"]
    assert all("--grid" in c and c[c.index("--threads") + 1] == "1" for c in cmds)
    assert mod.main(["--out", "out", "--workers", "0"]) == 2
