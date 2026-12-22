#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Seal the repository: one chain hash, a SHA256SUMS file and an in-toto statement.

Summary
-------
Bind code, tests, frozen evidence and frozen results to a single SHA-256 ``chain_hash`` and
publish the same digests in two standard formats, so that a reviewer can check the seal with
tools they already have.

Purpose
-------
The ``chain_hash`` is the SHA-256 of a canonical JSON document that lists the digest of every
sealed file. It depends on file bytes only, never on the machine, the clock or the Python
version. What does vary by machine or is upgraded after the seal (platform, Python version,
git commit, lock files, OpenTimestamps proofs, figures) is recorded under "Informational (NOT
hashed)" and never enters the chain.

The sealed set is declared in ``SEALED_ROOTS`` and ``SEALED_FILES`` below: ``code/``,
``scripts/``, ``tests/``, ``data/``, ``colab/``, ``timestamps/``, ``bundles/``,
``docs/research-trail/``, ``docs/paper/`` (the PDF and DOCX of the five editions of the
article), ``output/`` (every frozen result), ``pyproject.toml`` and the root
scripts. The four files this program writes, caches, ``.git``, virtual environments and
``*.egg-info`` directories are never sealed. The exported research trail,
``docs/research-trail/trail.public.jsonl``, is recorded but not sealed: it is rewritten after
every new link, it verifies itself (``verify_trail.py``) and its heads carry their own
timestamps, so sealing it would make the seal and the trail contain each other (ADR 0011).

Inputs
------
The files selected by the declaration above and, for the informational block only, the lock
files, the ``.ots`` proofs, any figure and the git state.

Outputs
-------
``output/hash-chain.md``, ``output/provenance.json``, ``output/SHA256SUMS.txt`` (one line per
sealed file, relative to the repository root; ``shasum -a 256 -c output/SHA256SUMS.txt`` must
pass when run from the root) and ``output/provenance.intoto.json`` (an in-toto Statement v1
whose subjects are the sealed files; unsigned, claims no SLSA level).

How to run
----------
``python make_provenance.py``            write the four files (seal).
``python make_provenance.py --verify``   recompute and exit non-zero on any changed, missing or
new sealed file, or on a seal file that no longer matches the sealed digests.

Status
------
Infrastructure (integrity seal); not a study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
ARTIFACT = "who-holds-the-lantern"

#: Declared sealed set: category -> directories (walked recursively) and single files.
SEALED_ROOTS: dict[str, list[str]] = {
    "code": ["code", "scripts"],
    "tests": ["tests"],
    "evidence": ["data", "colab", "timestamps", "bundles", "docs/research-trail", "docs/paper"],
    "results": ["output"],
}
SEALED_FILES: dict[str, list[str]] = {
    "code": ["pyproject.toml", "make_provenance.py", "run_all.py", "verify_trail.py"],
}
#: Files written by this program; they cannot be part of what they describe.
SEAL_FILES = [
    "output/hash-chain.md",
    "output/provenance.json",
    "output/SHA256SUMS.txt",
    "output/provenance.intoto.json",
]
#: Directory names and file names that are never sealed (caches, tooling, generated metadata).
EXCLUDED_DIRS = {"__pycache__", ".git", ".venv", ".pytest_cache", ".ruff_cache", ".run_all_tmp"}
EXCLUDED_NAMES = {".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc"}
#: Backups written by ``ots upgrade``; never sealed, recorded or published.
EXCLUDED_ENDINGS = (".ots.bak",)
#: Recorded but not hashed: machine-dependent, or upgraded after the seal.
INFORMATIONAL_FILES = ["uv.lock", "requirements.lock", "requirements.txt"]
#: The exported trail is self-verifying and rewritten after each link; see ADR 0011.
INFORMATIONAL_GLOBS = [
    "timestamps/*.ots",
    "output/figures/*",
    "docs/research-trail/trail.public.jsonl",
]
CATEGORY_TITLES = {
    "code": "Code (hashed)",
    "tests": "Tests (hashed)",
    "evidence": "Frozen evidence: data, notebooks, time-stamps, bundles, trail (hashed)",
    "results": "Frozen results (hashed)",
}


