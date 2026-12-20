# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the Study 2 decision procedure on synthetic result directories.

Summary
-------
Builds fake cell results (no training) and checks that ``scripts/study2_decide.py`` applies
P2.1, P2.3 and P2.2 as written in the pre-registration and Amendments 1 and 2.

Purpose
-------
Show, before any registered result exists, that the verdict depends only on the registered
rules: pass, fail and undecidable cases.

Inputs
------
None (synthetic records).

Outputs
-------
Pass/fail per case.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_study2_decide.py``

Status
------
Registered (Study 2 decision procedure).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import importlib.util
import json
from dataclasses import asdict
from pathlib import Path

from lantern import study2 as s2

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "study2_decide", ROOT / "scripts" / "study2_decide.py"
)
decide_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(decide_mod)

TABLES = [
    {"rank_tol_1e-6": 1, "rank_tol_1e-10": 1, "condition_top_Z_minus_1": 1.0, "n_states": 1}
] * 2


def _record(spec: s2.CellSpec, passing_pairs: int = 20, converged: bool = True) -> dict:
    """Build a synthetic cell result.

    Parameters
    ----------
    spec : lantern.study2.CellSpec
        The cell.
    passing_pairs : int, optional
        Number of pairs with R below the threshold.
    converged : bool, optional
        Whether every pair converged.

    Returns
    -------
    dict
        A record with the fields the decision procedure reads.
    """
    R = [0.001] * passing_pairs + [0.3] * (20 - passing_pairs)
    return {
        "cell": asdict(spec),
        "R_primary": R,
        "pair_converged": [converged] * 20,
        "rendering_tables": TABLES,
    }


def _write_grid(tmp_path: Path, overrides=None, skip=None) -> Path:
    """Write a synthetic grid where every cell passes unless overridden.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Target directory.
    overrides : callable, optional
        ``overrides(spec) -> dict`` of keyword arguments for :func:`_record`, or None.
    skip : callable, optional
        ``skip(spec) -> bool``: leave the cell out.

    Returns
    -------
    pathlib.Path
        The directory.
    """
    for spec in s2.grid_cells():
        if skip is not None and skip(spec):
            continue
        kwargs = (overrides(spec) if overrides else None) or {}
        (tmp_path / f"{spec.cell_id}.json").write_text(json.dumps(_record(spec, **kwargs)))
    return tmp_path


def _is_p22(spec: s2.CellSpec) -> bool:
    """Return whether a cell is a P2.2 cell (kernels i-ii, k in {4, 8}, sigma > 0, shared MLP).

    Parameters
    ----------
    spec : lantern.study2.CellSpec
        The cell.

    Returns
    -------
    bool
        True for P2.2 cells.
    """
    return (
        spec.kernel in ("same", "dirichlet")
        and spec.k in (4, 8)
        and spec.sigma > 0
        and spec.arm == "shared"
        and spec.encoder == "mlp"
    )


def test_cell_pass_rule_is_19_of_20_converged_with_R_below_005():
    """Frozen rule: at least 19 of 20 pairs with R < 0.05; unconverged or NaN pairs fail."""
    spec = s2.grid_cells()[0]
    assert decide_mod.cell_passes(_record(spec, 20))
    assert decide_mod.cell_passes(_record(spec, 19))
    assert not decide_mod.cell_passes(_record(spec, 18))
    assert not decide_mod.cell_passes(_record(spec, 20, converged=False))
    nan = _record(spec, 20)
    nan["R_primary"][0] = float("nan")
    nan["R_primary"][1] = float("nan")
    assert not decide_mod.cell_passes(nan)
    short = _record(spec, 20)
    short["R_primary"] = short["R_primary"][:19]
    assert not decide_mod.cell_passes(short)


def test_all_controls_valid_and_p22_cells_passing_gives_does_not_bite(tmp_path):
    """P2.2: valid controls and every counted cell passing give 'does not bite'."""
    out = decide_mod.decide(_write_grid(tmp_path))
    assert out["complete"] and out["p22_counted"] == 16
    assert out["p22_pass_fraction"] == 1.0
    assert out["p22_verdict"] == decide_mod.VERDICT_BITES_NOT


def test_all_p22_cells_failing_gives_inductive_bias_does_not_restore(tmp_path):
    """P2.2: with valid controls and every counted cell failing, the other verdict is stated."""
    grid = _write_grid(tmp_path, lambda s: {"passing_pairs": 0} if _is_p22(s) else None)
    out = decide_mod.decide(grid)
    assert out["p22_pass_fraction"] == 0.0
    assert out["p22_verdict"] == decide_mod.VERDICT_BITES


