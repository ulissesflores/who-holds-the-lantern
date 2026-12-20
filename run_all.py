#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Single entry point: re-derive what can be re-derived, run the tests, check the seals.

Summary
-------
Track 1 of ``REPRODUCIBILITY.md``. Five steps run in order and any failure stops the run:
(1) re-derive every result that can be recomputed cheaply and deterministically from the
frozen outputs and compare it with the frozen file; (2) run the test suite; (3) recompute
every number of the article from the frozen data (``verify_paper_numbers.py``); (4) verify
the public projection of the research trail; (5) recompute the integrity seal.

Purpose
-------
Prove, on any computer without a GPU and without network access, that the decision files,
predictions and arithmetic checks in the repository follow from the frozen outputs and the
code, and that nothing frozen has changed. Nothing here trains a model or touches the
network; what cannot be re-run (GPU training, downloads) is listed in ``REPRODUCIBILITY.md``.

Step 1 writes only to a temporary directory outside the repository. Each recomputed file is
compared with its frozen counterpart byte for byte. For files produced by floating-point
linear algebra (predictions, the linear optimum, the Study 3 re-derivation, the Study 4
decision) a second test applies when the bytes differ: equal structure, equal text and numbers
equal within a relative tolerance of 1e-9; that outcome is printed as such, never as an exact
match. The Study 2c predictions also hold eigenvectors of spectra that are degenerate or nearly
so, which each linear-algebra library returns in its own basis; they are compared by
``compare_study2c_predictions``: every flag and every value the registered decision rule reads
must pass the same test, and the values it never reads are counted and printed when they differ.

Inputs
------
The repository working tree. No arguments are needed.

Outputs
-------
Progress and timing on standard output, and the final line ``provenance verified`` when every
step succeeded. Frozen files are never written.

How to run
----------
``python run_all.py``  or  ``uv run --project . --python 3.12 --extra dev python run_all.py``;
``--skip-slow`` leaves out the regeneration of the Study 2c predictions (about 4 minutes on the
machine used for the seal, about 25 minutes on a 4-core x86-64 Linux laptop).

Status
------
Infrastructure (single entry point); not a study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RTOL = 1e-9
ATOL = 1e-12
# Band minimum of the spectral gap, section 4 of data/STUDY2C-PREREGISTRATION.md (BAND_MIN_GAP in
# code/lantern/study2c.py; a test checks that the two agree).
STUDY2C_BAND_MIN_GAP = 0.005

# The two scripts below write to a fixed path under their own ROOT; the snippets point that
# path at a temporary directory instead of editing the frozen scripts.
SNIPPET_TABLE7 = """
import contextlib, io, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import table7_contrasts as mod
mod.OUT = Path(sys.argv[2])
with contextlib.redirect_stdout(io.StringIO()):
    code = mod.main()
raise SystemExit(code)
"""
SNIPPET_LINEAR = """
import contextlib, io, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import study2_linear_optimum as mod
mod.ROOT = Path(sys.argv[2])
with contextlib.redirect_stdout(io.StringIO()):
    code = mod.main()
raise SystemExit(code)
"""


def close(a: object, b: object) -> bool:
    """Compare two parsed JSON values, allowing a small relative error on floats.

    Parameters
    ----------
    a, b : object
        Values produced by ``json.loads``.

    Returns
    -------
    bool
        True when the structures and non-numeric values are equal and every pair of floats
        agrees within ``RTOL`` / ``ATOL``.
    """
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b, strict=True))
    numbers = (int, float)
    both = isinstance(a, numbers) and isinstance(b, numbers)
    if both and not isinstance(a, bool) and not isinstance(b, bool):
        if isinstance(a, float) or isinstance(b, float):
            return math.isclose(a, b, rel_tol=RTOL, abs_tol=ATOL)
    return a == b


