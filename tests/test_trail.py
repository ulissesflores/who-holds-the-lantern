# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Guard the public projection of the research trail.

Purpose: ``verify_trail.py`` must accept the published trail (every Merkle root, chained head,
timestamped head and code bundle checks out) and must reject any altered leaf, root, head or
bundle. Inputs: ``docs/research-trail/trail.public.jsonl``, ``timestamps/``, ``bundles/``.
Outputs: none (assertions only).

Run: ``pytest tests/test_trail.py``.
Status: infrastructure test. Author: Carlos Ulisses Flores (ORCID 0000-0002-6034-7765).
"""

import copy
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("verify_trail", ROOT / "verify_trail.py")
vt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vt)


def test_published_trail_verifies():
    """The published projection, its timestamped heads and the bundles all verify."""
    links = vt.load_trail()
    assert vt.check_chain(links) == []
    assert vt.check_stamps(links)[1] == []
    assert vt.check_bundles(links)[1] == []
    assert vt.main() == 0


def test_every_timestamped_head_is_in_the_trail():
    """Each timestamp file names a head that belongs to the trail."""
    report, problems = vt.check_stamps(vt.load_trail())
    stamps = list((ROOT / "timestamps").glob("research-trail-head*.sha256"))
    assert problems == [] and len(report) == len(stamps) > 0


def test_altered_disclosed_leaf_is_rejected():
    """Changing the hash of one disclosed file breaks that link's root."""
    links = copy.deepcopy(vt.load_trail())
    leaf = next(x for x in links[-1]["leaves"] if "path" in x)
    leaf["sha256"] = "0" * 64
    assert any("Merkle root" in p for p in vt.check_chain(links))


def test_altered_opaque_leaf_is_rejected():
    """Changing one undisclosed leaf hash breaks that link's root."""
    links = copy.deepcopy(vt.load_trail())
    link = next(lk for lk in links if any("leaf" in x for x in lk["leaves"]))
    leaf = next(x for x in link["leaves"] if "leaf" in x)
    leaf["leaf"] = "f" * 64
    assert any("Merkle root" in p for p in vt.check_chain(links))


def test_broken_link_is_rejected():
    """A head that does not chain to the previous one is caught."""
    links = copy.deepcopy(vt.load_trail())
    links[5]["prev"] = links[3]["head"]
    problems = vt.check_chain(links)
    assert any("link 5" in p for p in problems)


def test_merkle_root_matches_rfc6962_small_cases():
    """The tree hash follows RFC 6962 for zero, one and three leaves."""
    import hashlib

    a, b, c = (hashlib.sha256(bytes([i])).digest() for i in range(3))
    assert vt.merkle_root([]) == hashlib.sha256(b"").digest()
    assert vt.merkle_root([a]) == a
    ab = hashlib.sha256(b"\x01" + a + b).digest()
    assert vt.merkle_root([a, b, c]) == hashlib.sha256(b"\x01" + ab + c).digest()
