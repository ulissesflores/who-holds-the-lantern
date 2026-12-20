# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run the upstream theory test suite at the pinned commit (Study 1, upstream half).

Summary
-------
Clones the authors' public code, checks out the pinned commit, runs ``tests/test_theory.py``
and records the outcome.

Purpose
-------
Reproduce, unchanged, the authors' own checks of the paper's theory so that the independent
re-derivations in ``code/lantern/theory.py`` have a reference point.

Inputs
------
None. Needs network access to GitHub and the packages numpy, torch, scipy and pytest in the
current interpreter. The upstream ``conftest.py`` and ``prh/__init__.py`` import the full
training stack (pyarrow, transformers, PIL, stable-pretraining), which the theory tests do not
use. So pytest runs with ``--noconftest`` and ``prh`` is registered as a bare namespace package,
which loads ``prh/theory.py`` unmodified. The only autouse fixture lost this way seeds torch,
and the one test that draws torch random numbers seeds itself.

Outputs
-------
``output/study1/upstream.json`` (commit, test-function count, case count, passed, failed,
library versions) and ``output/study1/upstream.log`` (pytest output, temporary path replaced
by ``<tmp>``).

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study1_upstream.py``

Status
------
Registered (Study 1, confirmatory by design; see ``data/PREREGISTRATION.md`` and Amendment 1.1).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

UPSTREAM_URL = "https://github.com/galilai-group/prh-proof"
PINNED_COMMIT = "5f660895d370083eeecb6a8da86407835cf50ceb"
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "output" / "study1"
_RESULT_LINE = re.compile(r"^(\S+::\S+)\s+(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)", re.M)


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Run a command, capturing text output.

    Parameters
    ----------
    cmd : list of str
        Command and arguments.
    cwd : pathlib.Path, optional
        Working directory.

    Returns
    -------
    subprocess.CompletedProcess
        Completed process with ``stdout`` and ``stderr`` as text.
    """
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def main(argv: list[str] | None = None) -> int:
    """Clone, pin, test and record.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments. ``--source`` is a git URL or local path to clone from instead of
        GitHub (a mirror of the same repository); the clone still goes into a temporary
        directory and HEAD is asserted to equal the pinned commit.

    Returns
    -------
    int
        Process exit code (0 when every upstream case passed).
    """
    ap = argparse.ArgumentParser(description="Run the upstream theory tests at the pinned commit.")
    ap.add_argument("--source", default=UPSTREAM_URL, help="git URL or path to clone from")
    args = ap.parse_args(argv)
    source = args.source
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "prh-proof"
        for _attempt in range(4):  # the host occasionally drops a long HTTP/2 transfer
            clone = _run(
                ["git", "-c", "http.version=HTTP/1.1", "clone", "--quiet", source, str(repo)]
            )
            if not clone.returncode:
                break
            shutil.rmtree(repo, ignore_errors=True)
        if clone.returncode:
            sys.stderr.write(clone.stderr)
            return 2
        checkout = _run(["git", "checkout", "--quiet", PINNED_COMMIT], cwd=repo)
        if checkout.returncode:
            sys.stderr.write(checkout.stderr)
            return 2
        head = _run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()
        assert head == PINNED_COMMIT, f"HEAD {head} != pinned {PINNED_COMMIT}"
        # The package __init__ imports the whole training stack; the theory module needs only numpy.
        # Register ``prh`` as a bare namespace so that ``from prh import theory``
        # loads theory.py unmodified.
        runner = (
            "import sys, types, pytest; m = types.ModuleType('prh'); m.__path__ = [sys.argv[1]]; "
            "sys.modules['prh'] = m; "
            "sys.exit(pytest.main(['-v', '--noconftest', '-p', 'no:cacheprovider', "
            "'tests/test_theory.py']))"
        )
        proc = _run([sys.executable, "-c", runner, str(repo / "prh")], cwd=repo)
        log = proc.stdout + proc.stderr
        for variant in sorted(
            {tmp, str(Path(tmp).resolve()), "/private" + tmp}, key=len, reverse=True
        ):
            log = log.replace(variant, "<tmp>")
        log = log.replace(str(Path.home()), "<home>")
        log = re.sub(r"(?<=-- )\S*python\S*", "<python>", log, count=1)
    results = _RESULT_LINE.findall(log)
    functions = {re.sub(r"\[.*\]$", "", node) for node, _ in results}
    passed = sum(1 for _, status in results if status == "PASSED")
    failed = sum(1 for _, status in results if status in ("FAILED", "ERROR"))
    record = {
        "upstream": UPSTREAM_URL,
        "source": "github" if source == UPSTREAM_URL else "local-mirror",
        "commit": head,
        "test_functions": len(functions),
        "cases": len(results),
        "passed": passed,
        "failed": failed,
        "pytest_exit_code": proc.returncode,
        "python": sys.version.split()[0],
        "numpy": version("numpy"),
        "torch": version("torch"),
        "scipy": version("scipy"),
        "pytest": version("pytest"),
    }
    (OUT_DIR / "upstream.json").write_text(json.dumps(record, indent=2) + "\n")
    (OUT_DIR / "upstream.log").write_text(log)
    print(json.dumps(record, indent=2))
    return 0 if proc.returncode == 0 and failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
