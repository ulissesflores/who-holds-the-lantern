#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Check every number of the article against the frozen result files.

Summary
-------
Reads ``data/paper_numbers.json`` (one entry per number the article states as a result or as a
property of the evaluated paper), checks the recorded SHA-256 of every source file and script,
recomputes each number from its source file and prints a table
``id | printed | recomputed | match``.

Purpose
-------
Make "every published number is an assertion" executable outside the test runner. A hash proves
that a file did not change; it does not prove that the code generates the number, so the
recomputation from the file is the second half of the check. Nothing is re-run: no script that
writes to ``output/`` is called.

Inputs
------
``data/paper_numbers.json`` and the source files and scripts it names. Each entry carries a
``compute`` expression tree over the source file (operations: ``get``, ``median``, ``mean``,
``len``, ``count_true``, ``regex`` and a few more, see :func:`evaluate`) and a ``rounding``
rule (``decimals``, ``sig`` significant figures, ``abs`` tolerance or ``order`` of magnitude);
``relation`` may be ``lt`` or ``gt`` when the article states a bound.

Outputs
-------
The table on stdout and the exit code: 0 only if every hash and every number matches. An entry
whose ``status`` is ``diverges`` records a number of the article that does not match the frozen
data; it is printed as ``DIVERGES`` and makes the exit code non-zero.

How to run
----------
``python verify_paper_numbers.py`` (standard library only).

Status
------
Post hoc verification tool for the article; not a study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import statistics
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NUMBERS = ROOT / "data" / "paper_numbers.json"


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file.

    Parameters
    ----------
    path : pathlib.Path
        File to hash.

    Returns
    -------
    str
        Lowercase hex digest.
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def source_paths(rel: str) -> list[Path]:
    """Expand a source name (a file or a glob) to a sorted list of files.

    Parameters
    ----------
    rel : str
        Repository-relative path, possibly with ``*``.

    Returns
    -------
    list of pathlib.Path
        The matching files.
    """
    if "*" in rel:
        return sorted(p for p in ROOT.glob(rel) if p.is_file())
    return [ROOT / rel]


def source_sha256(rel: str) -> str:
    """Return the SHA-256 of a source file, or of the listing of a glob.

    Parameters
    ----------
    rel : str
        Repository-relative path, possibly with ``*``.

    Returns
    -------
    str
        Digest of the file; for a glob, the digest of the sorted lines ``<path> <sha256>``.
    """
    paths = source_paths(rel)
    if "*" not in rel:
        return sha256_file(paths[0])
    listing = "".join(f"{p.relative_to(ROOT)} {sha256_file(p)}\n" for p in paths)
    return hashlib.sha256(listing.encode()).hexdigest()


def parse_suffix(text: str) -> float:
    """Parse a quantity printed with a magnitude suffix, such as ``109M`` or ``72B``.

    Parameters
    ----------
    text : str
        Printed quantity.

    Returns
    -------
    float
        The value (K = 1e3, M = 1e6, B = 1e9, T = 1e12).
    """
    scale = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}
    text = text.replace(",", "")
    if text[-1] in scale:
        return float(text[:-1]) * scale[text[-1]]
    return float(text)


