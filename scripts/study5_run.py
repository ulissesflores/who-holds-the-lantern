# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run Study 5: recompute every derived number of the paper and write the results.

Summary
-------
Driver for ``lantern.study5``. Reads ``data/study5_paper_numbers.json``, recomputes each
derived number from the primary quantities printed in the paper, and writes one record per
item with its verdict.

Purpose
-------
Pre-registered Study 5 (arithmetic of the paper's numbers): tolerance is half a unit of the
last reported digit; every divergence is listed.

Inputs
------
``--data`` path of the numbers file (default ``data/study5_paper_numbers.json``).

Outputs
-------
``<out>/results.json`` (summary counts, rule, data hash, one record per item) and a short
table of divergences on standard output.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study5_run.py``

Status
------
registered, Study 5 (arithmetic of the paper's numbers)

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from lantern import study5  # noqa: E402


def main(argv=None):
    """Recompute, write ``results.json`` and print the divergences.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments (default: ``sys.argv[1:]``).

    Returns
    -------
    int
        Process exit code (0).
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=study5.DEFAULT_DATA)
    parser.add_argument("--out", type=Path, default=ROOT / "output" / "study5")
    args = parser.parse_args(argv)
    results = study5.run(args.data)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(results["summary"]))
    for rec in results["items"]:
        if rec["verdict"] == "divergence":
            print(
                f"{rec['id']} | {rec['location']} | reported {rec['reported']} | "
                f"recomputed {rec['recomputed']} | "
                f"explained by input rounding: {rec['rounding_explained']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
