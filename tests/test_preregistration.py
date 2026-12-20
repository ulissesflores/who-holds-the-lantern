# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Guard the frozen pre-registration.

Purpose: the SHA-256 of ``data/PREREGISTRATION.md`` was timestamped (OpenTimestamps +
RFC 3161) before any simulation or training ran. Editing the frozen file would silently void
that proof, so this test recomputes the hash and compares it with
``timestamps/preregistration.sha256``. Amendments live in
``data/PREREGISTRATION-AMENDMENTS.md``, dated and timestamped separately.

Run: ``pytest tests/test_preregistration.py``.
Author: Carlos Ulisses Flores (ORCID 0000-0002-6034-7765).
"""

import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_preregistration_hash_matches_timestamped_value():
    """The pre-registration on disk is byte-identical to the timestamped one."""
    expected = (ROOT / "timestamps" / "preregistration.sha256").read_text().split()[0]
    actual = hashlib.sha256((ROOT / "data" / "PREREGISTRATION.md").read_bytes()).hexdigest()
    assert actual == expected


@pytest.mark.parametrize(
    ("stamp", "document"),
    [
        ("amendment-1.sha256", "PREREGISTRATION-AMENDMENTS.md"),
        ("amendment-2.sha256", "PREREGISTRATION-AMENDMENT-2.md"),
        ("amendment-3.sha256", "PREREGISTRATION-AMENDMENT-3.md"),
        ("amendment-4.sha256", "PREREGISTRATION-AMENDMENT-4.md"),
    ],
)
def test_amendment_hash_matches_timestamped_value(stamp, document):
    """Each amendment on disk is byte-identical to the one that was timestamped."""
    expected = (ROOT / "timestamps" / stamp).read_text().split()[0]
    actual = hashlib.sha256((ROOT / "data" / document).read_bytes()).hexdigest()
    assert actual == expected
