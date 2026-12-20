# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Apply the registered decision rules of Study 2b to a result directory.

Summary
-------
Reads the 156 decision and descriptive cell results of Study 2b and the frozen predictions, and
applies section 5 of ``data/STUDY2B-PREREGISTRATION.md``: informative cells and negative controls,
the confirmation rule, the null comparator and the verdict.

Purpose
-------
Fix the decision procedure in code before any registered result exists, so the verdict cannot
depend on the data.

Inputs
------
``--results``: directory of per-cell JSON results written by ``lantern.study2b --run``.
``--predictions``: ``data/study2b_predictions.json``.

Outputs
-------
``--out`` (default ``output/study2b/decision.json``): verdict, counts, per-cell outcome of the
decision cells, and the descriptive and secondary cells reported separately (never counted).
Exit code 0 whatever the verdict; 1 if the grid is incomplete (verdict ``incomplete``).

How to run
----------
``uv run --project . --python 3.12 python scripts/study2b_decide.py --results <dir>``

Status
------
Registered decision procedure (Study 2b), written before any registered cell ran.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
Choice: the null comparator counts the formula as better only when its absolute error is strictly
smaller than the error of the three-world mean prediction. Controls with no cells make the
control condition vacuously true (reported as ``null`` fractions).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from lantern import study2b  # noqa: E402

N_PAIRS = 20
MIN_CONVERGED = 19
ABS_TOL = 0.003
REL_TOL = 0.05
NULL_WIN_FRACTION = 0.8
VERIFIED_FRACTION = 0.9
REFUTED_BELOW = 0.75


def tolerance(pred: float) -> float:
    """Return the confirmation tolerance ``max(0.003, 0.05 * pred)``.

    Parameters
    ----------
    pred : float
        Predicted R.

    Returns
    -------
    float
        Tolerance.
    """
    return max(ABS_TOL, REL_TOL * pred)


def evaluate_cell(rec: dict, entry: dict) -> dict:
    """Evaluate one decision cell against its prediction (section 5).

    Parameters
    ----------
    rec : dict
        Result record from ``lantern.study2b.run_cell_2b``.
    entry : dict
        Prediction entry of the same cell.

    Returns
    -------
    dict
        Converged pair count, medians, errors and the ``confirms`` flag (False if anything is
        missing or NaN).
    """
    R_ab, R_aa, conv = rec["R_AB"], rec["R_AAprime"], rec["pair_converged"]
    ok_shape = conv is not None and len(conv) == len(R_ab) == len(R_aa) == N_PAIRS
    med_ab, med_aa = float(np.median(R_ab)), float(np.median(R_aa))
    err_ab = abs(med_ab - entry["R_pred_AB"])
    err_aa = abs(med_aa - entry["R_pred_AAprime"])
    n_conv = int(sum(conv)) if ok_shape else 0
    confirms = bool(
        ok_shape
        and n_conv >= MIN_CONVERGED
        and err_ab <= tolerance(entry["R_pred_AB"])
        and err_aa <= tolerance(entry["R_pred_AAprime"])
    )
    return {
        "world_seed": entry["world_seed"],
        "cell_id": entry["cell_id"],
        "converged_pairs": n_conv,
        "median_R_AB": med_ab,
        "R_pred_AB": entry["R_pred_AB"],
        "error_AB": err_ab,
        "median_R_AAprime": med_aa,
        "R_pred_AAprime": entry["R_pred_AAprime"],
        "error_AAprime": err_aa,
        "confirms": confirms,
    }


def _fraction(flags: list[bool]) -> float | None:
    """Return the share of true flags, or None for an empty list.

    Parameters
    ----------
    flags : list of bool
        Flags.

    Returns
    -------
    float or None
        Share, or ``None`` if empty.
    """
    return sum(flags) / len(flags) if flags else None


