# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the integrity seal and of the comparison used by the single entry point.

Summary
-------
Checks that ``make_provenance.py`` detects a changed, a new and a missing sealed file in a
scratch tree, that its exclusions hold, that the seal of this repository holds, that
``run_all.py`` compares recomputed files as documented (including the Study 2c rule of ADR 0014),
and that the Linux regenerations kept in ``output/crossplatform/linux-x86_64/`` pass that
comparison with the numbers ADR 0014 and ``REPRODUCIBILITY.md`` print.

Purpose
-------
The seal is only worth something if tampering is caught; these tests exercise that path on a
throw-away tree so that the repository files are never modified.

Inputs
------
``make_provenance.py`` and ``run_all.py`` at the repository root; ``output/provenance.json``
for the live check; ``data/study2c_predictions.json``, ``output/study4/decision.json`` and
``output/crossplatform/linux-x86_64/`` for the comparison rules.

Outputs
-------
Pass or fail; nothing is written outside pytest's temporary directories.

How to run
----------
``uv run --project . --python 3.12 --extra dev python -m pytest tests/test_provenance.py -q``

Status
------
Infrastructure test; not a study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str):
    """Import a root-level script by file name.

    Parameters
    ----------
    name : str
        Module file name without ``.py``.

    Returns
    -------
    module
        The imported module.
    """
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mp = load("make_provenance")
ra = load("run_all")


def scratch(tmp: Path) -> Path:
    """Build a small tree that follows the declared layout.

    Parameters
    ----------
    tmp : pathlib.Path
        Empty directory.

    Returns
    -------
    pathlib.Path
        The tree root.
    """
    for rel, text in {
        "code/pkg/a.py": "x = 1\n",
        "scripts/s.py": "y = 2\n",
        "tests/test_a.py": "def test_a():\n    pass\n",
        "data/d.json": "{}\n",
        "timestamps/t.sha256": "00  d.json\n",
        "timestamps/t.sha256.ots": "proof\n",
        "output/results.json": "[1]\n",
        "pyproject.toml": "[project]\n",
    }.items():
        path = tmp / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return tmp


def test_scratch_seal_holds_then_detects_changes(tmp_path):
    """Sealing a scratch tree verifies, and a change, a new file and a deletion are caught."""
    root = scratch(tmp_path)
    mp.seal(root)
    assert mp.verify(root) == []
    (root / "data/d.json").write_text('{"changed": true}\n')
    assert any("data/d.json: content changed" in p for p in mp.verify(root))
    (root / "data/d.json").write_text("{}\n")
    (root / "data/new.json").write_text("{}\n")
    assert any("data/new.json: file is not in the seal" in p for p in mp.verify(root))
    (root / "data/new.json").unlink()
    (root / "scripts/s.py").unlink()
    assert any("scripts/s.py: sealed file is missing" in p for p in mp.verify(root))


def test_exclusions_and_informational(tmp_path):
    """Caches, egg-info, seal files and OpenTimestamps proofs stay out of the chain."""
    root = scratch(tmp_path)
    (root / "code/__pycache__").mkdir()
    (root / "code/__pycache__/a.pyc").write_text("c")
    (root / "code/pkg.egg-info").mkdir()
    (root / "code/pkg.egg-info/PKG-INFO").write_text("m")
    (root / "timestamps/t.sha256.ots.bak").write_text("backup\n")
    record = mp.seal(root)
    names = set(mp.flat(record["sealed"]))
    assert names == {
        "code/pkg/a.py",
        "scripts/s.py",
        "tests/test_a.py",
        "data/d.json",
        "timestamps/t.sha256",
        "output/results.json",
        "pyproject.toml",
    }
    info = record["informational"]["informational_files_sha256"]
    assert "timestamps/t.sha256.ots" in info
    assert not any(name.endswith(".bak") for name in info)
    # The ``.ots`` proof may be upgraded later without breaking the seal.
    (root / "timestamps/t.sha256.ots").write_text("upgraded proof\n")
    assert mp.verify(root) == []


