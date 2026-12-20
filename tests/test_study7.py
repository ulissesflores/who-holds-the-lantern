# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the Study 7 estimator, decision rules and driver guards on synthetic data.

Summary
-------
Checks ``lantern.study7`` and ``scripts/study7_run.py`` with generated features only; no
caption, no model and no network is used, and the registered study is never run here.

Purpose
-------
Show, before the registered run, that the estimator recovers a known spectrum in closed form,
that cross-fitting removes the in-sample upward bias, that split-half R and the largest
principal angle are small for strong structure and large under the single-cycle permuted-pairs
null, that the run is deterministic, that every branch of the decision rules (C2, C3, C4) is
reachable, that the TF-IDF vocabulary counts documents per image, and that the driver refuses
unsafe use (pending hashes, wrong data, existing results, wrong files).

Inputs
------
None (seeded generators).

Outputs
-------
Pass/fail per property.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_study7.py``

Status
------
Registered (Study 7) when run with --run.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import csv as csv_module
import importlib.util
import itertools
import json
from pathlib import Path

import numpy as np
import pytest

from lantern import study7 as s7

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("study7_run", ROOT / "scripts" / "study7_run.py")
run = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run)

C = 5


def synth(n: int, r: np.ndarray, seed: int = 0) -> np.ndarray:
    """Return ``A [sqrt(r) u + sqrt(1 - r) e]`` features with pair correlations ``r`` (closed form).

    Parameters
    ----------
    n : int
        Number of images.
    r : numpy.ndarray
        Target generalized eigenvalues (one per latent coordinate).
    seed : int, optional
        Generator seed.

    Returns
    -------
    numpy.ndarray
        Features ``(n * 5, d)``, image-major; ``u`` is shared by the captions of an image,
        ``e`` is private to each caption and ``A`` is a fixed random invertible mixing.
    """
    rng = np.random.default_rng(seed)
    d = len(r)
    u = rng.standard_normal((n, 1, d))
    e = rng.standard_normal((n, C, d))
    A = np.random.default_rng(99).standard_normal((d, d))
    return ((np.sqrt(r) * u + np.sqrt(1 - r) * e) @ A.T).reshape(n * C, d)


def test_pair_matrix_matches_brute_force_with_weights_and_permutation():
    """P equals the explicit loop over the 10 pairs; weights equal duplicated images."""
    rng = np.random.default_rng(3)
    X = s7.centre(rng.standard_normal((7, C, 4)))
    brute = np.zeros((4, 4))
    for z in range(7):
        for a, b in itertools.combinations(range(C), 2):
            brute += (np.outer(X[z, a], X[z, b]) + np.outer(X[z, b], X[z, a])) / 2
    assert np.allclose(s7.pair_matrix(X), brute / 70, atol=1e-12)
    perm = s7.cyclic_permutation(7, np.random.default_rng(0))
    assert not np.any(perm == np.arange(7))
    nul = np.zeros((4, 4))
    for z in range(7):
        for a, b in itertools.combinations(range(C), 2):
            nul += (np.outer(X[z, a], X[perm[z], b]) + np.outer(X[perm[z], b], X[z, a])) / 2
    assert np.allclose(s7.pair_matrix(X, perm=perm), nul / 70, atol=1e-12)
    w = np.array([2.0, 1, 0, 3, 1, 1, 2])
    dup = np.repeat(np.arange(7), w.astype(int))
    assert np.allclose(s7.pair_matrix(X, w), s7.pair_matrix(X[dup]), atol=1e-12)
    assert np.allclose(s7.covariance(X, w), s7.covariance(X[dup]), atol=1e-12)


def test_known_answer_spectrum_is_the_designed_pair_correlations():
    """Generalized eigenvalues equal r, whatever the invertible mixing A."""
    r = np.array([0.9, 0.7, 0.5, 0.3, 0.1, 0.02])
    X = s7.centre(synth(20000, r).reshape(-1, C, 6))
    lam = s7.pair_spectrum(s7.covariance(X), s7.pair_matrix(X), eigvals_only=True)
    assert np.allclose(lam, r, atol=0.03)