def sha256(path: Path) -> str:
    """Return the SHA-256 hex digest of a file.

    Parameters
    ----------
    path : pathlib.Path
        File to hash.

    Returns
    -------
    str
        Lowercase hex digest of the file bytes.
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def is_excluded(path: Path, root: Path) -> bool:
    """Tell whether a path is outside the sealed set by name.

    Parameters
    ----------
    path : pathlib.Path
        Candidate file.
    root : pathlib.Path
        Repository root.

    Returns
    -------
    bool
        True for caches, tooling directories, egg-info metadata, ``.pyc`` files, ``.ots.bak``
        backups and the four files this program writes.
    """
    rel = path.relative_to(root)
    if rel.as_posix() in SEAL_FILES:
        return True
    if path.name in EXCLUDED_NAMES or path.suffix in EXCLUDED_SUFFIXES:
        return True
    if path.name.endswith(EXCLUDED_ENDINGS):
        return True
    return any(part in EXCLUDED_DIRS or part.endswith(".egg-info") for part in rel.parts[:-1])


def category_files(category: str, root: Path) -> list[Path]:
    """List the sealed files of one category.

    Parameters
    ----------
    category : str
        Key of ``SEALED_ROOTS``.
    root : pathlib.Path
        Repository root.

    Returns
    -------
    list of pathlib.Path
        Sorted files, without excluded ones and without ``.ots`` proofs (informational).
    """
    found: set[Path] = set()
    for directory in SEALED_ROOTS.get(category, []):
        base = root / directory
        if base.is_dir():
            found.update(p for p in base.rglob("*") if p.is_file())
    for name in SEALED_FILES.get(category, []):
        if (root / name).is_file():
            found.add(root / name)
    informational = {p for pattern in INFORMATIONAL_GLOBS for p in root.glob(pattern)}
    return sorted(p for p in found if not is_excluded(p, root) and p not in informational)


def collect(root: Path = ROOT) -> dict[str, dict[str, str]]:
    """Hash every sealed file, grouped by category.

    Parameters
    ----------
    root : pathlib.Path, optional
        Repository root.

    Returns
    -------
    dict
        ``{category: {relative_path: sha256}}`` with sorted paths.
    """
    return {
        category: {
            p.relative_to(root).as_posix(): sha256(p) for p in category_files(category, root)
        }
        for category in SEALED_ROOTS
    }


def flat(sealed: dict[str, dict[str, str]]) -> dict[str, str]:
    """Merge the categories into one ``{path: sha256}`` mapping.

    Parameters
    ----------
    sealed : dict
        Output of ``collect``.

    Returns
    -------
    dict
        Sorted ``{path: sha256}``.
    """
    return dict(sorted((p, h) for files in sealed.values() for p, h in files.items()))


def chain_hash(sealed: dict[str, dict[str, str]]) -> str:
    """Compute the chain hash of a sealed-file table.

    Parameters
    ----------
    sealed : dict
        Output of ``collect``.

    Returns
    -------
    str
        SHA-256 hex digest of the canonical JSON of ``{"artifact": ..., "sealed": sealed}``.
    """
    canonical = json.dumps(
        {"artifact": ARTIFACT, "sealed": sealed}, sort_keys=True, ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def git_commit(root: Path = ROOT) -> str:
    """Return the current git commit, or ``"n/a"`` when there is none.

    Parameters
    ----------
    root : pathlib.Path, optional
        Repository root.

    Returns
    -------
    str
        Commit hash or ``"n/a"``.
    """
    try:
        done = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=10
        )
    except (OSError, subprocess.SubprocessError):
        return "n/a"
    return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else "n/a"


def informational(root: Path = ROOT) -> dict[str, Any]:
    """Collect what varies by machine or time; it is recorded but never hashed.

    Parameters
    ----------
    root : pathlib.Path, optional
        Repository root.

    Returns
    -------
    dict
        Platform, Python version, git commit and digests of lock files, ``.ots`` proofs and
        figures.
    """
    files = {f: sha256(root / f) for f in INFORMATIONAL_FILES if (root / f).is_file()}
    for pattern in INFORMATIONAL_GLOBS:
        for path in sorted(root.glob(pattern)):
            if path.is_file() and not is_excluded(path, root):
                files[path.relative_to(root).as_posix()] = sha256(path)
    return {
        "note": (
            "Recorded, not hashed: these values vary by machine or toolchain, or are upgraded "
            "after the seal (OpenTimestamps proofs), so folding them into chain_hash would "
            "break the guarantee."
        ),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "git_commit": git_commit(root),
        "informational_files_sha256": dict(sorted(files.items())),
    }


def render_sums(sealed: dict[str, dict[str, str]]) -> str:
    """Render the ``SHA256SUMS.txt`` text for a sealed-file table.

    Parameters
    ----------
    sealed : dict
        Output of ``collect``.

    Returns
    -------
    str
        One ``<digest>  <path>`` line per file, sorted by path.
    """
    return "".join(f"{h}  {p}\n" for p, h in flat(sealed).items())


def render_intoto(record: dict[str, Any]) -> str:
    """Render the in-toto statement for a provenance record.

    Parameters
    ----------
    record : dict
        The content of ``output/provenance.json``.

    Returns
    -------
    str
        JSON text of an in-toto Statement v1 with a SLSA provenance v1 predicate.
    """
    subjects = [{"name": p, "digest": {"sha256": h}} for p, h in flat(record["sealed"]).items()]
    lock = record["informational"]["informational_files_sha256"].get("uv.lock")
    deps = [{"uri": "uv.lock", "digest": {"sha256": lock}}] if lock else []
    statement = {
        "_type": "https://in-toto.io/Statement/v1",
        "subject": subjects,
        "predicateType": "https://slsa.dev/provenance/v1",
        "predicate": {
            "buildDefinition": {
                "buildType": "urn:who-holds-the-lantern:run_all.py",
                "externalParameters": {"entrypoint": "python run_all.py"},
                "internalParameters": {},
                "resolvedDependencies": deps,
            },
            "runDetails": {
                "builder": {"id": "urn:who-holds-the-lantern:make_provenance.py"},
                "metadata": {"invocationId": "unsigned-local-seal"},
                "byproducts": [{"name": "chain_hash", "digest": {"sha256": record["chain_hash"]}}],
            },
        },
    }
    return json.dumps(statement, indent=2, sort_keys=True) + "\n"


def render_markdown(record: dict[str, Any]) -> str:
    """Render ``output/hash-chain.md`` for a provenance record.

    Parameters
    ----------
    record : dict
        The content of ``output/provenance.json``.

    Returns
    -------
    str
        Markdown text for humans.
    """
    lines = [
        "# Hash chain",
        "",
        f"- **chain_hash** (SHA-256 over code, tests, frozen evidence and frozen results): "
        f"`{record['chain_hash']}`",
        "- Recompute with `python make_provenance.py --verify`; cross-check with "
        "`shasum -a 256 -c output/SHA256SUMS.txt` from the repository root.",
        "- The chain depends on file bytes only. `python run_all.py` re-derives what can be "
        "re-derived and must end with the seal verified.",
        "",
    ]
    for category in SEALED_ROOTS:  # fixed order, independent of how the JSON was read back
        lines += [f"## {CATEGORY_TITLES[category]}", ""]
        lines += [f"- `{h}`  {p}" for p, h in sorted(record["sealed"][category].items())]
        lines.append("")
    info = record["informational"]
    lines += [
        "## Informational (NOT hashed)",
        "",
        f"- {info['note']}",
        f"- platform: `{info['platform']}`",
        f"- python: `{info['python']}`",
        f"- git_commit: `{info['git_commit']}`",
    ]
    lines += [f"- `{h}`  {p}" for p, h in sorted(info["informational_files_sha256"].items())]
    return "\n".join(lines) + "\n"


def seal(root: Path = ROOT) -> dict[str, Any]:
    """Write the four seal files.

    Parameters
    ----------
    root : pathlib.Path, optional
        Repository root.

    Returns
    -------
    dict
        The provenance record that was written.
    """
    sealed = collect(root)
    record: dict[str, Any] = {
        "artifact": ARTIFACT,
        "chain_hash": chain_hash(sealed),
        "sealed": sealed,
        "informational": informational(root),
    }
    out = root / "output"
    out.mkdir(exist_ok=True)
    (out / "provenance.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out / "hash-chain.md").write_text(render_markdown(record), encoding="utf-8")
    (out / "SHA256SUMS.txt").write_text(render_sums(sealed), encoding="utf-8")
    (out / "provenance.intoto.json").write_text(render_intoto(record), encoding="utf-8")
    return record


def verify(root: Path = ROOT) -> list[str]:
    """Recompute the seal and list every discrepancy.

    Parameters
    ----------
    root : pathlib.Path, optional
        Repository root.

    Returns
    -------
    list of str
        One message per changed, missing or new sealed file and per seal file that does not
        match; empty when the seal holds.
    """
    stored_path = root / "output" / "provenance.json"
    if not stored_path.is_file():
        return ["output/provenance.json is missing"]
    stored = json.loads(stored_path.read_text(encoding="utf-8"))
    problems: list[str] = [f"{n}: missing" for n in SEAL_FILES if not (root / n).is_file()]
    current = collect(root)
    old, new = flat(stored["sealed"]), flat(current)
    for path in sorted(old.keys() | new.keys()):
        if path not in new:
            problems.append(f"{path}: sealed file is missing")
        elif path not in old:
            problems.append(f"{path}: file is not in the seal (new)")
        elif old[path] != new[path]:
            problems.append(f"{path}: content changed since the seal")
    if chain_hash(current) != stored["chain_hash"]:
        problems.append("chain_hash differs from output/provenance.json")
    expected = {
        "output/SHA256SUMS.txt": render_sums(stored["sealed"]),
        "output/provenance.intoto.json": render_intoto(stored),
        "output/hash-chain.md": render_markdown(stored),
    }
    for rel, text in expected.items():
        target = root / rel
        if target.is_file() and target.read_text(encoding="utf-8") != text:
            problems.append(f"{rel}: does not match output/provenance.json")
    return problems


def main(argv: list[str] | None = None) -> int:
    """Seal or verify according to the command line.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 on success; 1 when ``--verify`` finds a discrepancy.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--verify", action="store_true", help="recompute and compare, no writes")
    args = parser.parse_args(argv)
    if args.verify:
        problems = verify()
        if problems:
            sys.stderr.write("seal does NOT hold:\n" + "".join(f"  {p}\n" for p in problems))
            return 1
        stored = json.loads((ROOT / "output" / "provenance.json").read_text(encoding="utf-8"))
        sys.stdout.write(f"seal holds: chain_hash {stored['chain_hash']}\n")
        return 0
    record = seal()
    count = sum(len(files) for files in record["sealed"].values())
    sys.stdout.write(f"sealed {count} files: chain_hash {record['chain_hash']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
