# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Numerical checks of the paper's finite-world theory, re-derived independently.

Summary
-------
Tests Proposition 1, Theorem 2, Theorem 3 and Proposition 3 of arXiv:2610.39302v1 on random
finite worlds, using only ``lantern.theory`` (written from the paper's statements).

Purpose
-------
Study 1, re-derivation half: confirm (or refute) the statements without relying on the
authors' code.

Inputs
------
None (all worlds are drawn from seeded generators).

Outputs
-------
Pass/fail per statement.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_theory_rederived.py``

Status
------
Registered (Study 1, confirmatory by design; see ``data/PREREGISTRATION.md``).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import numpy as np
import pytest

from lantern import theory as th

KINDS = ["random", "clustered", "anticlustered"]


def _world(seed: int, n: int | None = None, kind: str | None = None):
    """Draw a seeded random world.

    Parameters
    ----------
    seed : int
        Seed of the generator.
    n : int, optional
        Number of states; drawn in ``[8, 39]`` (the range of the paper's Figure 2) if omitted.
    kind : str, optional
        World kind; cycled through all kinds by ``seed`` if omitted.

    Returns
    -------
    tuple
        ``(rng, p, Pi)``.
    """
    rng = np.random.default_rng(seed)
    n = int(rng.integers(8, 40)) if n is None else n
    kind = KINDS[seed % 3] if kind is None else kind
    p, Pi = th.random_world(n, rng, kind)
    return rng, p, Pi


def test_worlds_are_valid_positive_pair_distributions():
    """Generated worlds are symmetric with both marginals equal to p (setting of Section 2.1)."""
    for seed in range(12):
        _, p, Pi = _world(seed)
        assert np.allclose(Pi, Pi.T, atol=1e-14)
        assert np.allclose(Pi.sum(0), p, atol=1e-12)
        assert np.isclose(Pi.sum(), 1.0)
        assert (Pi > 0).all()


def test_centred_spectrum_has_eigenvalue_one_on_top_eigenvector():
    """K has top eigenvalue 1 with eigenvector D^{1/2} 1, and mu_i in [-1, 1] (Section A.1)."""
    for seed in range(12):
        _, p, Pi = _world(seed)
        K = th.normalized_adjacency(Pi)
        assert np.allclose(K @ np.sqrt(p), np.sqrt(p), atol=1e-12)
        _, mu, V = th.centred_eigensystem(Pi)
        assert mu[0] <= 1.0 + 1e-12 and mu[-1] >= -1.0 - 1e-12
        assert np.allclose(np.sqrt(p) @ V, 0.0, atol=1e-12)


@pytest.mark.parametrize("seed", range(12))
def test_prop1_minimum_value_and_feasibility(seed):
    """Proposition 1.

    The spectral embedding is feasible and attains min L = 2 sum_{i<=k}(1 - mu_i).
    """
    _, p, Pi = _world(seed)
    n = len(p)
    for k in sorted({1, 2, min(5, n - 1), n - 1}):
        Phi, mu = th.spectral_embedding(Pi, k)
        assert th.is_centred_whitened(Phi, p)
        assert th.objective(Phi, Pi) == pytest.approx(th.optimal_value(mu, k), abs=1e-10)


@pytest.mark.parametrize("seed", range(12))
def test_prop1_no_feasible_map_does_better(seed):
    """Proposition 1: every centred whitened map has objective at least 2 sum_{i<=k}(1 - mu_i)."""
    rng, p, Pi = _world(seed)
    n = len(p)
    k = int(rng.integers(1, min(6, n - 1) + 1))
    Phi, mu = th.spectral_embedding(Pi, k)
    best = th.optimal_value(mu, k)
    for _ in range(100):
        scale = np.exp(rng.normal(size=k))
        h = th.random_feasible_map(p, k, rng, scale)
        assert th.is_centred_whitened(h, p)
        assert th.objective(h, Pi) >= best - 1e-10
    for eps in (1e-3, 1e-1):  # feasible perturbations of the optimum
        h = th.whiten_under(Phi + eps * rng.normal(size=Phi.shape), p)
        assert th.objective(h, Pi) >= best - 1e-10


@pytest.mark.parametrize("seed", range(10))
def test_prop1_minimizers_are_unique_up_to_rotation_under_a_gap(seed):
    """Proposition 1: if mu_k > mu_{k+1}, an iterative minimizer from a random start is Q Phi_pi."""
    rng, p, Pi = _world(seed, n=8 + seed, kind="random")
    _, mu, _ = th.centred_eigensystem(Pi)
    ks = [k for k in range(1, 5) if th.gap(mu, k) > 0.03]
    assert ks, "world has no usable gap"
    for k in ks:
        Phi, _ = th.spectral_embedding(Pi, k)
        h = th.maximize_by_orthogonal_iteration(Pi, k, rng)
        assert th.is_centred_whitened(h, p, atol=1e-8)
        assert th.objective(h, Pi) == pytest.approx(th.optimal_value(mu, k), abs=1e-8)
        assert th.procrustes_min_sqerr(h, Phi, p) < 1e-8


def test_prop1_uniqueness_fails_without_a_gap():
    """Proposition 1: with mu_k = mu_{k+1} two minimizers exist that no rotation relates."""
    n, C, w, k = 12, 4, 0.5, 5
    n_c = n // C
    p = np.full(n, 1.0 / n)
    cls = np.arange(n) // n_c
    same_cls = (cls[:, None] == cls[None, :]).astype(float)
    Pi = p[:, None] * ((1 - w) * np.eye(n) + w * same_cls / n_c)
    _, mu, V = th.centred_eigensystem(Pi)
    assert np.allclose(mu[: C - 1], 1.0) and np.allclose(mu[C - 1 :], 1 - w)
    assert th.gap(mu, k) == pytest.approx(0.0, abs=1e-12)
    rng = np.random.default_rng(0)
    Qmix, _ = np.linalg.qr(rng.normal(size=(n - C, n - C)))
    tail = V[:, C - 1 :] @ Qmix
    V2 = np.hstack([V[:, : C - 1], tail[:, : k - (C - 1)]])
    h1 = V[:, :k] / np.sqrt(p)[:, None]
    h2 = V2 / np.sqrt(p)[:, None]
    assert th.is_centred_whitened(h2, p)
    best = th.optimal_value(mu, k)
    assert th.objective(h1, Pi) == pytest.approx(best, abs=1e-10)
    assert th.objective(h2, Pi) == pytest.approx(best, abs=1e-10)
    assert th.procrustes_min_sqerr(h1, h2, p) > 0.1


def test_theorem2_frobenius_identity():
    """Appendix A.1: ||K1 - K2||_F^2 = sum (pi1 - pi2)^2 / (p(z) p(z'))."""
    for seed in range(10):
        rng, p, Pi1 = _world(seed)
        _, Pi_other = th.random_world(len(p), rng, "random", p=p)
        Pi2 = th.mix_kernels(Pi1, Pi_other, 0.3)
        fro = np.linalg.norm(th.normalized_adjacency(Pi1) - th.normalized_adjacency(Pi2), "fro")
        assert fro**2 == pytest.approx(th.frobenius_from_pairs(Pi1, Pi2), rel=1e-10)


def test_theorem2_kernel_mismatch_bound_holds():
    """Theorem 2.

    The best-rotation error is at most (2 sqrt 2 / delta) min(sqrt k ||dK||_2, ||dK||_F).
    """
    ratios = []
    for seed in range(300):  # 300 worlds, as in the paper's Figure 2
        rng, p, Pi1 = _world(seed)
        n = len(p)
        _, Pi_other = th.random_world(n, rng, "random", p=p)
        t = 10 ** rng.uniform(-4, 0)
        Pi2 = th.mix_kernels(Pi1, Pi_other, t)
        k = int(rng.integers(1, 6))
        sides = th.theorem2_sides(Pi1, Pi2, k)
        assert sides["delta"] > 0
        assert sides["lhs"] <= sides["rhs"] + 1e-12, (seed, k, sides)
        ratios.append(sides["lhs"] / sides["rhs"])
    assert max(ratios) <= 1.0


def test_theorem2_holds_with_roles_swapped():
    """Theorem 2: the bound is symmetric in the roles of the kernels (gap taken from the second)."""
    for seed in range(100):
        rng, p, Pi1 = _world(seed)
        _, Pi_other = th.random_world(len(p), rng, "random", p=p)
        Pi2 = th.mix_kernels(Pi1, Pi_other, 10 ** rng.uniform(-3, 0))
        k = int(rng.integers(1, 6))
        sides = th.theorem2_sides(Pi2, Pi1, k)
        assert sides["lhs"] <= sides["rhs"] + 1e-12


def test_theorem2_identical_kernels_give_zero_error():
    """Theorem 2: equal kernels give zero misalignment (right side zero)."""
    _, p, Pi = _world(3)
    sides = th.theorem2_sides(Pi, Pi.copy(), 3)
    assert sides["lhs"] == pytest.approx(0.0, abs=1e-6)
    assert sides["rhs"] == pytest.approx(0.0, abs=1e-12)


def _nuisance_encoders(seed: int):
    """Draw a world with two nuisance sets and two random encoders.

    Parameters
    ----------
    seed : int
        Generator seed.

    Returns
    -------
    tuple
        ``(rng, p, q1, q2, F1, F2, k)``.
    """
    rng = np.random.default_rng(seed)
    n, m1, m2 = int(rng.integers(4, 9)), int(rng.integers(2, 6)), int(rng.integers(2, 6))
    p = th.random_marginal(n, rng)
    q1, q2 = th.random_marginal(m1, rng), th.random_marginal(m2, rng)
    k = int(rng.integers(1, min(n * m1, n * m2, 8)))
    F1 = th.random_nuisance_encoder(p, q1, k, rng, state_share=rng.uniform(0, 1))
    F2 = th.random_nuisance_encoder(p, q2, k, rng, state_share=rng.uniform(0, 1))
    return rng, p, q1, q2, F1, F2, k


@pytest.mark.parametrize("seed", range(40))
def test_theorem3_nuisance_costs_alignment(seed):
    """Theorem 3.

    Min_Q E||Q f1 - f2||^2 >= 2k (1 - min_m rho(f_m)) for any centred whitened encoders.
    """
    _, p, q1, q2, F1, F2, k = _nuisance_encoders(seed)
    rho1 = th.scene_explained_fraction(F1, p, q1)
    rho2 = th.scene_explained_fraction(F2, p, q2)
    assert 0.0 <= rho1 <= 1.0 + 1e-12 and 0.0 <= rho2 <= 1.0 + 1e-12
    err = th.paired_alignment_error(F1, F2, p, q1, q2)
    assert err >= 2 * k * (1 - min(rho1, rho2)) - 1e-10


def test_theorem3_rho_is_one_iff_function_of_state():
    """Theorem 3: rho(f) = 1 iff f(x) is a function of the world state alone."""
    rng = np.random.default_rng(0)
    p, q = th.random_marginal(6, rng), th.random_marginal(4, rng)
    state_only = th.random_nuisance_encoder(p, q, 4, rng, state_share=1.0)
    assert np.allclose(state_only, state_only[:, :1, :])  # no dependence on the nuisance
    assert th.scene_explained_fraction(state_only, p, q) == pytest.approx(1.0, abs=1e-9)
    for share in (0.0, 0.5, 0.9):
        mixed = th.random_nuisance_encoder(p, q, 4, rng, state_share=share)
        assert th.scene_explained_fraction(mixed, p, q) < 1.0 - 1e-3


def test_theorem3_bound_is_attained():
    """Theorem 3.

    The bound is tight for encoders with k - r state directions and r nuisance directions.
    """
    rng = np.random.default_rng(1)
    n, m, k, r = 7, 5, 4, 2
    p, q1, q2 = th.random_marginal(n, rng), th.random_marginal(m, rng), th.random_marginal(m, rng)
    g = th.whiten_under(rng.normal(size=(n, k - r)), p)  # orthonormal state functions
    F = []
    for q in (q1, q2):
        h = th.whiten_under(rng.normal(size=(m, r)), q)  # orthonormal nuisance functions
        F.append(
            np.concatenate(
                [np.repeat(g[:, None, :], m, axis=1), np.repeat(h[None, :, :], n, axis=0)],
                axis=2,
            )
        )
    for f, q in zip(F, (q1, q2), strict=True):
        assert th.scene_explained_fraction(f, p, q) == pytest.approx((k - r) / k, abs=1e-9)
    err = th.paired_alignment_error(F[0], F[1], p, q1, q2)
    assert err == pytest.approx(2 * r, abs=1e-9)
    assert err == pytest.approx(2 * k * (1 - (k - r) / k), abs=1e-9)


def _good_world(seed: int):
    """Draw a world and a gap-ful k for the good-view setting of Proposition 3 (i).

    Parameters
    ----------
    seed : int
        Generator seed.

    Returns
    -------
    tuple
        ``(rng, p, Pi, mu, k)`` with ``mu_k > max(mu_{k+1}, 0)``.
    """
    rng = np.random.default_rng(seed)
    n = int(rng.integers(5, 10))
    p, Pi = th.random_world(n, rng, "random")
    _, mu, _ = th.centred_eigensystem(Pi)
    ks = [k for k in range(1, n) if mu[k - 1] > max(mu[k] if k < len(mu) else -np.inf, 0) + 1e-6]
    return rng, p, Pi, mu, ks[0] if ks else 1


@pytest.mark.parametrize("seed", range(10))
def test_prop3_i_good_views_learn_the_state_only_and_agree(seed):
    """Proposition 3 (i).

    A good-view minimizer is Q Phi_pi(z), and two modalities agree on every observation.
    """
    rng, p, Pi, mu, k = _good_world(seed)
    n = len(p)
    Phi, _ = th.spectral_embedding(Pi, k)
    outs = []
    for m in (3, 4):
        q = th.random_marginal(m, rng)
        Pg = th.good_view_kernel(Pi, q)
        assert np.allclose(Pg.sum(1), (p[:, None] * q[None, :]).reshape(-1), atol=1e-13)
        f, _ = th.spectral_embedding(Pg, k)
        F = f.reshape(n, m, k)
        assert np.allclose(F, F[:, :1, :], atol=1e-8)  # independent of the nuisance
        assert th.scene_explained_fraction(F, p, q) == pytest.approx(1.0, abs=1e-8)
        w = (p[:, None] * q[None, :]).reshape(-1)
        target = np.repeat(Phi[:, None, :], m, axis=1).reshape(n * m, k)
        assert th.procrustes_min_sqerr(f, target, w) < 1e-10  # equals Q Phi_pi(z)
        outs.append((F, q))
    (F1, q1), (F2, q2) = outs
    assert th.paired_alignment_error(F1, F2, p, q1, q2) < 1e-9  # one rotation, every observation


def _bad_world(seed: int):
    """Draw a bad-view world with a separated top-k, or None when the draw is degenerate.

    Parameters
    ----------
    seed : int
        Generator seed.

    Returns
    -------
    tuple or None
        ``(rng, p, q, A, B, alpha, beta, spectrum, k)`` when ``xi_k > xi_{k+1}`` by a margin.
    """
    rng = np.random.default_rng(seed)
    n, m = int(rng.integers(3, 6)), int(rng.integers(2, 5))
    p, q = th.random_marginal(n, rng), th.random_marginal(m, rng)
    lam_a, lam_b = rng.uniform(0.05, 1.0), rng.uniform(0.05, 1.0)
    A = (1 - lam_a) * np.eye(n) + lam_a * th.random_stationary_chain(p, rng)
    B = (1 - lam_b) * np.eye(m) + lam_b * th.random_stationary_chain(q, rng)
    alpha = th.corruption_eigenvalues(A, p)
    beta = th.corruption_eigenvalues(B, q)
    spectrum = th.product_spectrum(alpha, beta)
    k = int(rng.integers(1, min(n * m - 1, n + 2) + 1))
    if k >= len(spectrum) or spectrum[k - 1][0] - spectrum[k][0] < 1e-6:
        return None
    return rng, p, q, A, B, alpha, beta, spectrum, k


def _bad_worlds(count: int):
    """Collect ``count`` non-degenerate bad-view worlds.

    Parameters
    ----------
    count : int
        Number of worlds wanted.

    Returns
    -------
    list
        Worlds from :func:`_bad_world`.
    """
    out, seed = [], 0
    while len(out) < count:
        w = _bad_world(seed)
        seed += 1
        if w is not None:
            out.append(w)
    return out


def test_prop3_ii_product_spectrum_of_the_bad_view_kernel():
    """Proposition 3 (ii): the kernel's eigenvalues are the products alpha_i * beta_j."""
    for _, p, q, A, B, alpha, beta, _, _ in _bad_worlds(10):
        Pi = th.bad_view_kernel(A, p, B, q)
        assert np.allclose(
            Pi.sum(1), (p[:, None] * q[None, :]).reshape(-1), atol=1e-12
        )  # stationarity
        eig = np.sort(np.linalg.eigvalsh(th.normalized_adjacency(Pi)))[::-1]
        expected = np.sort(np.outer(alpha, beta).reshape(-1))[::-1]
        assert np.allclose(eig, expected, atol=1e-10)
        assert (alpha > -1e-12).all() and (beta > -1e-12).all()  # A*A is positive semi-definite


def test_prop3_ii_nuisance_directions_and_alignment_error():
    """Proposition 3 (ii).

    R nuisance directions, rho = 1 - r/k, C_f spectrum in {0,1}, error >= 2r.
    """
    r_values = set()
    for rng, p, q, A, B, _, _, spectrum, k in _bad_worlds(60):
        n, m = len(p), len(q)
        Pi = th.bad_view_kernel(A, p, B, q)
        f, _ = th.spectral_embedding(Pi, k)
        F = f.reshape(n, m, k)
        r = th.nuisance_directions_in_top_k(spectrum, k)
        r_values.add(r)
        eig = th.state_covariance_eigenvalues(F, p, q)
        assert np.sum(eig < 1e-8) == r
        assert np.allclose(eig[eig >= 1e-8], 1.0, atol=1e-8)
        assert th.scene_explained_fraction(F, p, q) == pytest.approx(1 - r / k, abs=1e-8)
        m2 = int(rng.integers(2, 5))
        q2 = th.random_marginal(m2, rng)
        for share in (0.0, 0.5, 1.0):  # other-modality encoders, including a state-only one
            if k >= n * m2 or (share == 1.0 and k >= n):
                continue  # such an encoder cannot be whitened (rank too small)
            F2 = th.random_nuisance_encoder(p, q2, k, rng, state_share=share)
            assert th.paired_alignment_error(F, F2, p, q, q2) >= 2 * r - 1e-8
    assert len(r_values) > 1  # the worlds exercise both r = 0 and r >= 1


def test_prop3_ii_r_positive_iff_beta1_exceeds_alpha_k():
    """Proposition 3 (ii): r >= 1 if and only if beta_1 > alpha_k (alpha_k = -inf for k >= |Z|)."""
    outcomes = set()
    for _, p, _, _, _, alpha, beta, spectrum, k in _bad_worlds(400):
        n = len(p)
        alpha_k = alpha[k] if k < n else -np.inf
        if abs(beta[1] - alpha_k) < 1e-9:
            continue  # exact tie: the statement is about strict inequality
        r = th.nuisance_directions_in_top_k(spectrum, k)
        outcomes.add(r >= 1)
        assert (r >= 1) == bool(beta[1] > alpha_k)
    assert outcomes == {True, False}