def test_sums_file_matches_chain(tmp_path):
    """Every line of SHA256SUMS.txt equals the digest recorded in the provenance record."""
    root = scratch(tmp_path)
    record = mp.seal(root)
    lines = (root / "output/SHA256SUMS.txt").read_text().splitlines()
    flat = mp.flat(record["sealed"])
    assert len(lines) == len(flat)
    for line in lines:
        digest, path = line.split("  ", 1)
        assert flat[path] == digest == mp.sha256(root / path)
    statement = json.loads((root / "output/provenance.intoto.json").read_text())
    assert statement["_type"] == "https://in-toto.io/Statement/v1"
    assert {s["name"] for s in statement["subject"]} == set(flat)


def test_repository_seal_holds():
    """The committed seal of this repository matches its files."""
    assert mp.verify(ROOT) == []


def test_run_all_comparison(tmp_path):
    """Byte-identical files match; numeric noise passes only where tolerance is allowed."""
    frozen, new = tmp_path / "f.json", tmp_path / "n.json"
    frozen.write_text('{"a": 1.0, "b": "x", "c": [1, 2.5]}')
    new.write_text('{"a": 1.0, "b": "x", "c": [1, 2.5]}')
    assert ra.compare(new, frozen, False) == (True, "identical bytes")
    new.write_text('{"a": 1.0000000000001, "b": "x", "c": [1, 2.5]}')
    assert ra.compare(new, frozen, False)[0] is False
    assert ra.compare(new, frozen, True)[0] is True
    new.write_text('{"a": 1.1, "b": "x", "c": [1, 2.5]}')
    assert ra.compare(new, frozen, True)[0] is False
    new.write_text('{"a": 1.0, "b": "y", "c": [1, 2.5]}')
    assert ra.compare(new, frozen, True)[0] is False
    assert ra.compare(tmp_path / "missing.json", frozen, True)[0] is False
    frozen.write_text('{"a": 1.0, "b": "x"}')
    new.write_text('{"a": 2.0, "b": "x"}')
    assert ra.compare(new, frozen, True, lambda n, f: (True, "rule used")) == (True, "rule used")


def _cell(doc: dict, where: tuple[int, int]) -> dict:
    """Return the entry ``(world index, sigma index)`` of a Study 2c predictions document.

    Parameters
    ----------
    doc : dict
        Parsed ``data/study2c_predictions.json`` or a copy of it.
    where : tuple of int
        World index and index in its ``per_sigma`` list.

    Returns
    -------
    dict
        The ``per_sigma`` entry.
    """
    return doc["worlds"][where[0]]["per_sigma"][where[1]]


def test_run_all_study2c_rule():
    """Exempt values may differ and are reported; anything else, or a non-finite value, may not."""
    from lantern import study2c

    assert ra.STUDY2C_BAND_MIN_GAP == study2c.BAND_MIN_GAP
    frozen = json.loads((ROOT / "data/study2c_predictions.json").read_text())
    cells = [(i, j) for i, w in enumerate(frozen["worlds"]) for j in range(len(w["per_sigma"]))]

    def gap(c, m="A"):
        """Smallest spectral gap of modality ``m`` in cell ``c`` over the two replicates."""
        mod = _cell(frozen, c)["modalities"][m]
        return min(mod["gap_k"], mod["gap_k_rep2"])

    read = next(c for c in cells if _cell(frozen, c)["modalities"]["A"]["band"])
    exempt = next(
        c
        for c in cells
        if gap(c) < study2c.BAND_MIN_GAP and not _cell(frozen, c)["alternatives"]["discriminating"]
    )
    wide, wide_m = next(
        (c, m)
        for c in cells
        for m, mod in _cell(frozen, c)["modalities"].items()
        if not mod["band"] and gap(c, m) >= study2c.BAND_MIN_GAP
    )
    new = copy.deepcopy(frozen)
    _cell(new, exempt)["modalities"]["A"]["V_k"][0][0] += 1.0
    _cell(new, exempt)["alternatives"]["pca"]["R"] += 0.1
    ok, message = ra.compare_study2c_predictions(new, frozen)
    assert ok and "2 values where the spectral gap is below the band minimum differ" in message
    for where, edit in (
        (read, lambda e: e["modalities"]["A"]["V_k"][0].__setitem__(0, 9.0)),
        (wide, lambda e: e["modalities"][wide_m]["V_k"][0].__setitem__(0, 9.0)),
        (exempt, lambda e: e["modalities"]["A"]["V_k"][0].__setitem__(0, float("nan"))),
        (exempt, lambda e: e["modalities"]["A"].__setitem__("band", True)),
        (exempt, lambda e: e["modalities"]["A"]["eigenvalues"].__setitem__(0, 9.0)),
    ):
        new = copy.deepcopy(frozen)
        edit(_cell(new, where))
        assert ra.compare_study2c_predictions(new, frozen)[0] is False, where


