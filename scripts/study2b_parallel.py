# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run the registered Study 2b grid as N single-threaded CPU processes.

Summary
-------
Launches ``python -m lantern.study2b --run --shard I/N --threads 1`` for every shard ``I``; shard
``I`` takes the cells whose global index is ``I`` modulo ``N``.

Purpose
-------
Spread the 160 cells of Study 2b over local processes without changing the registered recipe,
seeds or per-cell evaluation seeds. Atomic writes and resume-by-cell come from
``lantern.study2b``; no cell is ever rerun.

Inputs
------
``--out``: result directory (one JSON per cell). ``--predictions``: the frozen predictions file.
``--workers``: number of processes. The environment variable ``LANTERN_RUN_STUDY2B=1`` must be
set, as for ``--run``.

Outputs
-------
Cell results in ``--out``; one log per shard in ``<out>/../logs-2b/``. Exit code 0 only if every
shard exits 0.

How to run
----------
``LANTERN_RUN_STUDY2B=1 python scripts/study2b_parallel.py --out output/study2b/grid
--workers 12``

Status
------
Registered execution path (Study 2b), written before any registered cell ran.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN_ENV = "LANTERN_RUN_STUDY2B"


def shard_commands(out: Path, predictions: Path, workers: int) -> list[list[str]]:
    """Build one ``lantern.study2b --run`` command per shard.

    Parameters
    ----------
    out : Path
        Result directory.
    predictions : Path
        Frozen predictions file.
    workers : int
        Number of shards (processes).

    Returns
    -------
    list of list of str
        One argument vector per shard ``0 .. workers - 1``.
    """
    return [
        [
            sys.executable,
            "-m",
            "lantern.study2b",
            "--run",
            "--out",
            str(out),
            "--predictions",
            str(predictions),
            "--shard",
            f"{i}/{workers}",
            "--threads",
            "1",
        ]
        for i in range(workers)
    ]


def main(argv: list[str] | None = None) -> int:
    """Launch the shards, wait for all of them and report their exit codes.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 if every shard exited 0; 2 on a refused invocation; 1 otherwise.
    """
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True, help="result directory")
    ap.add_argument("--predictions", type=Path, default=ROOT / "data" / "study2b_predictions.json")
    ap.add_argument("--workers", type=int, default=12, help="number of single-threaded processes")
    args = ap.parse_args(argv)
    if args.workers < 1:
        sys.stderr.write("refused: --workers must be >= 1\n")
        return 2
    if os.environ.get(RUN_ENV) != "1":
        sys.stderr.write(f"refused: set {RUN_ENV}=1 to run the registered study\n")
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    logs = args.out.parent / "logs-2b"
    logs.mkdir(parents=True, exist_ok=True)
    env = dict(
        os.environ,
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONPATH=str(ROOT / "code") + os.pathsep + os.environ.get("PYTHONPATH", ""),
    )
    procs = []
    for i, cmd in enumerate(shard_commands(args.out, args.predictions, args.workers)):
        log = open(logs / f"shard-{i:02d}-of-{args.workers:02d}.log", "a")
        procs.append((subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT), log))
    codes = []
    for proc, log in procs:
        codes.append(proc.wait())
        log.close()
    print("shard exit codes:", codes, flush=True)
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    sys.exit(main())