def test_split_half_R_is_small_with_strong_structure_and_near_chance_under_the_null():
    """Top-8 subspace is replicated across halves; the permuted-pairs null is not."""
    r = np.r_[np.linspace(0.95, 0.6, 8), np.full(16, 0.05)]
    res, _ = s7.analyse_map(synth(1000, r), C, (8,), n_splits=6, n_boot=2)
    assert np.median(res["R"][8]) < 0.01
    assert np.median(res["R_null"][8]) > 0.3
    assert np.max(res["R"][8]) < np.min(res["R_null"][8])
    assert np.median(res["angle"][8]) < np.median(res["angle_null"][8])
    assert 0.0 <= np.min(res["angle"][8]) and np.max(res["angle_null"][8]) <= 90.0
    assert s7.decide(0.5, np.median(res["R"][8]), np.percentile(res["R_null"][8], 5))["C2"] == (
        "identified"
    )


def test_cross_fitting_removes_the_in_sample_upward_bias_on_pure_noise():
    """With no image structure the in-sample top rho is large; the cross-fitted one is near 0."""
    F = np.random.default_rng(1).standard_normal((300 * C, 40))
    res, _ = s7.analyse_map(F, C, (1, 5), n_splits=10, n_boot=2)
    assert res["in_sample"][0] > 0.12
    assert abs(res["crossfit_median"][0]) < 0.06
    assert res["crossfit_all"].shape == (20, 40)


def test_analysis_is_deterministic_and_bootstrap_brackets_the_estimate():
    """Two runs give identical numbers; the bootstrap interval is ordered and contains rho."""
    r = np.r_[np.linspace(0.9, 0.5, 4), np.full(8, 0.05)]
    F = synth(400, r, seed=5)
    a, ra = s7.analyse_map(F, C, (4,), n_splits=3, n_boot=20)
    b, _ = s7.analyse_map(F, C, (4,), n_splits=3, n_boot=20)
    assert np.array_equal(a["in_sample"], b["in_sample"])
    assert np.array_equal(a["crossfit_all"], b["crossfit_all"])
    assert a["R"] == b["R"] and a["R_null"] == b["R_null"]
    assert a["bootstrap"]["4"]["rho_draws"] == b["bootstrap"]["4"]["rho_draws"]
    iv = a["bootstrap"]["4"]["rho"]
    assert iv["lo"] <= a["in_sample"][3] <= iv["hi"]
    assert "gap" not in a["bootstrap"]["4"]
    assert len(a["crossfit_gaps"][4]) == 6
    assert np.allclose(a["crossfit_gaps"][4], a["crossfit_all"][:, 3] - a["crossfit_all"][:, 4])
    assert a["angle"] == b["angle"] and a["angle_null"] == b["angle_null"]
    assert ra[4].shape == (400, 4)


def test_cross_map_R_is_small_for_the_same_structure_and_large_against_permuted_images():
    """Two views of the same latent agree; the permuted-image reference is much larger."""
    r = np.r_[np.linspace(0.95, 0.6, 6), np.full(10, 0.05)]
    maps = {}
    for name, seed in (("a", 11), ("b", 11)):
        F = synth(800, r, seed=seed)
        maps[name] = s7.analyse_map(F, C, (6,), n_splits=1, n_boot=1)[1][6]
    R, chance = s7.cross_map_R(maps, n_perm=3)
    assert R["a"]["a"] < 1e-9 and R["a"]["b"] < 1e-6
    assert chance["a"] > 0.3


LOWER = "lower bound; position of the unrestricted operator undetermined"


