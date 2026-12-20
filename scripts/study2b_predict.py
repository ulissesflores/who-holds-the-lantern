# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Write the frozen Study 2b predictions (closed-form optimum of the linear encoder).

Summary
-------
For every cell of Study 2b with a linear encoder, computes the exact population optimum of the
Study 2 objective of each modality, the generalized eigengap at ``k``, the exact R between the
two optima, and the predicted R of the measured estimator (median over 200 simulated evaluation
draws). MLP cells receive null predictions.

Purpose
-------
Freeze the prediction tested by ``data/STUDY2B-PREREGISTRATION.md`` (section 4) before any
training on the registered worlds. The file's SHA-256 is recorded in section 8 of the
registration, and the registered run refuses to start if the file differs.

Inputs
------
None; every world is rebuilt from the registered seeds.

Outputs
-------
``data/study2b_predictions.json`` (deterministic, indent 1) and a summary on standard output:
cell counts, informative cells (R_pred(A-B) >= 0.01), negative controls and the range of
R_pred(A-B) per arm.

How to run
----------
``uv run --project . --python 3.12 python scripts/study2b_predict.py``

Status
------
Registered procedure (Study 2b), run before any registered cell.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from lantern import study2b  # noqa: E402


def build_entries() -> list[dict]:
    """Compute the prediction entry of every cell in registered order.

    Returns
    -------
    list of dict
        One entry per cell of :func:`lantern.study2b.study2b_cells`.
    """
    return [
        study2b.predict_cell(ws, spec, i) for i, (ws, spec) in enumerate(study2b.study2b_cells())
    ]


def summarize(entries: list[dict]) -> dict:
    """Count informative cells and negative controls and the R_pred range per arm.

    Parameters
    ----------
    entries : list of dict
        Output of :func:`build_entries`.

    Returns
    -------
    dict
        Counts by role and the min/max of ``R_pred_AB`` per arm for the decision cells.
    """
    primary = [e for e in entries if e["role"] == "primary"]
    inf = [e for e in primary if e["R_pred_AB"] >= study2b.INFORMATIVE_MIN_R]
    arms = {}
    for arm in sorted({e["arm"] for e in primary}):
        r = [e["R_pred_AB"] for e in primary if e["arm"] == arm]
        arms[arm] = {"cells": len(r), "min": min(r), "max": max(r)}
    return {
        "cells": len(entries),
        "primary": len(primary),
        "descriptive": sum(e["role"] == "descriptive" for e in entries),
        "secondary": sum(e["role"] == "secondary" for e in entries),
        "informative": len(inf),
        "negative_controls": len(primary) - len(inf),
        "R_pred_AB_by_arm": arms,
    }


def main(argv: list[str] | None = None) -> int:
    """Write the predictions file and print its summary.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 on success.
    """
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "study2b_predictions.json")
    args = ap.parse_args(argv)
    entries = build_entries()
    doc = {
        "study": "2b",
        "draws": study2b.PRED_DRAWS,
        "informative_min_R": study2b.INFORMATIVE_MIN_R,
        "cells": entries,
    }
    text = json.dumps(doc, indent=1) + "\n"
    args.out.write_text(text)
    print(json.dumps(summarize(entries), indent=1))
    print("sha256", hashlib.sha256(text.encode()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