def compare(new: Path, frozen: Path, allow_tolerance: bool, rule=None) -> tuple[bool, str]:
    """Compare a recomputed file with its frozen counterpart.

    Parameters
    ----------
    new : pathlib.Path
        Recomputed file in the temporary directory.
    frozen : pathlib.Path
        Frozen file in the repository.
    allow_tolerance : bool
        Whether a numeric comparison may be used when the bytes differ.
    rule : callable or None
        Comparison of the two parsed documents to use instead of ``close`` when the bytes
        differ and tolerance is allowed; it returns ``(success, description)``.

    Returns
    -------
    tuple of (bool, str)
        Success flag and a short description (``identical bytes`` or the tolerance used).
    """
    if not new.is_file():
        return False, f"{new.name} was not written"
    if new.read_bytes() == frozen.read_bytes():
        return True, "identical bytes"
    if allow_tolerance:
        try:
            new_doc, frozen_doc = json.loads(new.read_text()), json.loads(frozen.read_text())
        except ValueError:
            return False, "DIFFERENT from the frozen file (not valid JSON)"
        if rule is not None:
            return rule(new_doc, frozen_doc)
        if close(new_doc, frozen_doc):
            return True, f"bytes differ, JSON equal within rtol {RTOL:g}"
    return False, "DIFFERENT from the frozen file"


def study2c_unread(frozen: dict) -> set[tuple]:
    """List the Study 2c predictions whose eigenvectors the operator does not determine.

    Choice: a value is exempt from the strict comparison only where the spectral gap of a
    modality (either Monte Carlo replicate) is below ``STUDY2C_BAND_MIN_GAP``, the band minimum
    of section 4 of the registration, and the registered rule does not read it: ``V_k`` and
    precision of such a modality outside the band, ``R_pred`` of a cross-modal pair outside the
    band that involves one, and the alternatives' ``R`` of a cell that is not discriminating
    when modality A is one. No verdict and no number of the article depends on these values.
    The decision file reports descriptive medians measured against them (``R_fit`` where A is
    outside the band, ``R_fit_B``); where the gap is zero those depend on the basis the sealing
    machine returned (``REPRODUCIBILITY.md``, ADR 0014).

    Parameters
    ----------
    frozen : dict
        The frozen predictions (``data/study2c_predictions.json``).

    Returns
    -------
    set of tuple
        Path prefixes (keys and list indices) of the exempt values.
    """
    out = set()
    for i, world in enumerate(frozen["worlds"]):
        for j, entry in enumerate(world["per_sigma"]):
            here = ("worlds", i, "per_sigma", j)
            loose = {
                m
                for m, mod in entry["modalities"].items()
                if min(mod["gap_k"], mod["gap_k_rep2"]) < STUDY2C_BAND_MIN_GAP
            }
            for m in loose:
                if not entry["modalities"][m]["band"]:
                    out |= {(*here, "modalities", m, "V_k"), (*here, "modalities", m, "precision")}
            for m, pair in entry["cross"].items():
                if not pair["band"] and {"A", m} & loose:
                    out.add((*here, "cross", m, "R_pred"))
            if not entry["alternatives"]["discriminating"] and "A" in loose:
                out |= {(*here, "alternatives", a, "R") for a in ("continuation", "pca")}
    return out


def _walk_study2c(a, b, path: tuple, unread: set, strict: list, loose: list) -> None:
    """Compare two parsed documents leaf by leaf and sort each mismatch as read or unread.

    Parameters
    ----------
    a, b : object
        Recomputed and frozen values at ``path``.
    path : tuple
        Keys and list indices from the document root.
    unread : set of tuple
        Output of ``study2c_unread``.
    strict : list
        Receives the path of every other mismatch (structure, text, flags, non-finite values).
    loose : list
        Receives ``(path, absolute difference)`` for every finite numeric mismatch that is exempt.
    """
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for key in a:
            _walk_study2c(a[key], b[key], (*path, key), unread, strict, loose)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for index, (x, y) in enumerate(zip(a, b, strict=True)):
            _walk_study2c(x, y, (*path, index), unread, strict, loose)
    elif close(a, b):
        return
    elif (
        isinstance(a, float)
        and isinstance(b, float)
        and math.isfinite(a)
        and math.isfinite(b)
        and any(path[:n] in unread for n in range(1, len(path) + 1))
    ):
        loose.append((path, abs(a - b)))
    else:
        strict.append(path)