@pytest.mark.parametrize(
    ("rho", "r_med", "p5", "expected"),
    [
        (0.5, 0.01, 0.40, ("identified", LOWER)),
        (0.95, 0.01, 0.40, ("identified", "faithful end")),
        (0.9, 0.01, 0.40, ("identified", LOWER)),
        (0.05, 0.10, 0.40, ("weakly identified", LOWER)),
        (0.1, 0.05, 0.04, ("not identified", LOWER)),
        (0.3, 0.20, 0.90, ("not identified", LOWER)),
        (0.3, 0.30, 0.90, ("not identified", LOWER)),
        (0.3, 0.05, 0.05, ("not identified", LOWER)),
    ],
)
def test_decision_rules_cover_every_branch(rho, r_med, p5, expected):
    """C2 and C3 labels on fixture numbers, including the strict boundaries."""
    out = s7.decide(rho, r_med, p5)
    assert (out["C2"], out["C3"]) == expected
    assert out["C3_value"] == rho and "C1" not in out


@pytest.mark.parametrize(
    ("r", "ca", "cb", "expected"),
    [
        (0.05, 0.9, 0.9, "encoder-independent"),
        (0.02, 0.01, 0.01, "encoder-independent"),
        (0.30, 0.9, 0.8, "encoder-dependent"),
        (0.20, 0.9, 0.8, "encoder-dependent"),
        (0.30, 0.9, 0.30, "mixed"),
        (0.10, 0.9, 0.9, "mixed"),
        (0.95, 0.9, 0.9, "mixed"),
    ],
)
def test_c4_pair_labels(r, ca, cb, expected):
    """Every C4 branch, including both thresholds and the strictly-below-both-references rule."""
    assert s7.decide_c4_pair(r, ca, cb) == expected


def test_c4_summary_over_the_three_maps():
    """The summary needs every pair to agree; anything else is mixed."""
    names = ["a", "b", "c"]
    chance = dict.fromkeys(names, 0.9)

    def table(v):
        """Symmetric R table from pair values."""
        return {x: {y: (0.0 if x == y else v[frozenset((x, y))]) for y in names} for x in names}

    low = {frozenset(p): 0.01 for p in itertools.combinations(names, 2)}
    mid = {frozenset(p): 0.5 for p in itertools.combinations(names, 2)}
    assert s7.summarise_c4(s7.label_cross_map(table(low), chance)) == "the captions decide"
    assert s7.summarise_c4(s7.label_cross_map(table(mid), chance)) == "the encoder decides"
    mix = dict(mid) | {frozenset(("a", "b")): 0.01}
    lab = s7.label_cross_map(table(mix), chance)
    assert lab["pairs"]["a|b"] == "encoder-independent" and len(lab["pairs"]) == 3
    assert s7.summarise_c4(lab) == "mixed"


def test_label_map_reads_the_registered_indices():
    """Rank k is read at position k - 1 of the cross-fitted spectrum."""
    spectrum = np.full(200, 0.5)
    spectrum[31], spectrum[127] = 0.95, 0.5
    res = {
        "crossfit_median": spectrum,
        "R": {32: [0.01] * 5, 128: [0.1] * 5},
        "R_null": {32: [0.5] * 20, 128: [0.5] * 20},
    }
    lab = s7.label_map(res)
    assert lab["32"]["C2"] == "identified" and lab["128"]["C2"] == "weakly identified"
    assert lab["32"]["C3"] == "faithful end" and lab["128"]["C3"] == LOWER


def test_tfidf_vocabulary_counts_documents_per_image_not_per_caption():
    """A term repeated across the captions of one image does not enter; two images are needed."""
    caps = [
        "red kite", "red kite flies", "a red kite", "red kite high", "kite",
        "blue boat", "a boat", "boat sails", "the boat", "old boat",
        "green kite", "kite", "boat", "y", "z",
    ]  # fmt: skip
    vocab = set(s7.tfidf_vocabulary(caps, 5))
    assert "kite" in vocab and "boat" in vocab and "red kite" not in vocab
    assert "red" not in vocab and "blue" not in vocab and "blue boat" not in vocab
    feats = s7.tfidf_svd_features(caps * 3, 2, 5)
    assert feats.shape == (45, 2) and feats.dtype == np.float32