def decide(predictions: dict, results: dict) -> dict:
    """Apply the registered rules.

    Parameters
    ----------
    predictions : dict
        Parsed predictions file (``cells`` list).
    results : dict
        Mapping ``(world_seed, cell_id)`` to the result record.

    Returns
    -------
    dict
        Decision record; ``verdict`` is ``incomplete`` if any of the 156 decision and
        descriptive cells has no result.
    """
    entries = predictions["cells"]
    required = [e for e in entries if e["role"] in ("primary", "descriptive")]
    missing = [
        f"w{e['world_seed']}_{e['cell_id']}"
        for e in required
        if (e["world_seed"], e["cell_id"]) not in results
    ]
    secondary = [
        {
            "world_seed": e["world_seed"],
            "cell_id": e["cell_id"],
            "present": (e["world_seed"], e["cell_id"]) in results,
        }
        for e in entries
        if e["role"] == "secondary"
    ]
    if missing:
        return {"verdict": "incomplete", "missing_cells": missing, "n_required": len(required)}
    primary = [e for e in entries if e["role"] == "primary"]
    by_type: dict[str, list[float]] = {}
    for e in primary:
        by_type.setdefault(e["cell_id"], []).append(e["R_pred_AB"])
    null_pred = {cid: float(np.mean(v)) for cid, v in by_type.items()}
    informative, controls, null_wins = [], [], []
    for e in primary:
        out = evaluate_cell(results[(e["world_seed"], e["cell_id"])], e)
        if e["R_pred_AB"] >= study2b.INFORMATIVE_MIN_R:
            out["error_null_AB"] = abs(out["median_R_AB"] - null_pred[e["cell_id"]])
            out["formula_beats_null"] = bool(out["error_AB"] < out["error_null_AB"])
            null_wins.append(out["formula_beats_null"])
            informative.append(out)
        else:
            controls.append(out)
    f_inf = _fraction([c["confirms"] for c in informative])
    f_ctl = _fraction([c["confirms"] for c in controls])
    f_null = _fraction(null_wins)
    null_ok = f_null is not None and f_null >= NULL_WIN_FRACTION
    if f_inf is None:
        verdict = "partial"
    elif f_inf >= VERIFIED_FRACTION and (f_ctl is None or f_ctl >= VERIFIED_FRACTION) and null_ok:
        verdict = "formula_verified"
    elif f_inf < REFUTED_BELOW:
        verdict = "training_does_not_reach_predicted_optimum"
    else:
        verdict = "partial"
    descriptive = [
        evaluate_cell(results[(e["world_seed"], e["cell_id"])], e)
        for e in entries
        if e["role"] == "descriptive"
    ]
    secondary_cells = []
    for s in secondary:
        rec = results.get((s["world_seed"], s["cell_id"]))
        secondary_cells.append(
            {
                **s,
                "R_AB": None if rec is None else rec["R_AB"],
                "R_AAprime": None if rec is None else rec["R_AAprime"],
                "pair_plateau": None if rec is None else rec["pair_plateau"],
            }
        )
    return {
        "verdict": verdict,
        "n_informative": len(informative),
        "n_negative_controls": len(controls),
        "fraction_informative_confirming": f_inf,
        "fraction_controls_confirming": f_ctl,
        "fraction_formula_beats_null": f_null,
        "null_comparator_holds": null_ok,
        "informative_cells": informative,
        "negative_control_cells": controls,
        "descriptive_cells_not_counted": descriptive,
        "secondary_mlp_cells_not_counted": secondary_cells,
    }


def main(argv: list[str] | None = None) -> int:
    """Load the results, decide and write the decision JSON.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 if a verdict was reached, 1 if the grid is incomplete.
    """
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--predictions", type=Path, default=ROOT / "data" / "study2b_predictions.json")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "study2b" / "decision.json")
    args = ap.parse_args(argv)
    predictions = json.loads(args.predictions.read_text())
    results = {}
    for path in sorted(args.results.glob("w*_n*.json")):
        rec = json.loads(path.read_text())
        results[(rec["world_seed"], rec["cell_id"])] = rec
    decision = decide(predictions, results)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(decision, indent=1) + "\n")
    print(f"verdict: {decision['verdict']}")
    return 1 if decision["verdict"] == "incomplete" else 0


if __name__ == "__main__":
    sys.exit(main())
