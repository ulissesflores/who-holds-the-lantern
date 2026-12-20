# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Unit tests for the Study 3 kernel construction and spectrum.

Purpose: check, on a tiny synthetic caption set where every quantity can be derived by hand,
that the pair counts, connected components, per-component spectrum and relative eigengaps
are correct.

Inputs: hand-built unit vectors standing in for caption embeddings (no network, no encoder).
Run: ``pytest tests/test_study3.py``.
Status: registered, Study 3 (descriptive).
Author: Carlos Ulisses Flores (ORCID 0000-0002-6034-7765).
"""

import json

import numpy as np
import pytest

from lantern import study3

# Three images, two captions each, as unit vectors: A = (e1, e1), B = (e1, e2), C = (e3, e3).
EMB = np.array(
    [[1, 0, 0], [1, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 1]],
    dtype=np.float32,
)


def test_pair_counts_match_hand_derivation():
    """W at tau = 0.5 equals the hand-counted ordered caption pairs."""
    w = study3.pair_count_matrices(EMB, 2, [0.5])[0.5]
    expected = np.array([[4, 2, 0], [2, 2, 0], [0, 0, 4]])
    assert w.dtype == np.uint8
    assert np.array_equal(w, expected)


def test_chunking_does_not_change_counts():
    """Row-block size is an implementation detail."""
    a = study3.pair_count_matrices(EMB, 2, [0.5], chunk_images=1)[0.5]
    b = study3.pair_count_matrices(EMB, 2, [0.5], chunk_images=3)[0.5]
    assert np.array_equal(a, b)


def test_threshold_is_strict():
    """A pair with cosine exactly equal to tau does not count."""
    w = study3.pair_count_matrices(EMB, 2, [1.0])[1.0]
    assert np.array_equal(w, np.zeros((3, 3), dtype=np.uint8))


def test_components_and_spectrum_by_hand():
    """Two components {A, B} and {C}; the non-trivial spectrum is the single value 1/6."""
    w = study3.pair_count_matrices(EMB, 2, [0.5])[0.5]
    lam, summary = study3.analyse_kernel(w, ranks=(1,))
    assert summary["n_components"] == 2
    assert summary["largest_component"] == 2
    assert summary["singleton_components"] == 1
    assert summary["removed_constant_modes"] == 2
    assert summary["max_constant_mode_deviation"] < 1e-12
    assert lam.shape == (1,)
    assert lam[0] == pytest.approx(1 / 6)
    assert summary["per_component"]["relative_eigengap"] == {"1": None}


def test_literal_spectrum_keeps_component_indicators():
    """With C = 2 components the literal spectrum has one extra eigenvalue 1 on top."""
    w = study3.pair_count_matrices(EMB, 2, [0.5])[0.5]
    lam, summary = study3.analyse_kernel(w, ranks=(1, 2))
    literal = study3.literal_spectrum(lam, summary["n_components"])
    assert literal == pytest.approx([1.0, 1 / 6])
    lit = summary["literal"]
    assert lit["multiplicity_of_eigenvalue_1"] == 1
    assert lit["n_nontrivial"] == 2
    assert lit["relative_eigengap"]["1"] == pytest.approx(1 - 1 / 6)
    assert lit["top_k_eigenspace_unique"]["1"] is True


def test_literal_gap_is_zero_inside_the_unit_eigenspace():
    """For the tau = 1 kernel all C - 1 literal eigenvalues equal 1: gaps are 0, not unique."""
    w = study3.same_image_kernel(40, 5)
    _, summary = study3.analyse_kernel(w, ranks=(3, 39))
    lit = summary["literal"]
    assert lit["multiplicity_of_eigenvalue_1"] == 39
    assert lit["relative_eigengap"] == {"3": 0.0, "39": None}
    assert lit["top_k_eigenspace_unique"] == {"3": False, "39": None}


def test_per_component_spectrum_equals_dense_spectrum_minus_ones():
    """Removing one eigenvalue 1 per component reproduces the dense spectrum of K."""
    w = study3.pair_count_matrices(EMB, 2, [0.5])[0.5]
    dense = np.sort(np.linalg.eigvalsh(study3.normalized_kernel(w)))[::-1]
    n_comp, labels = study3.connected_components(w)
    lam, _ = study3.spectrum_by_component(w, labels)
    assert n_comp == 2
    assert np.allclose(np.sort(np.concatenate([lam, np.ones(n_comp)]))[::-1], dense)


def test_same_image_kernel_is_identity_after_normalisation():
    """Exact same-image kernel: every image is its own component and K is the identity."""
    w = study3.same_image_kernel(4, 5)
    assert np.array_equal(np.diag(w), np.full(4, 25))
    assert np.count_nonzero(w) == 4
    assert np.array_equal(study3.normalized_kernel(w), np.eye(4))
    lam, summary = study3.analyse_kernel(w)
    assert summary["n_components"] == 4
    assert lam.size == 0
    assert summary["per_component"]["n_nontrivial"] == 0


def test_relative_eigengap_definition_and_edges():
    """Gap = (lam_k - lam_{k+1}) / lam_k with 1-indexed ranks; None when undefined."""
    lam = np.array([0.8, 0.4, 0.3, 0.0])
    assert study3.relative_eigengap(lam, 1) == pytest.approx(0.5)
    assert study3.relative_eigengap(lam, 2) == pytest.approx(0.25)
    assert study3.relative_eigengap(lam, 3) == pytest.approx(1.0)
    assert study3.relative_eigengap(lam, 4) is None
    assert study3.relative_eigengap(np.array([0.0, 0.0]), 1) is None


def test_symmetrize_counts_reports_disagreements():
    """An asymmetric matrix is repaired with the elementwise minimum and counted."""
    w = np.array([[1, 3], [2, 1]], dtype=np.uint8)
    fixed, n_asym = study3.symmetrize_counts(w)
    assert n_asym == 2
    assert np.array_equal(fixed, np.array([[1, 2], [2, 1]]))


def test_parse_annotations_filters_split(tmp_path):
    """Only the requested split is kept, in file order; ragged caption counts are rejected."""
    import pandas as pd

    rows = [
        {"raw": json.dumps(["a b", "c d"]), "split": "train"},
        {"raw": json.dumps(["e f", "g h"]), "split": "val"},
        {"raw": json.dumps(["i j", "k l"]), "split": "train"},
    ]
    path = tmp_path / "ann.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    assert study3.parse_annotations(str(path)) == [["a b", "c d"], ["i j", "k l"]]
    rows.append({"raw": json.dumps(["only one"]), "split": "train"})
    pd.DataFrame(rows).to_csv(path, index=False)
    with pytest.raises(ValueError):
        study3.parse_annotations(str(path))