def test_pinned_constants_and_file_table_are_registered_values():
    """Revisions, weights hashes and the file table match the registration."""
    assert s7.DATASET_REVISION == "2b239befc81b6e3f035ce6bd52f5f4d60f5625f7"
    assert s7.BERT_REVISION == "86b5e0934494bd15c9632b12f734a8a67f723594"
    assert s7.JEPA_REVISION == "c93499dfd07fc19c03469074216d9ae26f409f39"
    assert s7.EXPECTED_FILES["bert"]["model.safetensors"] == s7.BERT_WEIGHTS_SHA256
    assert s7.EXPECTED_FILES["jepa"]["model.safetensors"] == s7.JEPA_WEIGHTS_SHA256
    assert set(s7.EXPECTED_FILES["bert"]) == {
        "config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json", "vocab.txt",
    }  # fmt: skip
    assert set(s7.EXPECTED_FILES["jepa"]) == {
        "config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
        "mean.safetensors",
    }  # fmt: skip
    assert s7.pending_files() == []
    assert s7.pending_files({"m": {"a": "x", "b": s7.PENDING}}) == ["m/b"]


def _args(tmp_path: Path, **over) -> list[str]:
    """Build a valid argument list for the driver, with overrides."""
    csv = tmp_path / "ann.csv"
    if not csv.exists():
        csv.write_text("filename,img_id,split,raw\n")
    cfg = {
        "--csv": str(csv),
        "--bert-dir": str(tmp_path / "bert"),
        "--jepa-dir": str(tmp_path / "jepa"),
        "--cache-dir": str(tmp_path / "cache"),
        "--out": str(tmp_path / "out"),
    }
    cfg.update(over)
    return [x for kv in cfg.items() for x in kv]


@pytest.fixture
def filled(monkeypatch):
    """Table with no PENDING entry (arbitrary hashes), and the run variable set."""
    monkeypatch.setenv(run.RUN_ENV, "1")
    table = {m: dict.fromkeys(f, "0" * 64) for m, f in s7.EXPECTED_FILES.items()}
    monkeypatch.setattr(s7, "EXPECTED_FILES", table)
    return table


def test_driver_refuses_run_without_the_environment_variable(tmp_path, monkeypatch):
    """--run alone stops before reading anything."""
    monkeypatch.delenv(run.RUN_ENV, raising=False)
    with pytest.raises(SystemExit, match="LANTERN_RUN_STUDY7"):
        run.main([*_args(tmp_path), "--run"])
    with pytest.raises(SystemExit, match="exactly one"):
        run.main(_args(tmp_path))


def test_shipped_table_has_every_hash_filled():
    """Every expected model file has a registered SHA-256 (no PENDING entry remains)."""
    assert s7.pending_files(s7.EXPECTED_FILES) == []
    assert all(len(h) == 64 for files in s7.EXPECTED_FILES.values() for h in files.values())


def test_driver_refuses_run_while_any_hash_is_pending(tmp_path, monkeypatch):
    """A table with a PENDING entry stops --run, and nothing is written."""
    monkeypatch.setenv(run.RUN_ENV, "1")
    table = {m: dict(f) for m, f in s7.EXPECTED_FILES.items()}
    table["jepa"]["config.json"] = s7.PENDING
    monkeypatch.setattr(s7, "EXPECTED_FILES", table)
    with pytest.raises(SystemExit, match="PENDING"):
        run.main([*_args(tmp_path), "--run"])
    assert not (tmp_path / "out").exists() and not (tmp_path / "cache").exists()


