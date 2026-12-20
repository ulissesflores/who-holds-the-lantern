# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests that tie every number of the article to the frozen result files.

Summary
-------
One assertion per entry of ``data/paper_numbers.json``: the value is recomputed from the source
file and compared with the number printed in the article after the article's own rounding. A
second test checks the recorded SHA-256 of every source file and script.

Purpose
-------
Fail if code, data and article diverge. An entry whose ``status`` is ``diverges`` records a
number of the article that does not match the frozen data; its test is a strict expected
failure, so the suite reports it as ``xfailed`` and turns red when the article or the data
changes and the number starts to match (the entry must then be updated).

Inputs
------
``data/paper_numbers.json`` and the files it names; the recomputation logic lives in
``verify_paper_numbers.py`` at the repository root.

Outputs
-------
None; pass, fail or expected failure.

How to run
----------
``pytest tests/test_paper_numbers.py``

Status
------
Post hoc verification of the article; not a study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "verify_paper_numbers", ROOT / "verify_paper_numbers.py"
)
verify = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verify)

ENTRIES = verify.load_entries()


def _param(entry):
    """Wrap an entry as a pytest parameter, marking known divergences as strict xfail.

    Parameters
    ----------
    entry : dict
        Entry of ``paper_numbers.json``.

    Returns
    -------
    _pytest.mark.structures.ParameterSet
        Parameter with the entry id as test id.
    """
    marks = []
    if entry.get("status") == "diverges":
        marks.append(pytest.mark.xfail(strict=True, reason=entry.get("note", "diverges")))
    return pytest.param(entry, id=entry["id"], marks=marks)


def test_entries_are_well_formed():
    """Ids are unique and every entry carries the fields the verifier needs."""
    ids = [e["id"] for e in ENTRIES]
    assert len(ids) == len(set(ids)) > 100
    for e in ENTRIES:
        for key in ("where", "printed", "value", "source_file", "key", "compute", "source_sha256"):
            assert key in e, (e["id"], key)
        assert e.get("relation") or e["rounding"], e["id"]
        assert (e["script"] is None) == (e["script_sha256"] is None), e["id"]


def test_source_and_script_hashes_match_the_disk():
    """Every recorded SHA-256 of a source file or script equals the file on disk."""
    assert verify.check_hashes(ENTRIES) == []


@pytest.mark.parametrize("entry", [_param(e) for e in ENTRIES])
def test_number_matches_frozen_data(entry):
    """The article's number equals the value recomputed from its source file, after rounding."""
    recomputed = verify.recompute(entry)
    assert verify.matches(entry, recomputed), (entry["printed"], recomputed)
