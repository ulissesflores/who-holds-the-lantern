# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Command line for the caption census kit: run it on your own embeddings.

Summary
-------
Loads one or more ``.npy`` embedding files, runs ``lantern.kit.census`` and writes a JSON
result and, optionally, a Markdown report.

Purpose
-------
Give a no-code way to apply the census to paired data (several views per item). No network
access and no model loading: bring your own embeddings.

Inputs
------
``--map name=path.npy`` (repeatable): float array ``(n_items * views_per_item, d)``, rows in
item-major order. ``--views-per-item``, ``--k`` (repeatable), ``--splits``, ``--boot``,
``--seed``.

Outputs
-------
``--out`` JSON file and ``--markdown`` report; the Markdown is also printed when neither
output file is given.

How to run
----------
``python scripts/lantern_census.py --map a=a.npy --map b=b.npy --views-per-item 5
--out report.json --markdown report.md``

Status
------
Released with the paper as a post hoc tool; it is not a registered study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

from lantern import kit  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse the command line.

    Parameters
    ----------
    argv : list of str, optional
        Arguments (defaults to ``sys.argv[1:]``).

    Returns
    -------
    argparse.Namespace
        Parsed options.
    """
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--map", action="append", required=True, metavar="NAME=PATH.npy")
    p.add_argument("--views-per-item", type=int, required=True)
    p.add_argument("--k", action="append", type=int, help="rank (repeatable; default 32 128)")
    p.add_argument("--splits", type=int, default=20)
    p.add_argument("--boot", type=int, default=200)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", type=Path, help="write the JSON result here")
    p.add_argument("--markdown", type=Path, help="write the Markdown report here")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the census from the command line.

    Parameters
    ----------
    argv : list of str, optional
        Arguments (defaults to ``sys.argv[1:]``).

    Returns
    -------
    int
        0 on success, 2 on invalid input (message on stderr).
    """
    a = parse_args(argv)
    maps = {}
    for spec in a.map:
        name, sep, path = spec.partition("=")
        if not sep or not name or not path:
            print(f"error: --map expects NAME=PATH.npy, got {spec!r}", file=sys.stderr)
            return 2
        if name in maps:
            print(f"error: duplicate map name {name!r}", file=sys.stderr)
            return 2
        try:
            maps[name] = np.load(path, allow_pickle=False)
        except (OSError, ValueError) as exc:
            print(f"error: cannot load {path}: {exc}", file=sys.stderr)
            return 2
    try:
        result = kit.census(
            maps, a.views_per_item, tuple(a.k or (32, 128)), a.splits, a.boot, a.seed
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    md = kit.report_markdown(result)
    if a.out:
        a.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if a.markdown:
        a.markdown.write_text(md, encoding="utf-8")
    if not a.out and not a.markdown:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