def test_driver_refuses_cache_dir_inside_the_repository(tmp_path, filled):
    """The embedding cache must live outside the repository."""
    args = _args(tmp_path, **{"--cache-dir": str(ROOT / "cache_study7")})
    with pytest.raises(SystemExit, match="outside the repository"):
        run.main([*args, "--run"])
    assert not (ROOT / "cache_study7").exists()


def test_driver_refuses_to_overwrite_an_existing_results_file(tmp_path, filled):
    """The registered run is executed once."""
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "results.json").write_text("{}")
    with pytest.raises(SystemExit, match="executed once"):
        run.main([*_args(tmp_path), "--run"])
    assert (tmp_path / "out" / "results.json").read_text() == "{}"


def test_driver_stops_on_a_csv_that_is_not_the_registered_file(tmp_path, filled):
    """A wrong CSV hash stops --run before any embedding (and nothing is written)."""
    with pytest.raises(SystemExit, match="differs from the registered value"):
        run.main([*_args(tmp_path), "--run"])
    assert not (tmp_path / "out").exists() and not (tmp_path / "cache").exists()


def _tiny_csv(tmp_path: Path, monkeypatch, n: int, c: int = 5) -> list[str]:
    """Write a tiny annotation CSV, register its hash, and return driver arguments."""
    csv = tmp_path / "ann.csv"
    with csv.open("w", newline="") as fh:
        w = csv_module.writer(fh)
        w.writerow(["filename", "img_id", "split", "raw"])
        for i in range(n):
            w.writerow([f"f{i}.jpg", i, "train", json.dumps([f"cap {i} {j}" for j in range(c)])])
    monkeypatch.setattr(s7, "CSV_SHA256", run.sha256_file(csv))
    return _args(tmp_path)


def test_driver_stops_unless_train_has_29000_images_with_5_captions(tmp_path, monkeypatch, filled):
    """Wrong image count or wrong captions per image stops --run before any embedding."""
    with pytest.raises(SystemExit, match="exactly 29,000 images"):
        run.main([*_tiny_csv(tmp_path, monkeypatch, 4), "--run"])
    monkeypatch.setattr(s7, "N_IMAGES", 4)
    with pytest.raises(SystemExit, match="5 captions each"):
        run.main([*_tiny_csv(tmp_path, monkeypatch, 4, c=3), "--run"])
    assert not (tmp_path / "cache").exists()


def test_driver_refuses_encoder_files_that_differ_from_the_table(tmp_path, monkeypatch, filled):
    """With the data accepted, a missing or altered encoder file stops the run."""
    monkeypatch.setattr(s7, "N_IMAGES", 4)
    args = _tiny_csv(tmp_path, monkeypatch, 4)
    with pytest.raises(SystemExit, match="do not match the registered table"):
        run.main([*args, "--run"])
    assert not (tmp_path / "cache").exists()


def test_hash_files_mode_prints_every_expected_file(tmp_path, capsys):
    """--hash-files prints the SHA-256 of each present file and flags missing ones."""
    (tmp_path / "bert").mkdir()
    (tmp_path / "bert" / "vocab.txt").write_text("a\n")
    csv = tmp_path / "x.csv"
    csv.write_text("x")
    code = run.main(
        ["--hash-files", "--csv", str(csv), "--bert-dir", str(tmp_path / "bert")]
        + ["--jepa-dir", str(tmp_path / "jepa")]
    )
    out = capsys.readouterr().out
    assert code == 1 and run.sha256_file(tmp_path / "bert" / "vocab.txt") in out
    assert "PROBLEM: bert/config.json is missing" in out and "jepa" in out


def test_smoke_refuses_to_write_under_the_registered_output_directory(tmp_path):
    """--smoke may not target output/study7."""
    args = _args(tmp_path, **{"--out": str(ROOT / "output" / "study7")})
    with pytest.raises(SystemExit, match="output/study7"):
        run.main([*args, "--smoke"])