def evaluate(expr, doc, rel: str):
    """Evaluate a ``compute`` expression tree over a source document.

    Parameters
    ----------
    expr : dict or number
        Tree such as ``{"median": {"get": ["a", "b"]}}``. Leaves: ``get`` (path of keys and
        indexes), ``num``, ``regex`` ([pattern, group] on a text source) and ``glob_count``.
        Operations: ``median``, ``mean``, ``len``, ``sum``, ``max``, ``min``, ``min_nonzero``,
        ``abs``, ``float``, ``suffix_num``, ``count_true``, ``pluck`` ([list, field]),
        ``where`` ([list, field, value, ...], any number of field and value pairs),
        ``where_contains`` ([list, field, text]),
        ``absdiff`` ([list, field, field]), ``count_eq`` ([list, value]),
        ``item_by`` ([list, field, value]), ``unique``, ``values``, ``index`` ([list, i]),
        ``list``, ``add``, ``sub``, ``mul``, ``div``, ``regex_count``.
    doc : object
        Parsed JSON, or the raw text for a non-JSON source.
    rel : str
        Source name, needed by ``glob_count``.

    Returns
    -------
    float or list or dict
        The value of the expression.

    Raises
    ------
    ValueError
        If the operation is unknown.
    """
    if isinstance(expr, (int, float)):
        return expr
    ((op, arg),) = expr.items()

    def ev(e):
        """Evaluate a sub-expression."""
        return evaluate(e, doc, rel)

    if op == "get":
        node = doc
        for step in arg:
            node = node[step]
        return node
    if op == "num":
        return arg
    if op == "regex":
        pattern, group = arg
        text = doc if isinstance(doc, str) else json.dumps(doc, ensure_ascii=False)
        found = re.search(pattern, text, re.S)
        if found is None:
            raise ValueError(f"pattern not found: {pattern}")
        return float(found.group(group).replace(",", ""))
    if op == "regex_count":
        return len(re.findall(arg, doc, re.M))
    if op == "glob_count":
        return len(source_paths(rel))
    if op == "list":
        return [ev(e) for e in arg]
    if op in ("sub", "add", "mul", "div"):
        a, b = ev(arg[0]), ev(arg[1])
        return {"sub": a - b, "add": a + b, "mul": a * b, "div": a / b if b else math.nan}[op]
    if op == "pluck":
        return [item.get(arg[1]) for item in ev(arg[0])]
    if op == "where":
        pairs = list(zip(arg[1::2], arg[2::2], strict=True))
        return [item for item in ev(arg[0]) if all(item[f] == v for f, v in pairs)]
    if op == "where_contains":
        return [item for item in ev(arg[0]) if arg[2] in item[arg[1]]]
    if op == "count_eq":
        return sum(1 for item in ev(arg[0]) if item == arg[1])
    if op == "absdiff":
        return [abs(item[arg[1]] - item[arg[2]]) for item in ev(arg[0])]
    if op == "item_by":
        return next(item for item in ev(arg[0]) if item[arg[1]] == arg[2])
    if op == "index":
        return ev(arg[0])[arg[1]]
    unary = {
        "median": statistics.median,
        "mean": statistics.fmean,
        "len": len,
        "sum": sum,
        "max": max,
        "min": min,
        "abs": abs,
        "float": float,
        "count_true": lambda v: sum(1 for x in v if x is True),
        "unique": lambda v: sorted(set(v)),
        "values": lambda v: list(v.values()),
        "suffix_num": lambda v: parse_suffix(str(v)),
        "min_nonzero": lambda v: min(x for x in v if x != 0),
    }
    if op in unary:
        return unary[op](ev(arg))
    raise ValueError(f"unknown operation: {op}")


def load_source(rel: str):
    """Load a source file as JSON when possible, otherwise as text.

    Parameters
    ----------
    rel : str
        Repository-relative path, possibly with ``*`` (then no content is loaded).

    Returns
    -------
    object
        Parsed JSON, the raw text, or ``None`` for a glob.
    """
    if "*" in rel:
        return None
    text = (ROOT / rel).read_text(encoding="utf-8")
    return json.loads(text) if rel.endswith(".json") else text


def recompute(entry: dict) -> float:
    """Recompute the value of one entry from its source file.

    Parameters
    ----------
    entry : dict
        One entry of ``paper_numbers.json``.

    Returns
    -------
    float
        The recomputed value, unrounded.
    """
    doc = load_source(entry["source_file"])
    return float(evaluate(entry["compute"], doc, entry["source_file"]))


