# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the Study 2b machinery (cells, worlds, closed form, predictions, runner, decision).

Summary
-------
Checks ``lantern.study2b`` and the Study 2b scripts on the registered cell list and on small
off-registration worlds only. The registered study is never run here.

Purpose
-------
Show, before any registered cell is run, that the cell list and seeds match
``data/STUDY2B-PREREGISTRATION.md``, that the closed-form optimum is the optimum of the
population objective, and that the guards and the decision rules behave as written.

Inputs
------
None (seeded generators).

Outputs
-------
Pass/fail per property.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_study2b.py``

Status
------
Registered (Study 2b infrastructure).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

from lantern import study2 as s2
from lantern import study2b as s2b

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import study2b_decide as decide  # noqa: E402
import study2b_parallel as parallel  # noqa: E402
import study2b_predict as predict  # noqa: E402


def test_cell_list_matches_the_registration():
    """The list has 156 + 4 unique cells over the registered worlds, in world-major order."""
    cells = s2b.study2b_cells()
    assert len(cells) == 160
    assert len({(ws, spec.cell_id) for ws, spec in cells}) == 160
    assert {ws for ws, _ in cells[:156]} == {3101, 3102, 3103}
    assert [ws for ws, _ in cells[:156]] == [ws for ws in (3101, 3102, 3103) for _ in range(52)]
    assert {ws for ws, _ in cells[156:]} == {3101}
    assert all(
        spec.encoder == "mlp" and spec.n == 45 and spec.sigma == 0.5 for _, spec in cells[156:]
    )
    assert {(s.kernel, s.w) for _, s in cells[156:]} == {("same", 0.0), ("class", 0.2)}
    one = s2b.world_cells()
    assert len(one) == 52 and len({s.cell_id for s in one}) == 52
    count = lambda pred: sum(1 for s in one if pred(s))  # noqa: E731
    assert count(lambda s: s.arm == "independent" and s.sigma == 0.5) == 16
    assert count(lambda s: s.arm == "shared" and s.kernel != "class") == 8 + 4
    assert count(lambda s: s.arm == "twin") == 8
    assert count(lambda s: s.sigma == 0.0) == 4
    assert count(lambda s: s.arm == "shared" and s.kernel == "class") == 8
    assert sum(s2b.cell_role(s) == "descriptive" for s in one) == 8


def test_seeds_do_not_overlap_study2():
    """Pair, encoder, batch and evaluation seeds of Study 2b avoid every Study 2 seed."""
    mod, init, batch = s2b.stream_layout(s2b.PAIR_SEEDS)
    assert mod == [0] * 20 + [1] * 20 + [0] * 20
    assert len(set(init)) == len(init) == 60 and len(set(batch)) == len(batch) == 60
    study2_init = set(range(1000, 1040))
    study2_batch = set(range(5000, 5040))
    assert not set(init) & study2_init and not set(batch) & study2_batch
    assert set(s2b.PAIR_SEEDS).isdisjoint(range(0, 20))
    assert init[0] == 1400 and init[20] == 1401 and init[40] == 2200
    assert batch[0] == 5400 and batch[20] == 5401 and batch[40] == 6200
    evals = {s2b.EVAL_SEED_BASE_2B + i for i in range(160)}
    assert evals.isdisjoint(range(s2.EVAL_SEED_BASE, s2.EVAL_SEED_BASE + 288))


def test_world_2b_restores_the_global_world_seed_and_matches_study2():
    """World 2026 through ``world_2b`` equals ``build_world``; the module global is restored."""
    spec = s2.CellSpec(12, 3, "class", 0.2, "independent", "linear", 0.5)
    w = s2b.world_2b(2026, spec)
    ref = s2.build_world(spec)
    assert np.array_equal(w["tables"], ref["tables"]) and s2.WORLD_SEED == 2026
    other = s2b.world_2b(9100, spec)
    assert s2.WORLD_SEED == 2026 and not np.array_equal(other["tables"], ref["tables"])


