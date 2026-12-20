# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Apply the registered decision rules of Study 4 to the raw outputs of the GPU runs.

Summary
-------
Reads the downloaded outputs folder written by ``colab/study4_replication.ipynb`` (one
``<arm>-s<seed>`` sub-folder per run), parses the ``evaluate.py align`` outputs, flags collapsed
runs, applies the replacement logic and the rules D, G_s and mutual 10-NN of section "Study 4"
of ``data/PREREGISTRATION.md`` (``lantern.study4``). It never trains, embeds or reruns anything.

Purpose
-------
Fix the decision procedure in code before any registered run exists.

Inputs
------
``--outputs``: the downloaded folder. Checkpoints may be left out; only ``align_*.txt`` and the
small embedding dumps ``emb_*/embeddings/*.pt`` of each run are read.

Outputs
-------
``--out`` (default ``output/study4/decision.json``) and the verdicts on stdout. Exit code 0 when
decided; 1 if any of the six registered runs is missing (nothing is written); 2 if a file
cannot be parsed (nothing is written); 3 if a collapsed run still awaits its replacement run
(``decision.json`` is written with status ``pending_replacement`` and no verdict).

How to run
----------
``uv run --project . --python 3.12 python scripts/study4_decide.py --outputs <folder>``

Status
------
Registered decision procedure (Study 4), written before any registered run.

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

from lantern import study4  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    """Run the decision procedure and write ``decision.json``.

    Parameters
    ----------
    argv : list[str], optional
        Command line; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        Exit code (0 decided, 1 missing run, 2 unparsable file, 3 pending replacement).
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outputs", type=Path, required=True, help="downloaded outputs folder")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "study4" / "decision.json")
    args = ap.parse_args(argv)
    try:
        report = study4.decide(args.outputs)
    except study4.MissingRunError as err:
        print(f"refused: registered run(s) missing: {err}", file=sys.stderr)
        return 1
    except (ValueError, KeyError, json.JSONDecodeError) as err:
        print(f"refused: cannot parse the outputs: {err}", file=sys.stderr)
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"status: {report['status']}")
    for row in report["runs"]:
        flag = " COLLAPSED " + ",".join(row["collapse_reasons"]) if row["collapsed"] else ""
        print(f"  {row['arm']}-s{row['seed']} ({row['role']}): R@1 {row['primary_R@1']:.4f}{flag}")
    if report["status"] != "decided":
        print(f"pending replacement runs: {report['pending_replacements']}")
        return 3
    print(f"D = {report['D_points']:.4f} points -> {report['verdict_D']}")
    print(f"G_s = {report['G_s']} -> thesis (c) supported: {report['thesis_c_supported']}")
    print(f"mutual 10-NN audit replicates: {report['mknn_audit_replicates']}")
    print(f"written: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