def round_sig(x: float, digits: int) -> float:
    """Round to a number of significant figures.

    Parameters
    ----------
    x : float
        Value to round.
    digits : int
        Significant figures to keep.

    Returns
    -------
    float
        Rounded value (0 stays 0).
    """
    if x == 0:
        return 0.0
    return round(x, digits - 1 - math.floor(math.log10(abs(x))))


def round_half_up(x: float, digits: int) -> float:
    """Round half up on the shortest decimal form of a float (the way tables are rounded by hand).

    Parameters
    ----------
    x : float
        Value to round.
    digits : int
        Digits after the decimal mark.

    Returns
    -------
    float
        Rounded value.
    """
    step = Decimal(1).scaleb(-digits)
    return float(Decimal(repr(float(x))).quantize(step, rounding=ROUND_HALF_UP))


def matches(entry: dict, recomputed: float) -> bool:
    """Compare a recomputed value with the value printed in the article.

    Parameters
    ----------
    entry : dict
        Entry with ``value``, ``rounding`` and optionally ``relation``.
    recomputed : float
        Value recomputed from the source file.

    Returns
    -------
    bool
        True when the recomputed value, rounded as the article rounds, equals the printed value;
        for ``relation`` ``lt``/``gt`` when the recomputed value is below/above the printed bound.
    """
    value = entry["value"]
    relation = entry.get("relation", "eq")
    if relation == "lt":
        return recomputed < value
    if relation == "gt":
        return recomputed > value
    rule = entry["rounding"]
    if "decimals" in rule:
        d = rule["decimals"]
        return abs(round_half_up(recomputed, d) - round_half_up(value, d)) < 10 ** -(d + 3)
    if "sig" in rule:
        n = rule["sig"]
        return math.isclose(round_sig(recomputed, n), round_sig(value, n), rel_tol=1e-9)
    if "abs" in rule:
        return abs(recomputed - value) <= rule["abs"] + 1e-12
    if "order" in rule:
        return round(math.log10(abs(recomputed))) == round(math.log10(abs(value)))
    raise ValueError(f"unknown rounding rule in {entry['id']}")


def load_entries() -> list[dict]:
    """Read the entries of ``data/paper_numbers.json``.

    Returns
    -------
    list of dict
        The entries, in file order.
    """
    return json.loads(NUMBERS.read_text(encoding="utf-8"))["entries"]


def check_hashes(entries: list[dict]) -> list[str]:
    """Compare the recorded SHA-256 of every source file and script with the disk.

    Parameters
    ----------
    entries : list of dict
        Entries of ``paper_numbers.json``.

    Returns
    -------
    list of str
        One message per file whose digest changed or that is missing; empty when all agree.
    """
    problems = []
    seen = {}
    for entry in entries:
        seen[entry["source_file"]] = entry["source_sha256"]
        if entry.get("script"):
            seen[entry["script"]] = entry["script_sha256"]
    for rel, recorded in sorted(seen.items()):
        try:
            actual = source_sha256(rel)
        except (FileNotFoundError, IndexError):
            problems.append(f"missing: {rel}")
            continue
        if actual != recorded:
            problems.append(f"hash changed: {rel}")
    return problems


def main() -> int:
    """Check hashes, recompute every number and print the table.

    Returns
    -------
    int
        0 only if every hash and every number matches.
    """
    entries = load_entries()
    problems = check_hashes(entries)
    print(f"hashes: {len(problems)} problem(s) in the source files and scripts")
    for message in problems:
        print(f"  {message}")
    print(f"{'id':<28} | {'printed':<12} | {'recomputed':<14} | match")
    bad = 0
    for entry in entries:
        value = recompute(entry)
        ok = matches(entry, value)
        known = entry.get("status") == "diverges"
        flag = "DIVERGES" if known else ("yes" if ok else "NO")
        if not ok or known:
            bad += 1
        print(f"{entry['id']:<28} | {entry['printed']:<12} | {value:<14.6g} | {flag}")
    print(f"{len(entries) - bad} of {len(entries)} numbers match; {bad} do not")
    return 0 if not problems and bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