def test_twin_arm_is_a_haar_rotation_of_modality_a():
    """Modality B of the twin arm is A's table times an orthogonal matrix seeded world + 50000."""
    spec = s2.CellSpec(12, 3, "same", 0.0, "twin", "linear", 0.5)
    w = s2b.world_2b(9100, spec)
    Q = s2b.haar_orthogonal(9100 + 50_000)
    assert np.allclose(Q @ Q.T, np.eye(128), atol=1e-12)
    assert np.allclose(w["tables"][1], w["tables"][0] @ Q)
    ind = s2b.world_2b(9100, s2.CellSpec(12, 3, "same", 0.0, "independent", "linear", 0.5))
    assert np.array_equal(w["tables"][0], ind["tables"][0])


@pytest.mark.parametrize("k", [4, 8])
def test_twin_arm_has_zero_population_R_for_every_kernel(k):
    """Section 2, C3: modality B is a rotation of A, so R_pop = 0 at sigma 0.5."""
    cells = [
        (ws, s) for ws, s in s2b.study2b_cells() if s.arm == "twin" and s.k == k and ws == 3101
    ]
    assert len(cells) == 4
    for ws, spec in cells:
        e = s2b.predict_cell(ws, spec, 0, draws=5)
        assert e["R_pop_AB"] == pytest.approx(0.0, abs=1e-9), spec.cell_id


def _procrustes_R(A: np.ndarray, B: np.ndarray, w: np.ndarray) -> float:
    """Return ``min_Q E_w ||A Q - B||^2 / (2k)`` through the SVD polar factor.

    Parameters
    ----------
    A, B : numpy.ndarray
        Whitened per-state embeddings ``(n, k)``.
    w : numpy.ndarray
        State probabilities.

    Returns
    -------
    float
        The residual divided by ``2k``.
    """
    U, sv, Vt = np.linalg.svd(A.T @ (B * w[:, None]))
    Q = U @ Vt
    resid = ((A @ Q - B) ** 2).sum(1) @ w
    assert resid == pytest.approx((A**2).sum(1) @ w + (B**2).sum(1) @ w - 2 * sv.sum(), abs=1e-9)
    return float(resid / (2 * A.shape[1]))


def _gradient_optimum(table, p, Pi, k, sigma, seed=0):
    """Maximize ``tr(W P W^T)`` under ``W Sigma W^T = I`` by LBFGS on an unconstrained ``V``.

    Parameters
    ----------
    table : numpy.ndarray
        Clean renderings ``(n, d)``.
    p, Pi : numpy.ndarray
        State and pair probabilities.
    k : int
        Embedding dimension.
    sigma : float
        Noise level.
    seed : int, optional
        Initial ``V`` seed.

    Returns
    -------
    E : numpy.ndarray
        Per-state embeddings ``(n, k)``.
    loss : float
        Population loss ``2k - 2 tr(W P W^T)``.
    """
    M = table - p @ table
    d = M.shape[1]
    Sig = torch.from_numpy(M.T @ (M * p[:, None]) + sigma**2 * np.eye(d))
    Pt = torch.from_numpy(M.T @ Pi @ M)
    V = torch.from_numpy(np.random.default_rng(seed).normal(size=(k, d))).requires_grad_(True)

    def weights():
        """Return ``(V Sigma V^T)^{-1/2} V``, which satisfies the constraint exactly."""
        lam, U = torch.linalg.eigh(V @ Sig @ V.T)
        return ((U / lam.sqrt()) @ U.T) @ V

    def closure():
        """Return the population loss and set its gradient."""
        opt.zero_grad()
        W = weights()
        loss = 2 * k - 2 * torch.trace(W @ Pt @ W.T)
        loss.backward()
        return loss

    opt = torch.optim.LBFGS(
        [V], lr=1.0, max_iter=200, tolerance_grad=1e-14, tolerance_change=1e-16,
        history_size=50, line_search_fn="strong_wolfe",
    )  # fmt: skip
    for _ in range(30):
        opt.step(closure)
    with torch.no_grad():
        W = weights()
        loss = float(2 * k - 2 * torch.trace(W @ Pt @ W.T))
    return M @ W.numpy().T, loss