def compare_study2c_predictions(new: dict, frozen: dict) -> tuple[bool, str]:
    """Compare regenerated Study 2c predictions with the frozen file the way the rule reads them.

    Every structure, flag and text must be equal and every number finite and within ``RTOL`` /
    ``ATOL``, except the values listed by ``study2c_unread``: those are counted and reported in
    the description, never hidden.

    Parameters
    ----------
    new : dict
        Regenerated predictions.
    frozen : dict
        Frozen predictions (``data/study2c_predictions.json``).

    Returns
    -------
    tuple of (bool, str)
        Success flag and a description that states how many exempt values differ.
    """
    strict, loose = [], []
    _walk_study2c(new, frozen, (), study2c_unread(frozen), strict, loose)
    if strict:
        where = "/".join(str(x) for x in strict[0])
        return False, f"DIFFERENT from the frozen file ({len(strict)} values, first at {where})"
    if not loose:
        return True, f"bytes differ, JSON equal within rtol {RTOL:g}"
    return True, (
        f"bytes differ; every flag and every value the decision rule reads equal within rtol "
        f"{RTOL:g}; {len(loose)} values where the spectral gap is below the band minimum differ "
        f"(largest {max(d for _, d in loose):.2g}; see REPRODUCIBILITY.md)"
    )


def build_checks(tmp: Path, py: str, skip_slow: bool) -> list[dict]:
    """Declare the re-derivations of step 1.

    Parameters
    ----------
    tmp : pathlib.Path
        Temporary directory that receives every recomputed file.
    py : str
        Python executable.
    skip_slow : bool
        Leave out the regeneration of the Study 2c predictions.

    Returns
    -------
    list of dict
        One entry per check: ``name``, ``cmd`` (argument list), ``new`` (recomputed file),
        ``frozen`` (path relative to the repository root) and ``tol`` (tolerance allowed).
    """
    s = ROOT / "scripts"
    checks = [
        {
            "name": "Study 2 decision",
            "cmd": [py, s / "study2_decide.py", "--grid-dir", ROOT / "output/study2/grid"]
            + ["--out", tmp / "study2_decision.json"],
            "new": tmp / "study2_decision.json",
            "frozen": "output/study2/decision.json",
            "tol": False,
        },
        {
            "name": "Study 2b decision",
            "cmd": [py, s / "study2b_decide.py", "--results", ROOT / "output/study2b/grid"]
            + ["--out", tmp / "study2b_decision.json"],
            "new": tmp / "study2b_decision.json",
            "frozen": "output/study2b/decision.json",
            "tol": False,
        },
        {
            "name": "Study 2c decision",
            "cmd": [py, s / "study2c_decide.py", "--results", ROOT / "output/study2c/grid"]
            + ["--out", tmp / "study2c_decision.json"],
            "new": tmp / "study2c_decision.json",
            "frozen": "output/study2c/decision.json",
            "tol": False,
        },
        {
            "name": "Study 4 decision",
            "cmd": [py, s / "study4_decide.py", "--outputs", ROOT / "output/study4/registered"]
            + ["--out", tmp / "study4_decision.json"],
            "new": tmp / "study4_decision.json",
            "frozen": "output/study4/decision.json",
            "tol": True,
        },
        {
            "name": "Study 5 arithmetic",
            "cmd": [py, s / "study5_run.py", "--out", tmp / "study5"],
            "new": tmp / "study5" / "results.json",
            "frozen": "output/study5/results.json",
            "tol": False,
        },
        {
            "name": "Study 3 re-derivation",
            "cmd": [py, s / "study3_rederive.py", tmp / "study3"],
            "new": tmp / "study3" / "results.json",
            "frozen": "output/study3/results.json",
            "tol": True,
            "prepare": lambda: shutil.copytree(ROOT / "output/study3", tmp / "study3"),
        },
        {
            "name": "Table 7 contrasts",
            "cmd": [py, "-c", SNIPPET_TABLE7, s, tmp / "table7_contrasts.json"],
            "new": tmp / "table7_contrasts.json",
            "frozen": "output/table7_contrasts.json",
            "tol": False,
        },
        {
            "name": "Study 2 linear optimum",
            "cmd": [py, "-c", SNIPPET_LINEAR, s, tmp / "linear"],
            "new": tmp / "linear" / "output" / "study2" / "linear_optimum.json",
            "frozen": "output/study2/linear_optimum.json",
            "tol": True,
            "prepare": lambda: shutil.copytree(
                ROOT / "output/study2/grid", tmp / "linear" / "output" / "study2" / "grid"
            ),
        },
        {
            "name": "Study 2b predictions",
            "cmd": [py, s / "study2b_predict.py", "--out", tmp / "study2b_predictions.json"],
            "new": tmp / "study2b_predictions.json",
            "frozen": "data/study2b_predictions.json",
            "tol": True,
        },
    ]
    if not skip_slow:
        checks.append(
            {
                "name": "Study 2c predictions (slow)",
                "cmd": [py, s / "study2c_predict.py", "--out", tmp / "study2c_predictions.json"],
                "new": tmp / "study2c_predictions.json",
                "frozen": "data/study2c_predictions.json",
                "tol": True,
                "rule": compare_study2c_predictions,
            }
        )
    return checks