def _differing_leaves(a, b, path=()):
    """List every leaf where two parsed JSON documents differ at all.

    Parameters
    ----------
    a, b : object
        Values produced by ``json.loads``.
    path : tuple
        Keys and list indices from the root.

    Returns
    -------
    list of tuple
        ``(path, a, b)`` for each differing leaf (a structural change counts as one leaf).
    """
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [d for k in a for d in _differing_leaves(a[k], b[k], (*path, k))]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [
            d
            for i, (x, y) in enumerate(zip(a, b, strict=True))
            for d in _differing_leaves(x, y, (*path, i))
        ]
    return [] if a == b else [(path, a, b)]


def test_cross_platform_evidence():
    """The Linux regenerations pass ``run_all.py`` and give the numbers ADR 0014 prints."""
    linux = ROOT / "output/crossplatform/linux-x86_64"
    frozen_4 = ROOT / "output/study4/decision.json"
    assert ra.compare(linux / "study4_decision.json", frozen_4, True)[0] is True
    leaves = _differing_leaves(
        json.loads((linux / "study4_decision.json").read_text()), json.loads(frozen_4.read_text())
    )
    assert len(leaves) == 4
    assert {p[-1] for p, _, _ in leaves} == {"primary_effective_rank"}
    assert max(abs(x - y) / abs(y) for _, x, y in leaves) < 2e-15

    frozen_path = ROOT / "data/study2c_predictions.json"
    frozen = json.loads(frozen_path.read_text())
    new = json.loads((linux / "study2c_predictions.json").read_text())
    ok, message = ra.compare(
        linux / "study2c_predictions.json", frozen_path, True, ra.compare_study2c_predictions
    )
    assert ok and "1999 values where the spectral gap is below the band minimum" in message
    strict, loose = [], []
    ra._walk_study2c(new, frozen, (), ra.study2c_unread(frozen), strict, loose)
    assert strict == [] and len(loose) == 1999

    def cell_gap(path):
        """Smallest gap over the modalities and replicates of the cell that holds ``path``."""
        mods = _cell(frozen, (path[1], path[3]))["modalities"].values()
        return min(min(m["gap_k"], m["gap_k_rep2"]) for m in mods)

    zero = [d for p, d in loose if cell_gap(p) == 0.0]
    rest = [(cell_gap(p), d) for p, d in loose if cell_gap(p) > 0.0]
    assert len(zero) == 1728 and 6.4 < max(zero) < 6.5
    assert len(rest) == 271 and max(d for _, d in rest) < 1.3e-9
    assert 3.9e-7 < min(g for g, _ in rest) and max(g for g, _ in rest) < 5.2e-5
    entries = [e for w in frozen["worlds"] for e in w["per_sigma"]]
    assert sum(m["band"] for e in entries for m in e["modalities"].values()) == 55
    assert sum(c["band"] for e in entries for c in e["cross"].values()) == 30
    assert sum(e["alternatives"]["discriminating"] for e in entries) == 7