@pytest.mark.parametrize("arm", ["independent", "twin"])
def test_closed_form_matches_gradient_optimum_of_the_population_objective(arm):
    """The closed-form optimum has the loss and the embedding of a direct optimization."""
    spec = s2.CellSpec(12, 3, "class", 0.2, arm, "linear", 0.5)
    w = s2b.world_2b(9100, spec)
    p, Pi = w["p"], w["Pi"]
    for m in range(2):
        det = s2b.optimum_details(w["tables"][m], p, Pi, 3, 0.5)
        E_g, loss_g = _gradient_optimum(w["tables"][m], p, Pi, 3, 0.5, seed=m)
        assert loss_g == pytest.approx(det["loss"], abs=1e-6)
        A, _ = s2.whiten_states(det["E"], p)
        G, _ = s2.whiten_states(E_g, p)
        assert _procrustes_R(A, G, p) < 1e-6


def test_optimum_details_weights_reproduce_the_optimum():
    """The recovered ``W`` maps the centred table to the embeddings of ``linear_optimum``."""
    spec = s2.CellSpec(12, 3, "class", 0.2, "independent", "linear", 0.5)
    w = s2b.world_2b(9100, spec)
    p, Pi, T = w["p"], w["Pi"], w["tables"][0]
    det = s2b.optimum_details(T, p, Pi, 3, 0.5)
    E, loss = s2b._linear_optimum_fn()(T, p, Pi, 3, 0.5)
    assert np.allclose((T - p @ T) @ det["W"].T, det["E"], atol=1e-10)
    assert det["loss"] == pytest.approx(loss, abs=1e-12) and det["eigengap"] > 0
    A, _ = s2.whiten_states(det["E"], p)
    B, _ = s2.whiten_states(E, p)
    assert s2.measure_R(A, B, p) < 1e-9  # same optimum up to a rotation of the basis


def test_predictions_are_deterministic_and_null_for_mlp():
    """Two evaluations of two cells give identical entries; MLP cells carry null predictions."""
    cells = s2b.study2b_cells()
    for i in (0, 8):
        ws, spec = cells[i]
        a = s2b.predict_cell(ws, spec, i, draws=20)
        b = s2b.predict_cell(ws, spec, i, draws=20)
        assert json.dumps(a) == json.dumps(b) and a["R_pred_AB"] is not None
    ws, spec = cells[156]
    e = s2b.predict_cell(ws, spec, 156)
    assert e["encoder"] == "mlp" and e["R_pred_AB"] is None and e["loss_opt_A"] is None
    summary = predict.summarize([a, e])
    assert summary["secondary"] == 1 and summary["primary"] == 1


def test_cli_refuses_without_env_and_with_placeholder_hash(tmp_path, monkeypatch):
    """``--run`` exits 2 without the environment variable and while the hash is a placeholder."""
    pred = tmp_path / "p.json"
    pred.write_text("{}")
    argv = ["--run", "--out", str(tmp_path / "o"), "--predictions", str(pred)]
    monkeypatch.delenv(s2b.RUN_ENV, raising=False)
    assert s2b.main(argv) == 2
    monkeypatch.setenv(s2b.RUN_ENV, "1")
    prereg = tmp_path / "prereg.md"
    prereg.write_text("- Predictions: `x.json`, SHA-256 `<filled before timestamping>`.\n")
    monkeypatch.setattr(s2b, "PREREG_PATH", prereg)
    assert s2b.registered_predictions_hash() is None
    assert s2b.main(argv) == 2
    prereg.write_text(f"- Predictions: `x.json`, SHA-256 `{'a' * 64}`.\n")
    assert s2b.registered_predictions_hash() == "a" * 64
    assert s2b.main(argv) == 2  # file hash differs
    assert not (tmp_path / "o").exists() or not list((tmp_path / "o").iterdir())
    assert s2b.main(["--smoke", "--out", str(s2b.REGISTERED_OUT / "x")]) == 2
    assert s2b.main([*argv, "--shard", "3/2"]) == 2


def test_parallel_launcher_builds_shards_and_refuses_without_the_environment(monkeypatch, tmp_path):
    """The launcher emits one command per shard and exits 2 without the environment variable."""
    cmds = parallel.shard_commands(tmp_path, tmp_path / "p.json", 3)
    assert len(cmds) == 3 and cmds[2][cmds[2].index("--shard") + 1] == "2/3"
    monkeypatch.delenv(parallel.RUN_ENV, raising=False)
    assert parallel.main(["--out", str(tmp_path / "o")]) == 2