def run_check(check: dict, env: dict) -> tuple[str, bool, str, float]:
    """Run one re-derivation and compare its output with the frozen file.

    Parameters
    ----------
    check : dict
        One entry of ``build_checks``.
    env : dict
        Environment for the child process.

    Returns
    -------
    tuple of (str, bool, str, float)
        Check name, success flag, message and elapsed seconds.
    """
    start = time.time()
    if "prepare" in check:
        check["prepare"]()
    cmd = [str(c) for c in check["cmd"]]
    done = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    if done.returncode != 0:
        tail = (done.stderr or done.stdout).strip().splitlines()[-3:]
        return (
            check["name"],
            False,
            f"exit {done.returncode}: " + " | ".join(tail),
            time.time() - start,
        )
    ok, message = compare(check["new"], ROOT / check["frozen"], check["tol"], check.get("rule"))
    return check["name"], ok, f"{message} ({check['frozen']})", time.time() - start


def rederive(skip_slow: bool) -> None:
    """Step 1: re-derive and compare, in parallel, inside a temporary directory.

    Parameters
    ----------
    skip_slow : bool
        Leave out the regeneration of the Study 2c predictions.
    """
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT / "code"), str(ROOT / "scripts"), env.get("PYTHONPATH", "")]
    )
    with tempfile.TemporaryDirectory(prefix="lantern-run-all-") as name:
        checks = build_checks(Path(name), sys.executable, skip_slow)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda c: run_check(c, env), checks))
    failed = False
    for check_name, ok, message, seconds in results:
        sys.stdout.write(f"  {'ok  ' if ok else 'FAIL'} {check_name}: {message} [{seconds:.0f}s]\n")
        failed = failed or not ok
    if failed:
        sys.stderr.write("step failed: re-derivation\n")
        raise SystemExit(1)


def run(label: str, command: list[str]) -> None:
    """Run one step and stop the program with its exit status if it fails.

    Parameters
    ----------
    label : str
        Name printed before the step.
    command : list of str
        Command line, executed in the repository root.
    """
    sys.stdout.write(f"== {label}\n")
    sys.stdout.flush()
    done = subprocess.run(command, cwd=ROOT)
    if done.returncode != 0:
        sys.stderr.write(f"step failed: {label} (exit {done.returncode})\n")
        raise SystemExit(done.returncode)


def main(argv: list[str] | None = None) -> int:
    """Run the five steps.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 when everything succeeded.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skip-slow", action="store_true", help="skip the Study 2c predictions")
    args = parser.parse_args(argv)
    start = time.time()
    sys.stdout.write("== re-derive from frozen outputs (temporary directory)\n")
    sys.stdout.flush()
    rederive(args.skip_slow)
    py = sys.executable
    run("tests", [py, "-m", "pytest", "-q"])
    run("article numbers", [py, "verify_paper_numbers.py"])
    run("research trail", [py, "verify_trail.py"])
    run("verify seal", [py, "make_provenance.py", "--verify"])
    sys.stdout.write(f"total wall time {time.time() - start:.0f}s\n")
    sys.stdout.write("provenance verified\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
