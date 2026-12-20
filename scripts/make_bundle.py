# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Build the deterministic code bundle that the registered grid runs from.

Summary
-------
Packs ``code/``, ``scripts/`` and ``pyproject.toml`` into one ``tar.gz`` whose bytes depend only
on the file contents: sorted entries, fixed modification time, fixed owner and mode, no gzip
timestamp.

Purpose
-------
Let the hash of the exact code that produces the registered results be recorded before the
run, and re-verified on the hosted runtime before it starts.

Inputs
------
The repository tree (caches and ``*.egg-info`` are skipped).

Outputs
-------
``<out>/lantern-study2-<first 12 hex of sha256>.tar.gz``; the full SHA-256 and the path are
printed.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/make_bundle.py``
with ``--out <dir outside repo>``.

Status
------
Registered infrastructure (Study 2, Amendment 2.5).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = ("code", "scripts", "pyproject.toml")
SKIP_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache"}
FIXED_MTIME = 1_765_756_800  # 2025-12-15T00:00:00Z, a constant


def collect(root: Path) -> list[Path]:
    """List the files to pack, in sorted order.

    Parameters
    ----------
    root : pathlib.Path
        Repository root.

    Returns
    -------
    list of pathlib.Path
        Absolute paths, sorted by their path relative to ``root``.
    """
    files = []
    for name in INCLUDE:
        top = root / name
        paths = [top] if top.is_file() else sorted(top.rglob("*"))
        for f in paths:
            rel = f.relative_to(root)
            skip = SKIP_PARTS & set(rel.parts) or any(p.endswith(".egg-info") for p in rel.parts)
            if f.is_file() and not skip and f.suffix != ".pyc":
                files.append(f)
    return sorted(files, key=lambda f: f.relative_to(root).as_posix())


def build(root: Path) -> bytes:
    """Build the bundle bytes.

    Parameters
    ----------
    root : pathlib.Path
        Repository root.

    Returns
    -------
    bytes
        The deterministic ``tar.gz`` content.
    """
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for f in collect(root):
            data = f.read_bytes()
            info = tarfile.TarInfo(f"lantern-study2/{f.relative_to(root).as_posix()}")
            info.size, info.mtime, info.mode = len(data), FIXED_MTIME, 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0, compresslevel=9) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def main(argv: list[str] | None = None) -> int:
    """Build the bundle, name it after its hash and print the hash.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; ``--out`` is the output directory (must be outside the repository).

    Returns
    -------
    int
        Exit code (0 on success, 2 if ``--out`` is inside the repository).
    """
    ap = argparse.ArgumentParser(description="Build the deterministic Study 2 code bundle.")
    ap.add_argument("--out", type=Path, required=True, help="directory outside the repository")
    args = ap.parse_args(argv)
    out_dir = args.out.resolve()
    if out_dir == ROOT or ROOT in out_dir.parents:
        sys.stderr.write("refused: --out must be outside the repository\n")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    blob = build(ROOT)
    digest = hashlib.sha256(blob).hexdigest()
    path = out_dir / f"lantern-study2-{digest[:12]}.tar.gz"
    path.write_bytes(blob)
    print(f"{digest}  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