def test_smoke_cell_runs_and_writes_a_valid_record(tmp_path):
    """A 50-step run on a tiny off-registration cell finishes and round-trips as JSON."""
    spec = s2.CellSpec(12, 3, "class", 0.2, "twin", "linear", 0.5)
    entry = s2b.predict_cell(9001, spec, 1000, draws=5)
    rec = s2b.run_cell_2b(9001, spec, 1000, entry, pairs=range(900, 902), steps=50)
    path = tmp_path / s2b.cell_file(9001, spec)
    s2.write_atomic(path, rec)
    back = json.loads(path.read_text())
    assert len(back["R_AB"]) == len(back["R_AAprime"]) == 2 and back["eval_seed"] == 9000
    assert back["dtype"] == "float64" and back["device"] == "cpu"
    assert len(back["pair_converged"]) == 2 and len(back["pair_plateau"]) == 2
    assert back["init_seeds"] == [2800, 2802, 2801, 2803, 2900, 2901]
    assert np.isfinite(back["R_AB"]).all() and back["steps"] == 50
    assert back["stream_order"].startswith("A, B")
    mlp = s2.CellSpec(12, 3, "same", 0.0, "independent", "mlp", 0.5)
    rec2 = s2b.run_cell_2b(9001, mlp, 1001, s2b.predict_cell(9001, mlp, 1001), range(900, 901), 50)
    assert rec2["pair_converged"] is None and rec2["convergence_criterion"] == "not_assessed"
    assert s2.WORLD_SEED == 2026


def _fake_predictions() -> dict:
    """Build a synthetic predictions document with informative cells and controls.

    Returns
    -------
    dict
        Document with the 156 decision and descriptive cell entries and 4 secondary entries.
    """
    cells = []
    for i, (ws, spec) in enumerate(s2b.study2b_cells()):
        informative = spec.arm == "independent" and spec.sigma == 0.5
        cells.append(
            {
                "world_seed": ws,
                "cell_id": spec.cell_id,
                "index": i,
                "role": s2b.cell_role(spec),
                "R_pred_AB": (0.1 * (1 + ws % 3) if informative else 0.0005)
                if spec.encoder == "linear" else None,
                "R_pred_AAprime": 0.001 if spec.encoder == "linear" else None,
            }
        )  # fmt: skip
    return {"cells": cells}


def _fake_results(preds: dict, shift: float = 0.0) -> dict:
    """Build results that equal the predictions plus ``shift``.

    Parameters
    ----------
    preds : dict
        Output of :func:`_fake_predictions`.
    shift : float, optional
        Added to every measured R(A-B).

    Returns
    -------
    dict
        Mapping ``(world_seed, cell_id)`` to a result record.
    """
    out = {}
    for e in preds["cells"]:
        if e["role"] == "secondary":
            continue
        out[(e["world_seed"], e["cell_id"])] = {
            "world_seed": e["world_seed"],
            "cell_id": e["cell_id"],
            "R_AB": [e["R_pred_AB"] + shift] * 20,
            "R_AAprime": [e["R_pred_AAprime"]] * 20,
            "pair_converged": [True] * 20,
        }
    return out


def test_decision_rules_on_synthetic_results():
    """Verified, partial, refuted and incomplete outcomes follow section 5."""
    preds = _fake_predictions()
    res = _fake_results(preds)
    d = decide.decide(preds, res)
    assert d["verdict"] == "formula_verified"
    assert d["n_informative"] == 48 and d["n_negative_controls"] == 84
    assert len(d["descriptive_cells_not_counted"]) == 24 and d["fraction_formula_beats_null"] == 1.0
    bad = _fake_results(preds, shift=0.2)
    assert decide.decide(preds, bad)["verdict"] == "training_does_not_reach_predicted_optimum"
    res2 = _fake_results(preds)
    keys = [k for k in res2 if res2[k]["R_AB"][0] >= 0.1][:8]  # 8 of 48 informative cells fail
    for k in keys:
        res2[k]["pair_converged"] = [False] * 20
    assert decide.decide(preds, res2)["verdict"] == "partial"
    res3 = _fake_results(preds)
    del res3[next(iter(res3))]
    inc = decide.decide(preds, res3)
    assert inc["verdict"] == "incomplete" and len(inc["missing_cells"]) == 1
    assert decide.tolerance(0.0) == 0.003 and decide.tolerance(0.2) == pytest.approx(0.01)
