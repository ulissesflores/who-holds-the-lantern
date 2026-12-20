# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Apply the registered decision rules of Study 2c to a result directory.

Summary
-------
Reads the 42 cell records of Study 2c and the frozen predictions, computes the corrected values
of section 3 per pair (then the median over pairs), and applies section 6 of
``data/STUDY2C-PREREGISTRATION.md`` to H1-H5.

Purpose
-------
Fix the decision procedure in code before any registered result exists, so the verdicts cannot
depend on the data.

Inputs
------
``--results``: directory of per-cell JSON results written by ``lantern.study2c --run``.
``--predictions``: ``data/study2c_predictions.json``.

Outputs
-------
``--out`` (default ``output/study2c/decision.json``): one verdict per hypothesis
(``confirmed``, ``partial``, ``refuted`` or ``not testable``) with the per-cell and per-world
evidence, the cells and worlds that were not assessable, the NaN pair counts, the corrected medians
of every cell and the descriptive disattenuated medians. Exit code 0 whatever the verdicts; 1 if a
cell is missing (``incomplete``); 2 if the integrity check refuses the inputs (nothing is written).

How to run
----------
``uv run --project . --python 3.12 python scripts/study2c_decide.py --results <dir>``

Status
------
Registered decision procedure (Study 2c), written before any registered cell ran.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
Choice: medians over pairs use the finite pairs only; the dropped pairs are counted and reported.
A required median with no finite pair makes its cell or world not assessable (reported, removed
from that hypothesis's denominator). Choice: the null pool of H1 is built from the frozen
predictions, so a cell whose data are not assessable still contributes its prediction to the pools
of the other cells. Choice: a fraction whose denominator is empty is undefined; an undefined
fraction cannot confirm and cannot refute. Choice: H1 is ``not testable`` when no band fit cell or
no band cross-modal cell is assessable; H2, H3, H4 and H5 are ``not testable`` when no world is
assessable (for H2, assessable and meeting the premise). Choice: H2 needs ``sigma_c`` of modality
A for its second condition; without it the world fails that condition and stays assessable. Choice:
the existence of a discriminating cell is read from the frozen flags, not from the data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from lantern import study2 as s2  # noqa: E402
from lantern import study2c  # noqa: E402
from lantern.study2b import registered_predictions_hash  # noqa: E402

FIT_MAX = 0.05
CROSS_ABS_TOL = 0.05
CROSS_REL_TOL = 0.1
H1_CONFIRM_FRACTION = 0.8
H1_REFUTE_BELOW = 0.5
H2_PREMISE_GAP = 0.005
H2_AA_MAX = 0.05
H2_CONT_MAX = 0.05
H2_B90_MIN = 0.8
H3_CONFIRM = 0.3
H3_REFUTE = 0.1
H4_MARGIN = 0.05
H5_MARGIN = 0.03
H4_CONFIRM_WORLDS = 2
H5_CONFIRM_WORLDS = 4
H5_REFUTE_WORLDS = 1


def _fin(x) -> bool:
    """Return whether a value is a finite number (``None`` and NaN are not).

    Parameters
    ----------
    x : float or None
        Value.

    Returns
    -------
    bool
        True for a finite number.
    """
    return x is not None and bool(np.isfinite(x))


def _med(x) -> float:
    """Return the median of the finite values (NaN if there is none).

    Parameters
    ----------
    x : array-like
        Values.

    Returns
    -------
    float
        Median over the finite entries, or NaN.
    """
    a = np.asarray(x, dtype=float)
    a = a[np.isfinite(a)]
    return float(np.median(a)) if a.size else float("nan")


def disattenuate(r, floor_x, floor_y) -> np.ndarray:
    """Return ``1 - (1 - R) / sqrt((1 - floor_X)(1 - floor_Y))`` per pair (descriptive only).

    Parameters
    ----------
    r, floor_x, floor_y : array-like
        ``R`` between two streams and the two evaluation floors, per pair.

    Returns
    -------
    numpy.ndarray
        The disattenuated values; NaN where the product of ``1 - floor`` is not positive.
    """
    r, fx, fy = (np.asarray(v, dtype=float) for v in (r, floor_x, floor_y))
    prod = (1.0 - fx) * (1.0 - fy)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(prod > 0, 1.0 - (1.0 - r) / np.sqrt(np.where(prod > 0, prod, 1.0)), np.nan)


def cell_stats(rec: dict) -> dict:
    """Compute the corrected medians of one cell record (section 3).

    ``R_c(X-Y) = R(X-Y) - (floor_X + floor_Y) / 2`` per pair, and for a comparison of stream A
    with a fixed target ``R_target,c = R_target - floor_A / 2`` (fit, continuation, principal
    components), then the median over the finite pairs. ``R_fit`` of a B stream is corrected by
    its own floor and is descriptive. The disattenuated medians are descriptive.

    Parameters
    ----------
    rec : dict
        Record from ``lantern.study2c.run_cell_2c``.

    Returns
    -------
    dict
        ``R_AAprime_c``, ``R_AB_c`` (per other modality), ``R_fit_c``, ``R_cont_c`` (or ``None``),
        ``R_PCA_c``, ``R_fit_B_c``, ``disattenuated`` (``AAprime`` and per-B ``AB``), ``dropped``
        (non-finite pairs per measure) and ``nan_pairs``.
    """
    fl = {k: np.asarray(v, dtype=float) for k, v in rec["floor"].items()}
    dropped: dict[str, int] = {}

    def med(name: str, values) -> float:
        """Median of the finite pairs, recording how many pairs were dropped."""
        a = np.asarray(values, dtype=float)
        dropped[name] = int((~np.isfinite(a)).sum())
        return _med(a)

    def vs_target(name: str, key: str):
        """Corrected median of a comparison with a frozen target (``None`` if absent)."""
        v = rec.get(key)
        return None if v is None else med(name, np.asarray(v, dtype=float) - fl["A"] / 2)

    r_ab = {b: np.asarray(v, dtype=float) for b, v in rec["R_AB"].items()}
    r_aa = np.asarray(rec["R_AAprime"], dtype=float)
    return {
        "R_AAprime_c": med("R_AAprime", r_aa - (fl["A"] + fl["Ap"]) / 2),
        "R_AB_c": {b: med(f"R_AB:{b}", v - (fl["A"] + fl[b]) / 2) for b, v in r_ab.items()},
        "R_fit_c": vs_target("R_fit", "R_fit"),
        "R_cont_c": vs_target("R_cont", "R_cont"),
        "R_PCA_c": vs_target("R_PCA", "R_PCA"),
        "R_fit_B_c": {
            b: med(f"R_fit_B:{b}", np.asarray(v, dtype=float) - fl[b] / 2)
            for b, v in (rec.get("R_fit_B") or {}).items()
        },
        "disattenuated": {
            "AAprime": _med(disattenuate(r_aa, fl["A"], fl["Ap"])),
            "AB": {b: _med(disattenuate(v, fl["A"], fl[b])) for b, v in r_ab.items()},
        },
        "dropped": dropped,
        "nan_pairs": int(rec["nan_pairs"]),
    }


def _frac(flags: list[bool]) -> float | None:
    """Return the share of true flags, or ``None`` for an empty list.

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


def _le(a, b) -> bool:
    """Return ``a <= b`` with NaN and ``None`` counted as failing.

    Parameters
    ----------
    a, b : float or None
        Values.

    Returns
    -------
    bool
        The comparison, False when either side is missing or NaN.
    """
    return _fin(a) and _fin(b) and bool(a <= b)


def _h1_cells(preds: dict, stats: dict) -> tuple[list, list, list]:
    """Collect the band fit, band cross-modal and discriminating cells of H1 with their values.

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        ``(family, world_seed, sigma)`` to :func:`cell_stats`.

    Returns
    -------
    tuple of list
        Fit rows, cross-modal rows (with the leave-one-out null) and discrimination rows. Every
        row has ``assessable`` and ``family``.
    """
    fit, cross, disc = [], [], []
    for w in preds["worlds"]:
        for e in w["per_sigma"]:
            key = (w["family"], w["world_seed"], e["sigma"])
            st = stats[key]
            if e["modalities"]["A"]["band"]:
                v = st["R_fit_c"]
                fit.append(
                    {
                        "cell": list(key),
                        "family": w["family"],
                        "R_fit_c": v,
                        "assessable": _fin(v),
                        "confirms": _le(v, FIT_MAX),
                    }
                )
            for b, c in e["cross"].items():
                if c["band"]:
                    v = st["R_AB_c"][b]
                    cross.append(
                        {
                            "cell": list(key),
                            "family": w["family"],
                            "B": b,
                            "R_pred": c["R_pred"],
                            "R_c": v,
                            "assessable": _fin(v),
                        }
                    )
            alt = e["alternatives"]
            if alt["discriminating"]:
                applies = [a for a in ("continuation", "pca") if alt[a]["applies"]]
                vals = {"continuation": st["R_cont_c"], "pca": st["R_PCA_c"]}
                disc.append(
                    {
                        "cell": list(key),
                        "family": w["family"],
                        "applies": applies,
                        "R_fit_c": st["R_fit_c"],
                        "R_alternative_c": {a: vals[a] for a in applies},
                        "assessable": _fin(st["R_fit_c"]) and all(_fin(vals[a]) for a in applies),
                    }
                )
                disc[-1]["passes"] = bool(
                    disc[-1]["assessable"]
                    and all(st["R_fit_c"] < vals[a] for a in applies)  # strict: a tie is a loss
                )
    for c in cross:
        others = [
            d["R_pred"]
            for d in cross
            if d["family"] == c["family"] and d["B"] == c["B"] and d["cell"][1:] != c["cell"][1:]
        ]
        c["has_null"] = bool(others)
        c["null_pred"] = float(np.mean(others)) if others else None
        if c["assessable"]:
            c["error"] = abs(c["R_c"] - c["R_pred"])
            c["confirms"] = bool(c["error"] <= max(CROSS_ABS_TOL, CROSS_REL_TOL * c["R_pred"]))
            if c["has_null"]:
                c["error_null"] = abs(c["R_c"] - c["null_pred"])
                c["formula_beats_null"] = bool(c["error"] < c["error_null"])  # tie is a loss
        else:
            c["confirms"] = False
    return fit, cross, disc


def _h1_fractions(fit: list, cross: list, disc: list) -> dict:
    """Compute the H1 fractions over the assessable cells of the given rows.

    Parameters
    ----------
    fit, cross, disc : list of dict
        Rows from :func:`_h1_cells` (possibly restricted to one family).

    Returns
    -------
    dict
        Fractions (``None`` if the denominator is empty) with the denominators.
    """
    f = [r for r in fit if r["assessable"]]
    c = [r for r in cross if r["assessable"]]
    n = [r for r in c if r["has_null"]]
    d = [r for r in disc if r["assessable"]]
    return {
        "fraction_fit_confirming": _frac([r["confirms"] for r in f]),
        "fraction_cross_confirming": _frac([r["confirms"] for r in c]),
        "fraction_formula_beats_null": _frac([r["formula_beats_null"] for r in n]),
        "fraction_discrimination_passing": _frac([r["passes"] for r in d]),
        "n_fit": len(f),
        "n_cross": len(c),
        "n_null": len(n),
        "n_discriminating": len(d),
        "n_not_assessable": sum(not r["assessable"] for r in (*fit, *cross, *disc)),
    }


def decide_h1(preds: dict, stats: dict) -> dict:
    """Apply the H1 rule (fit, cross-modal, leave-one-out null and discrimination).

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        ``(family, world_seed, sigma)`` to :func:`cell_stats`.

    Returns
    -------
    dict
        ``verdict``, the fractions (overall and per family), ``any_discriminating_cell`` with a
        note when it is false, and the per-cell evidence.
    """
    fit, cross, disc = _h1_cells(preds, stats)
    tot = _h1_fractions(fit, cross, disc)
    any_disc = bool(disc)
    f_fit, f_cross = tot["fraction_fit_confirming"], tot["fraction_cross_confirming"]
    f_null, f_disc = tot["fraction_formula_beats_null"], tot["fraction_discrimination_passing"]
    conf = [f_fit, f_cross, f_null, *([f_disc] if any_disc else [])]
    refute = [f_fit, f_cross, *([f_disc] if any_disc else [])]
    if f_fit is None or f_cross is None:
        verdict = "not testable"
    elif all(v is not None and v >= H1_CONFIRM_FRACTION for v in conf):
        verdict = "confirmed"
    elif any(v is not None and v < H1_REFUTE_BELOW for v in refute):
        verdict = "refuted"
    else:
        verdict = "partial"
    return {
        "verdict": verdict,
        **tot,
        "per_family": {
            fam: _h1_fractions(
                *([r for r in rows if r["family"] == fam] for rows in (fit, cross, disc))
            )
            for fam in study2c.FAMILIES
        },
        "any_discriminating_cell": any_disc,
        "note": None
        if any_disc
        else "no discriminating band cell: H1 does not separate the operator from the "
        "rendering geometry",
        "fit_cells": fit,
        "cross_cells": cross,
        "discriminating_cells": disc,
    }


def decide_h2(preds: dict, stats: dict) -> dict:
    """Apply the H2 rule to the smooth worlds at the faithful end.

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        Cell statistics.

    Returns
    -------
    dict
        ``verdict`` and the per-world evidence (``assessable`` is False when a required median is
        not finite; such a world leaves the denominator).
    """
    worlds = []
    for w in (w for w in preds["worlds"] if w["family"] == "smooth"):
        sg = w["faithful_sigma"]
        gap = study2c.sigma_entry(w, sg)["modalities"]["A"]["gap_k"]
        sc = w["sigma_c"]["A"]
        st = stats[(w["family"], w["world_seed"], sg)]
        row = {
            "world_seed": w["world_seed"],
            "gap_k_A": gap,
            "premise": gap < H2_PREMISE_GAP,
            "sigma_c_A": sc,
            "R_AAprime_c": st["R_AAprime_c"],
            "R_cont_c": st["R_cont_c"],
            "R_AB90_c": st["R_AB_c"]["B90"],
        }
        row["assessable"] = (
            _fin(row["R_AAprime_c"])
            and (sc is None or _fin(row["R_cont_c"]))
            and _fin(row["R_AB90_c"])
        )
        row["eligible"] = bool(row["premise"] and row["assessable"])
        row["meets_first_two"] = bool(
            row["eligible"]
            and _le(row["R_AAprime_c"], H2_AA_MAX)
            and sc is not None
            and _le(row["R_cont_c"], H2_CONT_MAX)
        )
        row["passes"] = row["meets_first_two"] and _le(H2_B90_MIN, row["R_AB90_c"])
        worlds.append(row)
    if not any(r["eligible"] for r in worlds):
        verdict = "not testable"
    elif sum(r["passes"] for r in worlds) >= 2:
        verdict = "confirmed"
    elif not any(r["meets_first_two"] for r in worlds):
        verdict = "refuted"
    else:
        verdict = "partial"
    return {"verdict": verdict, "worlds": worlds}


def _unstructured_series(preds: dict, stats: dict) -> list[dict]:
    """Return R_c(A-A') at the faithful end, at sigma* and at the dark end per unstructured world.

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        Cell statistics.

    Returns
    -------
    list of dict
        One row per unstructured world.
    """
    rows = []
    for w in (w for w in preds["worlds"] if w["family"] == "unstructured"):
        key = lambda s, w=w: (w["family"], w["world_seed"], s)  # noqa: E731
        rows.append(
            {
                "world_seed": w["world_seed"],
                "sigma_star": w["sigma_star"],
                "R_faithful": stats[key(w["faithful_sigma"])]["R_AAprime_c"],
                "R_star": stats[key(w["sigma_star"])]["R_AAprime_c"],
                "R_dark": stats[key(w["dark_sigma"])]["R_AAprime_c"],
            }
        )
    return rows


def decide_h3(preds: dict, stats: dict) -> dict:
    """Apply the H3 rule (unstructured worlds, faithful end).

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        Cell statistics.

    Returns
    -------
    dict
        ``verdict`` and the per-world evidence.
    """
    rows = _unstructured_series(preds, stats)
    for r in rows:
        r["assessable"] = _fin(r["R_faithful"])
    ok = [r["R_faithful"] for r in rows if r["assessable"]]
    if not ok:
        verdict = "not testable"
    elif sum(v >= H3_CONFIRM for v in ok) >= 2:
        verdict = "confirmed"
    elif all(v <= H3_REFUTE for v in ok):
        verdict = "refuted"
    else:
        verdict = "partial"
    return {"verdict": verdict, "worlds": rows}


def decide_h4(preds: dict, stats: dict) -> dict:
    """Apply the H4 rule (inverted U in the unstructured worlds).

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        Cell statistics.

    Returns
    -------
    dict
        ``verdict`` and the per-world evidence.
    """
    rows = _unstructured_series(preds, stats)
    for r in rows:
        r["assessable"] = all(_fin(r[k]) for k in ("R_faithful", "R_star", "R_dark"))
        r["passes"] = r["assessable"] and (
            r["R_star"] + H4_MARGIN <= r["R_faithful"] and r["R_star"] + H4_MARGIN <= r["R_dark"]
        )
    n = sum(r["passes"] for r in rows)
    if not any(r["assessable"] for r in rows):
        verdict = "not testable"
    else:
        verdict = "confirmed" if n >= H4_CONFIRM_WORLDS else "refuted" if n == 0 else "partial"
    return {"verdict": verdict, "worlds": rows}


def decide_h5(preds: dict, stats: dict) -> dict:
    """Apply the H5 rule (the dark end exceeds sigma*, all six worlds).

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    stats : dict
        Cell statistics.

    Returns
    -------
    dict
        ``verdict`` and the per-world evidence.
    """
    rows = []
    for w in preds["worlds"]:
        key = lambda s, w=w: (w["family"], w["world_seed"], s)  # noqa: E731
        dark = stats[key(w["dark_sigma"])]["R_AAprime_c"]
        star = stats[key(w["sigma_star"])]["R_AAprime_c"]
        ok = _fin(dark) and _fin(star)
        rows.append(
            {
                "family": w["family"],
                "world_seed": w["world_seed"],
                "R_dark": dark,
                "R_star": star,
                "assessable": ok,
                "passes": bool(ok and star + H5_MARGIN <= dark),
            }
        )
    n = sum(r["passes"] for r in rows)
    if not any(r["assessable"] for r in rows):
        verdict = "not testable"
    else:
        verdict = (
            "confirmed"
            if n >= H5_CONFIRM_WORLDS
            else "refuted"
            if n <= H5_REFUTE_WORLDS
            else "partial"
        )
    return {"verdict": verdict, "worlds": rows}


def integrity_problems(predictions: Path, records: dict) -> list[str]:
    """List the reasons the inputs are not the registered ones (empty if they are).

    Checks that the SHA-256 of the predictions file equals the value recorded in section 8 of the
    registration, and that every record is a registered run: not smoke, 5,000 steps, pair seeds
    300-319 and 1,024 evaluation draws.

    Parameters
    ----------
    predictions : pathlib.Path
        Predictions file.
    records : dict
        ``(family, world_seed, sigma)`` to cell record.

    Returns
    -------
    list of str
        One message per problem.
    """
    problems = []
    want = registered_predictions_hash(study2c.PREREG_PATH)
    if want is None:
        problems.append("no predictions hash is recorded in section 8 of the registration")
    elif not predictions.is_file():
        problems.append(f"predictions file not found: {predictions}")
    elif hashlib.sha256(predictions.read_bytes()).hexdigest() != want:
        problems.append("predictions file differs from the SHA-256 recorded in section 8")
    for key, rec in sorted(records.items()):
        bad = [
            name
            for name, ok in (
                ("smoke", rec.get("smoke") is False),
                ("steps", rec.get("steps") == s2.STEPS),
                ("pair_seeds", rec.get("pair_seeds") == list(study2c.PAIR_SEEDS)),
                ("eval_draws", rec.get("eval_draws") == study2c.EVAL_DRAWS),
            )
            if not ok
        ]
        if bad:
            problems.append(f"cell {list(key)} is not a registered run ({', '.join(bad)})")
    return problems


def decide(preds: dict, records: dict) -> dict:
    """Apply section 6 to every hypothesis.

    Parameters
    ----------
    preds : dict
        Parsed predictions file.
    records : dict
        ``(family, world_seed, sigma)`` to cell record.

    Returns
    -------
    dict
        ``status`` (``complete`` or ``incomplete`` with the missing cells), ``hypotheses`` and the
        corrected medians of every cell.
    """
    required = [
        (w["family"], w["world_seed"], e["sigma"]) for w in preds["worlds"] for e in w["per_sigma"]
    ]
    missing = [list(k) for k in required if k not in records]
    if missing:
        return {"status": "incomplete", "missing_cells": missing, "n_required": len(required)}
    stats = {k: cell_stats(records[k]) for k in required}
    return {
        "status": "complete",
        "hypotheses": {
            "H1": decide_h1(preds, stats),
            "H2": decide_h2(preds, stats),
            "H3": decide_h3(preds, stats),
            "H4": decide_h4(preds, stats),
            "H5": decide_h5(preds, stats),
        },
        "cells": [{"cell": list(k), **stats[k]} for k in required],
        "nan_pairs_total": sum(s["nan_pairs"] for s in stats.values()),
    }


def main(argv: list[str] | None = None) -> int:
    """Check integrity, load the results, decide and write the decision JSON.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 if every cell was present, 1 if the grid is incomplete, 2 if the integrity check
        refuses the inputs.
    """
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--predictions", type=Path, default=ROOT / "data" / "study2c_predictions.json")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "study2c" / "decision.json")
    args = ap.parse_args(argv)
    records = {}
    for path in sorted(args.results.glob("w*_n*.json")):
        rec = json.loads(path.read_text())
        records[(rec["family"], rec["world_seed"], rec["sigma"])] = rec
    problems = integrity_problems(args.predictions, records)
    if problems:
        sys.stderr.write("refused: " + "; ".join(problems) + "\n")
        return 2
    preds = json.loads(args.predictions.read_text())
    decision = decide(preds, records)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(decision, indent=1) + "\n")
    if decision["status"] == "incomplete":
        print(f"incomplete: {len(decision['missing_cells'])} cells missing")
        return 1
    for h, d in decision["hypotheses"].items():
        print(f"{h}: {d['verdict']}")
    print(f"NaN pairs: {decision['nan_pairs_total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
