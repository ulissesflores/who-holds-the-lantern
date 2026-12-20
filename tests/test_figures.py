# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests that lock the claim of each figure and check that the figure builder runs.

Summary
-------
One test per figure claim, each reading the same frozen result files as
``scripts/make_figures.py`` (never the images), plus one test that runs the builder into a
temporary folder and checks that the 40 files exist.

Purpose
-------
"No figure without a claim": the claim map in the docstring of ``scripts/make_figures.py`` names
the assertion below that locks each claim.

Inputs
------
``output/study2b/decision.json``, ``output/study2c/decision.json``,
``data/study2c_predictions.json``, ``output/study7/results.json``,
``output/study4/decision.json``, ``scripts/figure_labels.json``.

Outputs
-------
None; pass or fail.

How to run
----------
``uv run --project . --python 3.12 --extra dev --with matplotlib python -m pytest -q``
(the builder test is skipped when matplotlib is not installed; Hebrew needs matplotlib 3.11
or newer).

Status
------
Post hoc presentation of registered results.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

import importlib.util
import json
import statistics
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MAPS = ("tfidf_svd", "bert_mean", "jepa_cls")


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


def test_fig1_claim_94_of_96_and_36_of_36():
    """Figure 1: 94 of 96 informative cells and 36 of 36 controls confirm; two sit outside."""
    decision = load("output/study2b/decision.json")
    inf, ctl = decision["informative_cells"], decision["negative_control_cells"]
    assert (sum(c["confirms"] for c in inf), len(inf)) == (94, 96)
    assert (sum(c["confirms"] for c in ctl), len(ctl)) == (36, 36)

    def outside(cell):
        """Count the comparisons of a cell outside max(0.003, 0.05 * prediction)."""
        pairs = (("R_pred_AB", "median_R_AB"), ("R_pred_AAprime", "median_R_AAprime"))
        return sum(abs(cell[m] - cell[p]) > max(0.003, 0.05 * cell[p]) for p, m in pairs)

    assert sum(outside(c) for c in inf) == 2
    assert all(outside(c) == 0 for c in ctl)
    assert [outside(c) > 0 for c in inf] == [not c["confirms"] for c in inf]


def test_fig2_claim_h3_h4_h1():
    """Figure 2: H3 range, H4 dip at the largest gap, and H1 band cross-modal 30 of 30."""
    decision = load("output/study2c/decision.json")
    hyp = decision["hypotheses"]
    faithful = [w["R_faithful"] for w in hyp["H3"]["worlds"]]
    assert round(min(faithful), 3) == 0.578 and round(max(faithful), 3) == 0.628

    r = {tuple(c["cell"]): c["R_AAprime_c"] for c in decision["cells"]}
    stars = {
        w["world_seed"]: w["sigma_star"] for w in load("data/study2c_predictions.json")["worlds"]
    }
    for w in hyp["H4"]["worlds"]:
        world, star = w["world_seed"], w["sigma_star"]
        assert stars[world] == star
        faithful_end = r[("unstructured", world, 0.5)]
        dark_end = r[("unstructured", world, 16.0)]
        at_star = r[("unstructured", world, star)]
        assert at_star <= faithful_end - 0.05 and at_star <= dark_end - 0.05
        assert w["passes"]
    assert [w["passes"] for w in hyp["H4"]["worlds"]] == [True] * 3

    cross = hyp["H1"]["cross_cells"]
    assert (sum(c["confirms"] for c in cross), len(cross)) == (30, 30)
    assert all(abs(c["R_c"] - c["R_pred"]) <= max(0.05, 0.1 * c["R_pred"]) for c in cross)


def test_fig3_claim_identified_and_encoder_dependent():
    """Figure 3: identified at k = 32, and every pair of encoders is encoder-dependent."""
    results = load("output/study7/results.json")
    for name in MAPS:
        m = results["maps"][name]
        assert len(m["split_half_R"]["32"]) == len(m["split_half_R_null"]["32"]) == 20
        assert statistics.median(m["split_half_R"]["32"]) <= 0.05
        assert statistics.median(m["split_half_R_null"]["32"]) > 0.70
        assert m["labels"]["32"]["C2"] == "identified"
    split = [statistics.median(results["maps"][n]["split_half_R"]["32"]) for n in MAPS]
    null = [statistics.median(results["maps"][n]["split_half_R_null"]["32"]) for n in MAPS]
    assert round(sum(split) / 3, 2) == 0.04 and round(sum(null) / 3, 2) == 0.72

    block = results["cross_map"]["32"]
    pairs = [("tfidf_svd", "bert_mean"), ("tfidf_svd", "jepa_cls"), ("bert_mean", "jepa_cls")]
    values = sorted(round(block["R"][a][b], 3) for a, b in pairs)
    assert values == [0.224, 0.376, 0.437]
    for name in MAPS:
        assert round(block["chance_permuted_images"][name], 3) == 0.972
    assert set(block["C4"]["pairs"].values()) == {"encoder-dependent"}
    assert results["C4_summary_k32"] == "the encoder decides"


def test_fig4_claim_d_inconclusive_gs_and_mknn():
    """Figure 4: D = 3.1333 inconclusive, G_s above .25 in every seed, mutual 10-NN replicates."""
    decision = load("output/study4/decision.json")
    runs = decision["runs"]
    jepa = [100 * r["primary_R@1"] for r in runs if r["arm"] == "jepa"]
    sep = [100 * r["primary_R@1"] for r in runs if r["arm"] == "ntp"]
    assert len(jepa) == len(sep) == 3
    assert round(sum(jepa) / 3 - sum(sep) / 3, 4) == 3.1333
    assert round(decision["D_points"], 4) == 3.1333
    assert decision["verdict_D"] == "inconclusive"
    assert 2.0 < decision["D_points"] and min(jepa) - max(sep) <= 2.0
    assert len(decision["G_s"]) == 3 and all(g > 0.25 for g in decision["G_s"])
    assert decision["mknn_audit_replicates"] is True
    assert all(s["smaller_than_pooling_lead"] and s["above_floor"] for s in decision["mknn_slots"])


def test_builder_writes_40_files(tmp_path):
    """The builder writes 4 figures x 5 languages x (SVG, PNG) into a given folder."""
    pytest.importorskip("matplotlib")
    spec = importlib.util.spec_from_file_location(
        "make_figures", ROOT / "scripts" / "make_figures.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main(["--out-dir", str(tmp_path), "--dpi", "50"]) == 0
    stems = ["fig1-prediction-vs-measurement", "fig2-who-decides", "fig3-census", "fig4-readout"]
    expected = {
        f"{stem}-{lang}.{ext}"
        for stem in stems
        for lang in ("pt-BR", "en", "es", "it", "he")
        for ext in ("svg", "png")
    }
    assert len(expected) == 40
    assert {p.name for p in tmp_path.iterdir()} == expected
    assert all((tmp_path / name).stat().st_size > 0 for name in expected)
