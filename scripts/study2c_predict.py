# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Write the frozen Study 2c predictions (confusion operators of every world and modality).

Summary
-------
For every world, modality and noise level of Study 2c, estimates the confusion operator twice by
Monte Carlo (32,000 draws per state) and records its eigenvalues ``lambda_1 .. lambda_(k+1)``,
``gap_k`` (both replicates), the operator precision ``R(V_k, V_k')``, the eigenvectors ``V_k``,
the predicted ``R(V_k(C_A), V_k(C_B))`` of every cross pair, the band flags, ``sigma*``,
``sigma_c``, the principal components of modality A and the alternatives of H1 (``R`` and
``applies`` flags).

Purpose
-------
Freeze the predictions tested by ``data/STUDY2C-PREREGISTRATION.md`` (section 4) before any
training on the registered worlds. The file's SHA-256 is recorded in section 8 of the
registration, and the registered run refuses to start if the file differs.

Inputs
------
None; every world is rebuilt from the registered seeds.

Outputs
-------
``data/study2c_predictions.json`` (deterministic, indent 1) and a summary on standard output:
per world ``sigma*``, band sigmas of modality A, ``sigma_c`` per modality, the discriminating
cells and the file SHA-256.

How to run
----------
``uv run --project . --python 3.12 python scripts/study2c_predict.py``

Status
------
Registered procedure (Study 2c), run before any registered cell.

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

from lantern import study2c  # noqa: E402


def build_document(draws: int = study2c.MC_DRAWS) -> dict:
    """Compute the predictions of every world in registered order.

    Parameters
    ----------
    draws : int, optional
        Monte Carlo draws per state (32,000 registered; smaller only in tests).

    Returns
    -------
    dict
        The predictions document.
    """
    return {
        "study": "2c",
        "k": study2c.K,
        "draws": draws,
        "band": {
            "min_gap": study2c.BAND_MIN_GAP,
            "min_lambda_k": study2c.BAND_MIN_LAMBDA,
            "max_precision": study2c.BAND_MAX_PRECISION,
            "alternative_min_R": study2c.ALT_MIN_R,
        },
        "worlds": [
            study2c.world_predictions(fam, ws, draws)
            for fam, f in study2c.FAMILIES.items()
            for ws in f["world_seeds"]
        ],
    }


def summarize(doc: dict) -> list[dict]:
    """Summarize each world: sigma*, band sigmas of A, sigma_c, discriminating cells and gap_k(A).

    Parameters
    ----------
    doc : dict
        Output of :func:`build_document`.

    Returns
    -------
    list of dict
        One row per world.
    """
    rows = []
    for w in doc["worlds"]:
        first = w["per_sigma"][0]["modalities"]["A"]
        rows.append(
            {
                "world_seed": w["world_seed"],
                "family": w["family"],
                "sigma_star": w["sigma_star"],
                "band_sigmas_A": [
                    e["sigma"] for e in w["per_sigma"] if e["modalities"]["A"]["band"]
                ],
                "sigma_c": w["sigma_c"],
                "gap_k_A_faithful": first["gap_k"],
                "discriminating": [
                    {
                        "sigma": e["sigma"],
                        "applies": [k for k in ("continuation", "pca") if a[k]["applies"]],
                        "R_continuation": a["continuation"]["R"],
                        "R_pca": a["pca"]["R"],
                    }
                    for e in w["per_sigma"]
                    if (a := e["alternatives"])["discriminating"]
                ],
            }
        )
    return rows


def main(argv: list[str] | None = None) -> int:
    """Write the predictions file and print its summary and SHA-256.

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
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "study2c_predictions.json")
    args = ap.parse_args(argv)
    doc = build_document()
    text = json.dumps(doc, indent=1) + "\n"
    args.out.write_text(text)
    for row in summarize(doc):
        print(json.dumps(row))
    print("sha256", hashlib.sha256(text.encode()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
