# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run the registered Study 2 grid as N single-threaded CPU processes (Amendment 3).

Purpose
-------
Amendment 3 moves the registered grid from a hosted GPU to local CPU processes, because a pilot
showed one CPU thread is faster per pair than a T4 in float64 and the per-pair time does not
improve with more threads. Each process runs ``python -m lantern.study2 --grid --shard I/N
--threads 1``; shard ``I`` takes the cells whose index in the full grid is ``I`` modulo ``N``.
The registered recipe, seeds and per-cell evaluation seeds are unchanged; atomic writes and
resume-by-cell come from ``lantern.study2``.

Inputs
------
``--out``: grid result directory (one JSON per cell). ``--workers``: number of processes.
The environment variable ``LANTERN_RUN_REGISTERED_GRID=1`` must be set, as for ``--grid``.

Outputs
-------
Cell results in ``--out``; one log per shard in ``<out>/../logs/``. Exit code 0 only if every
shard exits 0.

Run
---
``LANTERN_RUN_REGISTERED_GRID=1 python scripts/study2_grid_parallel.py --out output/study2/grid
--workers 12``

Status: registered execution path (Amendment 3), written before any registered cell ran.
Author: Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shard_commands(out: Path, workers: int) -> list[list[str]]:
    """Build one ``lantern.study2 --grid`` command per shard.

    Parameters
    ----------
    out : Path
        Grid result directory.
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
            "lantern.study2",
            "--grid",
            "--out",
            str(out),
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
    ap.add_argument("--out", type=Path, required=True, help="grid result directory")
    ap.add_argument("--workers", type=int, default=12, help="number of single-threaded processes")
    args = ap.parse_args(argv)
    if args.workers < 1:
        sys.stderr.write("refused: --workers must be >= 1\n")
        return 2
    if os.environ.get("LANTERN_RUN_REGISTERED_GRID") != "1":
        sys.stderr.write("refused: set LANTERN_RUN_REGISTERED_GRID=1 to run the registered grid\n")
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    logs = args.out.parent / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    env = dict(
        os.environ,
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONPATH=str(ROOT / "code") + os.pathsep + os.environ.get("PYTHONPATH", ""),
    )
    procs = []
    for i, cmd in enumerate(shard_commands(args.out, args.workers)):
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
