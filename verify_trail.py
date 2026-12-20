# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Verify the public projection of the hash-chained research trail.

Summary
-------
Recomputes every link of ``docs/research-trail/trail.public.jsonl`` from its leaves, checks the
chain of heads, matches every timestamped head in ``timestamps/`` to a link, and matches every
code bundle in ``bundles/`` to a disclosed leaf. Standard library only.

Purpose
-------
Each link of the research trail is an RFC 6962 Merkle tree over (path, SHA-256) leaves of the
files registered at that step, plus one leaf that commits to the link's date, stage and note.
The public projection discloses the leaves of files in this repository (paths starting with
``repo/``) and of the code bundles; every other leaf (private notes, reviews, sources) is
replaced by its leaf hash ``SHA-256(0x00 || path || 0x00 || file_hash)``, which reveals neither
the path nor the content. The Merkle root and the chained head of every link can still be
recomputed, so the heads timestamped with OpenTimestamps and RFC 3161 can be checked by anyone.

Inputs
------
``docs/research-trail/trail.public.jsonl``, ``timestamps/research-trail-head*.sha256``,
``bundles/*.tar.gz`` and, for an informational report, the files on disk.

Outputs
-------
A report on stdout. Exit code 0 when the chain, every timestamped head and every bundle check
out; 1 otherwise. The comparison of disclosed files with the files on disk is informational,
because a file registered early (for example a test later extended) may legitimately change
afterwards and be registered again in a later link.

How to run
----------
``python verify_trail.py`` (from the repository root).

Status
------
Infrastructure (verification of the research trail); not a study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRAIL = ROOT / "docs" / "research-trail" / "trail.public.jsonl"
LEAF, NODE, LINK = b"\x00", b"\x01", b"\x02"
REPO_PREFIX = "repo/"


def sha256_file(path: Path) -> str:
    """Return the hex SHA-256 of a file's bytes.

    Parameters
    ----------
    path : Path
        File to hash.

    Returns
    -------
    str
        Hex digest.
    """
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def leaf_hash(path: str, file_hash: str) -> bytes:
    """Return the RFC 6962 leaf hash of one (path, file hash) entry.

    Parameters
    ----------
    path : str
        Path as registered in the trail.
    file_hash : str
        Hex SHA-256 of the file.

    Returns
    -------
    bytes
        ``SHA-256(0x00 || path || 0x00 || raw file hash)``.
    """
    entry = path.encode("utf-8") + b"\x00" + bytes.fromhex(file_hash)
    return hashlib.sha256(LEAF + entry).digest()


def merkle_root(leaves: list[bytes]) -> bytes:
    """Return the RFC 6962 Merkle tree hash of a list of leaf hashes.

    Parameters
    ----------
    leaves : list of bytes
        Leaf hashes in tree order.

    Returns
    -------
    bytes
        The 32-byte root.
    """
    n = len(leaves)
    if n == 0:
        return hashlib.sha256(b"").digest()
    if n == 1:
        return leaves[0]
    k = 1
    while k < n:
        k <<= 1
    k >>= 1
    return hashlib.sha256(NODE + merkle_root(leaves[:k]) + merkle_root(leaves[k:])).digest()


def chain_head(prev: str, tree: str) -> str:
    """Return the head that links a tree root to the previous head.

    Parameters
    ----------
    prev : str
        Hex head of the previous link, empty for the first link.
    tree : str
        Hex Merkle root of this link.

    Returns
    -------
    str
        The root itself for the first link, else ``SHA-256(0x02 || prev || tree)`` in hex.
    """
    if not prev:
        return tree
    return hashlib.sha256(LINK + bytes.fromhex(prev) + bytes.fromhex(tree)).hexdigest()


def load_trail(path: Path = TRAIL) -> list[dict]:
    """Read the public trail.

    Parameters
    ----------
    path : Path
        JSON Lines file, one link per line.

    Returns
    -------
    list of dict
        The links in file order.
    """
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def check_chain(links: list[dict]) -> list[str]:
    """Recompute every root and head; return the problems found.

    Parameters
    ----------
    links : list of dict
        Links of the public trail.

    Returns
    -------
    list of str
        One message per failed check; empty when the chain verifies.
    """
    problems = []
    prev = ""
    for i, link in enumerate(links):
        if link["seq"] != i:
            problems.append(f"link {i}: sequence number {link['seq']}")
        if link["prev"] != prev:
            problems.append(f"link {i}: previous head does not match")
        leaves = [
            leaf_hash(x["path"], x["sha256"]) if "path" in x else bytes.fromhex(x["leaf"])
            for x in link["leaves"]
        ]
        disclosed = [x["path"] for x in link["leaves"] if "path" in x]
        if disclosed != sorted(disclosed):
            problems.append(f"link {i}: disclosed leaves are not in path order")
        tree = merkle_root(leaves).hex()
        if tree != link["tree"]:
            problems.append(f"link {i}: Merkle root does not match")
        head = chain_head(link["prev"], tree)
        if head != link["head"]:
            problems.append(f"link {i}: head does not match")
        prev = link["head"]
    return problems


def check_stamps(links: list[dict]) -> tuple[list[str], list[str]]:
    """Match every timestamped head to a link of the trail.

    Parameters
    ----------
    links : list of dict
        Links of the public trail.

    Returns
    -------
    tuple of (list of str, list of str)
        Report lines and problems.
    """
    heads = {link["head"]: link["seq"] for link in links}
    report, problems = [], []
    for stamp in sorted((ROOT / "timestamps").glob("research-trail-head*.sha256")):
        value, _, label = stamp.read_text().strip().partition("  ")
        seq = heads.get(value)
        if seq is None:
            problems.append(f"{stamp.name}: timestamped head is not in the trail")
            continue
        suffix = label.rsplit("seq", 1)[-1]
        note = ""
        if suffix.isdigit() and int(suffix) != seq:
            # the label is a name; the hash decides (data/ERRATA.md, entry of 2026-12-19)
            note = f" (label counts links from 1: {suffix})"
        report.append(f"{stamp.name}: head of link {seq}{note}")
    return report, problems


def check_bundles(links: list[dict]) -> tuple[list[str], list[str]]:
    """Match every code bundle in ``bundles/`` to a disclosed leaf of the trail.

    Parameters
    ----------
    links : list of dict
        Links of the public trail.

    Returns
    -------
    tuple of (list of str, list of str)
        Report lines and problems.
    """
    recorded = {}
    for link in links:
        for x in link["leaves"]:
            if "path" in x and x["path"].endswith(".tar.gz") and "/bundles/" in x["path"]:
                recorded.setdefault(Path(x["path"]).name, (x["sha256"], link["seq"]))
    report, problems = [], []
    for bundle in sorted((ROOT / "bundles").glob("*.tar.gz")):
        if bundle.name not in recorded:
            problems.append(f"bundles/{bundle.name}: not registered in the trail")
            continue
        expected, seq = recorded[bundle.name]
        if sha256_file(bundle) != expected:
            problems.append(f"bundles/{bundle.name}: hash differs from link {seq}")
        else:
            report.append(f"bundles/{bundle.name}: matches link {seq}")
    return report, problems


#: Files written by ``make_provenance.py``. They are rebuilt whenever the sealed set changes,
#: so they are not compared with an earlier registration (ADR 0011).
SEAL_OUTPUTS = frozenset(
    {
        "output/hash-chain.md",
        "output/provenance.json",
        "output/provenance.intoto.json",
        "output/SHA256SUMS.txt",
    }
)


def compare_files(links: list[dict]) -> tuple[int, list[str]]:
    """Compare the latest disclosed hash of each repository file with the file on disk.

    Parameters
    ----------
    links : list of dict
        Links of the public trail.

    Returns
    -------
    tuple of (int, list of str)
        Number of files identical to their latest registration, and the paths that differ or
        are absent (informational). The seal outputs in ``SEAL_OUTPUTS`` are skipped.
    """
    latest = {}
    for link in links:
        for x in link["leaves"]:
            if "path" in x and x["path"].startswith(REPO_PREFIX):
                rel = x["path"][len(REPO_PREFIX) :]
                if rel not in SEAL_OUTPUTS:
                    latest[rel] = x["sha256"]
    same, other = 0, []
    for rel, expected in sorted(latest.items()):
        p = ROOT / rel
        if p.is_file() and sha256_file(p) == expected:
            same += 1
        else:
            other.append(rel + ("" if p.is_file() else " (absent)"))
    return same, other


def main() -> int:
    """Run all checks and print the report.

    Returns
    -------
    int
        0 when the chain, the timestamped heads and the bundles verify; 1 otherwise.
    """
    links = load_trail()
    problems = check_chain(links)
    stamp_report, stamp_problems = check_stamps(links)
    bundle_report, bundle_problems = check_bundles(links)
    problems += stamp_problems + bundle_problems
    same, other = compare_files(links)
    print(f"links: {len(links)}; last head: {links[-1]['head']}")
    for line in stamp_report + bundle_report:
        print(line)
    print(f"repository files identical to their latest registration: {same}")
    if other:
        print(f"informational, changed or absent since their latest registration: {len(other)}")
        for rel in other:
            print(f"  {rel}")
    if problems:
        for p in problems:
            print("FAIL:", p)
        return 1
    print("research trail verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