def test_eighty_percent_threshold_is_inclusive(tmp_path):
    """P2.2: 13 of 16 counted cells (81%) pass the 80% rule, 12 of 16 (75%) do not."""
    p22 = [s for s in s2.grid_cells() if _is_p22(s)]
    for passing, verdict in ((13, decide_mod.VERDICT_BITES_NOT), (12, decide_mod.VERDICT_BITES)):
        failing = {s.cell_id for s in p22[passing:]}
        sub = tmp_path / f"p{passing}"
        sub.mkdir()
        grid = _write_grid(
            sub, lambda s, f=failing: {"passing_pairs": 0} if s.cell_id in f else None
        )
        assert decide_mod.decide(grid)["p22_verdict"] == verdict
    exactly = {s.cell_id for s in p22[8:]}  # 8 of 16 pass: 50%
    assert len(exactly) == 8


def test_failed_control_makes_only_that_combination_faulty_and_uncounts_its_p22_cells(tmp_path):
    """Amendment 2.4: a failing P2.1 cell at |Z| = 90 shared MLP uncounts that size."""
    bad = lambda s: (  # noqa: E731
        {"passing_pairs": 0}
        if (s.n, s.arm, s.encoder, s.kernel, s.k) == (90, "shared", "mlp", "class", 8)
        and s.w == 0.2
        else None
    )
    out = decide_mod.decide(_write_grid(tmp_path, bad))
    assert out["combinations"]["90|shared|mlp"]["status"] == "faulty"
    assert out["combinations"]["90|shared|linear"]["status"] == "valid"
    assert out["combinations"]["45|shared|mlp"]["status"] == "valid"
    assert out["p22_counted"] == 8
    assert all(c["counted"] for c in out["p22_cells"] if c["cell"].startswith("n45_"))
    assert out["p22_verdict"] == decide_mod.VERDICT_BITES_NOT


def test_failed_p23_cell_makes_combination_faulty(tmp_path):
    """Amendment 1.3 and 2.4: a failing P2.3 control makes that combination faulty."""
    bad = lambda s: (  # noqa: E731
        {"passing_pairs": 0}
        if (s.n, s.arm, s.encoder, s.kernel, s.k, s.sigma) == (45, "shared", "mlp", "same", 44, 0.0)
        else None
    )
    out = decide_mod.decide(_write_grid(tmp_path, bad))
    failing = out["combinations"]["45|shared|mlp"]["failing_cells"]
    assert [f["rule"] for f in failing] == ["P2.3"]
    assert out["p22_counted"] == 8


def test_no_counted_cell_is_undecidable_never_passed_or_failed(tmp_path):
    """Amendment 2.4: with both shared-MLP combinations faulty, P2.2 is undecidable."""
    bad = lambda s: (  # noqa: E731
        {"passing_pairs": 0}
        if (s.arm, s.encoder, s.kernel, s.k, s.w) == ("shared", "mlp", "class", 4, 0.5)
        else None
    )
    out = decide_mod.decide(_write_grid(tmp_path, bad))
    assert out["p22_counted"] == 0 and out["p22_pass_fraction"] is None
    assert out["p22_verdict"] == "undecidable"


def test_incomplete_grid_is_reported_not_decided(tmp_path):
    """A grid with missing cells yields verdict 'incomplete' and a non-zero exit code."""
    first = s2.grid_cells()[0].cell_id
    grid = _write_grid(tmp_path, skip=lambda s: s.cell_id == first)
    out_file = tmp_path / "decision" / "decision.json"
    code = decide_mod.main(["--grid-dir", str(grid), "--out", str(out_file)])
    out = json.loads(out_file.read_text())
    assert code == 1 and not out["complete"] and out["missing_cells"] == [first]
    assert out["p22_verdict"] == "incomplete"


def test_unconverged_cells_count_as_failures_in_p22(tmp_path):
    """Frozen rule: unconverged runs count as failures in P2.2 as well."""
    grid = _write_grid(tmp_path, lambda s: {"converged": False} if _is_p22(s) else None)
    out = decide_mod.decide(grid)
    assert out["p22_pass_fraction"] == 0.0 and out["p22_verdict"] == decide_mod.VERDICT_BITES
