# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Apply the registered decision rules of Study 2 to a grid output directory.

Summary
-------
Reads the 288 cell results of the registered grid and applies P2.1, P2.3 and P2.2 exactly as
written in ``data/PREREGISTRATION.md`` and Amendments 1 and 2, then writes the decision.

Purpose
-------
Fix the decision procedure in code before any registered result exists, so the verdict cannot
depend on the data.

Inputs
------
``--grid-dir``: directory of per-cell JSON results written by ``lantern.study2 --grid``.

Outputs
-------
``output/study2/decision.json`` (or ``--out``): per (|Z|, arm, encoder) validity of the
control cells, rendering rank and condition number, the P2.2 counted cells, pass fraction and
verdict. Exit code 0 whatever the verdict; 1 if the directory is incomplete.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study2_decide.py --grid-dir <dir>``

Status
------
Registered decision procedure (Study 2; Amendments 1 and 2).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
A cell passes if at least 19 of its 20 pairs have ``R < 0.05`` AND both encoders of the pair
converged (frozen text: unconverged or NaN runs count as failures). The 80% rule of P2.2 is
applied to the pooled counted cells of both sizes (Amendment 2.4: "the counted cells").
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from lantern import study2 as s2

ROOT = Path(__file__).resolve().parents[1]
R_THRESHOLD = 0.05
MIN_PASSING_PAIRS = 19
N_PAIRS = 20
P22_PASS_FRACTION = 0.8
SIZES = (45, 90)
VERDICT_BITES_NOT = "li_objection_right_but_does_not_bite_in_practice"
VERDICT_BITES = "inductive_bias_does_not_restore_uniqueness"


def cell_passes(rec: dict) -> bool:
    """Decide whether one cell passes (at least 19 of 20 pairs converged with R < 0.05).

    Parameters
    ----------
    rec : dict
        A cell result from ``lantern.study2.run_cell``.

    Returns
    -------
    bool
        True if the cell passes. NaN values, unconverged pairs and short pair lists fail.
    """
    R, conv = rec["R_primary"], rec["pair_converged"]
    if len(R) != N_PAIRS or len(conv) != N_PAIRS:
        return False
    good = sum(
        1 for r, c in zip(R, conv, strict=True) if c and math.isfinite(r) and r < R_THRESHOLD
    )
    return good >= MIN_PASSING_PAIRS


def load_cells(grid_dir: Path) -> dict[tuple, dict]:
    """Load every cell result in a directory, keyed by cell parameters.

    Parameters
    ----------
    grid_dir : pathlib.Path
        Directory with one ``*.json`` per cell (temporary ``*.tmp`` files are ignored).

    Returns
    -------
    dict
        ``(n, k, kernel, w, arm, encoder, sigma) -> record``.
    """
    cells = {}
    for f in sorted(grid_dir.glob("*.json")):
        rec = json.loads(f.read_text())
        c = rec["cell"]
        cells[(c["n"], c["k"], c["kernel"], c["w"], c["arm"], c["encoder"], c["sigma"])] = rec
    return cells


def _key(spec: s2.CellSpec) -> tuple:
    """Return the lookup key of a registered cell.

    Parameters
    ----------
    spec : lantern.study2.CellSpec
        The cell.

    Returns
    -------
    tuple
        ``(n, k, kernel, w, arm, encoder, sigma)``.
    """
    return (spec.n, spec.k, spec.kernel, spec.w, spec.arm, spec.encoder, spec.sigma)


