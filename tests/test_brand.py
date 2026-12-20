# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests that lock the numbers drawn in the README pictures and check that they build.

Summary
-------
The banner and the findings cards of ``assets/brand/make_brand.py`` carry four headline
results. The first group of tests reads the frozen files directly (no plotting library) and
asserts each number; the second group checks that the picture script reads the same values, that
every language has every text, and that the pictures are reproducible.

Purpose
-------
"No picture without a claim": the claim map in the docstring of ``assets/brand/make_brand.py``
names the numbers below.

Inputs
------
``output/study2b/decision.json``, ``output/study4/decision.json``,
``output/study5/results.json``, ``output/study7/results.json`` and the folder names under
``output/``.

Outputs
-------
None; pass or fail.

How to run
----------
``uv run --project . --python 3.12 --extra dev --with matplotlib python -m pytest -q``
(the tests that draw are skipped when matplotlib is not installed).

Status
------
Post hoc presentation of registered results.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ("en", "pt-BR", "es", "it", "he")


def load(rel):
    """Read a JSON file of the repository.

    Parameters
    ----------
    rel : str
        Path relative to the repository root.

    Returns
    -------
    dict or list
        The parsed document.
    """
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def load_brand():
    """Import ``assets/brand/make_brand.py`` without writing bytecode into the repository.

    Returns
    -------
    module
        The picture script (skips the test when matplotlib is missing).
    """
    pytest.importorskip("matplotlib")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(
        "make_brand", ROOT / "assets" / "brand" / "make_brand.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_card_study_2b_94_of_96():
    """Card 1: 94 of 96 informative cells confirm and the verdict is ``formula_verified``."""
    decision = load("output/study2b/decision.json")
    cells = decision["informative_cells"]
    assert (sum(c["confirms"] for c in cells), len(cells)) == (94, 96)
    assert decision["verdict"] == "formula_verified"


def test_card_study_7_range_and_chance():
    """Card 2: cross-map R at k = 32 is .224 to .437, chance about .972, and the encoder decides."""
    results = load("output/study7/results.json")
    block = results["cross_map"]["32"]
    values = sorted(
        round(block["R"][a][b], 3)
        for a, b in (
            ("tfidf_svd", "bert_mean"),
            ("tfidf_svd", "jepa_cls"),
            ("bert_mean", "jepa_cls"),
        )
    )
    assert values == [0.224, 0.376, 0.437]
    assert {round(v, 3) for v in block["chance_permuted_images"].values()} == {0.972}
    assert results["C4_summary_k32"] == "the encoder decides"


def test_card_study_4_readout_means_and_d():
    """Card 3: R@1 is 13.9 pooled, 22.0 at [SEP], 25.2 for the JEPA; D is 3.13, inconclusive."""
    decision = load("output/study4/decision.json")
    runs = decision["runs"]

    def mean_points(arm, key):
        """Mean of one R@1 field over the three seeds of an arm, in percentage points."""
        values = [r[key] for r in runs if r["arm"] == arm]
        assert len(values) == 3
        return 100 * sum(values) / 3

    assert round(mean_points("ntp", "pooled_R@1"), 1) == 13.9
    assert round(mean_points("ntp", "primary_R@1"), 1) == 22.0
    assert round(mean_points("jepa", "primary_R@1"), 1) == 25.2
    assert round(decision["D_points"], 2) == 3.13
    assert decision["verdict_D"] == "inconclusive"


def test_card_study_5_157_of_172():
    """Card 4: 157 of 172 recomputable numbers match; 2 divergences are not explained."""
    summary = load("output/study5/results.json")["summary"]
    assert (summary["match"], summary["recomputable"]) == (157, 172)
    assert summary["divergence_not_explained"] == 2


def test_banner_counts_eight_registered_studies():
    """The banner footer counts the study folders of ``output/``: 1, 2, 2b, 2c, 3, 4, 5, 7."""
    names = sorted(
        p.name for p in (ROOT / "output").iterdir() if re.match(r"^study\d+[bc]?$", p.name)
    )
    assert names == [
        "study1",
        "study2",
        "study2b",
        "study2c",
        "study3",
        "study4",
        "study5",
        "study7",
    ]


def test_script_reads_the_same_numbers():
    """``make_brand.facts`` returns the numbers locked above."""
    data = load_brand().facts()
    assert (sum(data["cells"]), len(data["cells"])) == (94, 96)
    assert [round(v, 3) for v, _ in data["rows7"]] == [0.437, 0.376, 0.224]
    assert {round(c, 3) for _, c in data["rows7"]} == {0.972}
    assert {k: round(v, 1) for k, v in data["r1"].items()} == {
        "pooled": 13.9,
        "sep": 22.0,
        "jepa": 25.2,
    }
    assert round(data["D"], 2) == 3.13
    assert (data["match"], data["recomputable"], data["unexplained"]) == (157, 172, 2)
    assert data["studies"] == 8


def test_every_language_has_every_text():
    """The five languages have the same keys, and the verdict words of the files are translated."""
    brand = load_brand()
    assert tuple(brand.LANGS) == LANGUAGES
    keys = set(brand.LANGS["en"])
    for lang in LANGUAGES:
        assert set(brand.LANGS[lang]) == keys, lang
        assert len(brand.LANGS[lang]["cards"]) == 4
        assert len(brand.LANGS[lang]["rays"]) == 3
    assert set(brand.VERDICTS.values()) <= keys
    assert brand.LANGS["he"]["rtl"] is True and not brand.LANGS["en"]["rtl"]


def test_pictures_are_reproducible_and_clean(tmp_path):
    """Two builds give identical bytes; no date, no personal path; Hebrew is drawn too."""
    brand = load_brand()
    first, second = tmp_path / "a", tmp_path / "b"
    for folder in (first, second):
        files = brand.build_brand(folder, languages=("en", "he"), themes=("light", "dark"))
        assert len(files) == 8
    for path in first.glob("*.svg"):
        text = path.read_text(encoding="utf-8")
        assert path.read_bytes() == (second / path.name).read_bytes()
        assert "/Users/" not in text and "<dc:date>" not in text
        assert path.stat().st_size > 5000