def decide(grid_dir: Path) -> dict:
    """Apply P2.1, P2.3 and P2.2 (Amendments 1 and 2) to a grid output directory.

    Parameters
    ----------
    grid_dir : pathlib.Path
        Directory of cell results.

    Returns
    -------
    dict
        The decision record (see the module docstring).
    """
    cells = load_cells(grid_dir)
    registered = s2.grid_cells()
    missing = [c.cell_id for c in registered if _key(c) not in cells]
    complete = not missing
    by_key = {_key(c): c for c in registered}
    combos = {}
    for n in SIZES:
        for arm in s2.ARMS:
            for enc in s2.ENCODERS:
                combos[(n, arm, enc)] = _combo(n, arm, enc, cells, by_key)
    # P2.2: kernels i-ii, k in {4, 8}, sigma in {0.1, 0.5}, shared arm, MLP.
    p22 = []
    for n in SIZES:
        valid = combos[(n, "shared", "mlp")]["status"] == "valid"
        for kern in ("same", "dirichlet"):
            for k in (4, 8):
                for sigma in (0.1, 0.5):
                    key = (n, k, kern, 0.0, "shared", "mlp", sigma)
                    rec = cells.get(key)
                    p22.append(
                        {
                            "cell": by_key[key].cell_id,
                            "counted": valid,
                            "present": rec is not None,
                            "passes": None if rec is None else cell_passes(rec),
                        }
                    )
    counted = [c for c in p22 if c["counted"]]
    if not complete:
        verdict, fraction = "incomplete", None
    elif not counted:
        verdict, fraction = "undecidable", None
    else:
        fraction = sum(1 for c in counted if c["passes"]) / len(counted)
        verdict = VERDICT_BITES_NOT if fraction >= P22_PASS_FRACTION else VERDICT_BITES
    return {
        "complete": complete,
        "missing_cells": missing,
        "combinations": {f"{n}|{arm}|{enc}": v for (n, arm, enc), v in combos.items()},
        "p22_cells": p22,
        "p22_counted": len(counted),
        "p22_pass_fraction": fraction,
        "p22_threshold": P22_PASS_FRACTION,
        "p22_verdict": verdict,
        "independent_arm_sanity_pass_fraction": _sanity_fraction(cells, by_key),
        "rule": {"R_below": R_THRESHOLD, "min_passing_pairs": MIN_PASSING_PAIRS, "pairs": N_PAIRS},
    }


def _combo(n: int, arm: str, enc: str, cells: dict, by_key: dict) -> dict:
    """Evaluate P2.1 and P2.3 for one (|Z|, arm, encoder) combination (Amendment 2.4).

    Parameters
    ----------
    n : int
        Number of states.
    arm, enc : str
        Rendering arm and encoder.
    cells : dict
        Loaded results.
    by_key : dict
        Registered cell specs by key.

    Returns
    -------
    dict
        ``status`` (valid, faulty, incomplete), failing cells, and the rendering rank and
        condition number of the arm's tables.
    """
    p21 = [
        (n, k, "class", w, arm, enc, sig) for k in (4, 8) for w in (0.2, 0.5) for sig in s2.SIGMAS
    ]
    p23 = [(n, n - 1, kern, 0.0, arm, enc, 0.0) for kern in ("same", "dirichlet")]
    failing, absent = [], []
    for rule, keys in (("P2.1", p21), ("P2.3", p23)):
        for key in keys:
            if key not in cells:
                absent.append(by_key[key].cell_id)
            elif not cell_passes(cells[key]):
                failing.append({"rule": rule, "cell": by_key[key].cell_id})
    any_rec = next((cells[k] for k in p21 + p23 if k in cells), None)
    status = "faulty" if failing else ("incomplete" if absent else "valid")
    return {
        "status": status,
        "failing_cells": failing,
        "absent_cells": absent,
        "rendering_tables": None if any_rec is None else any_rec["rendering_tables"],
    }


def _sanity_fraction(cells: dict, by_key: dict) -> float | None:
    """Pass fraction of the independent-arm MLP P2.2 cells (reported, never decisive).

    Parameters
    ----------
    cells : dict
        Loaded results.
    by_key : dict
        Registered cell specs by key.

    Returns
    -------
    float or None
        Fraction of passing cells among those present, or None if there are none.
    """
    recs = [
        cells[(n, k, kern, 0.0, "independent", "mlp", sig)]
        for n in SIZES
        for kern in ("same", "dirichlet")
        for k in (4, 8)
        for sig in (0.1, 0.5)
        if (n, k, kern, 0.0, "independent", "mlp", sig) in cells
    ]
    return sum(cell_passes(r) for r in recs) / len(recs) if recs else None


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 if the grid is complete, 1 otherwise.
    """
    ap = argparse.ArgumentParser(description="Apply the Study 2 decision rules.")
    ap.add_argument("--grid-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "study2" / "decision.json")
    args = ap.parse_args(argv)
    result = decide(args.grid_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(f"complete={result['complete']} verdict={result['p22_verdict']}")
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
