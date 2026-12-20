# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Independent re-derivation of the paper's finite-world theory.

Summary
-------
Executable versions of Proposition 1, Theorems 2-3 and Proposition 3 of Balestriero and LeCun
(arXiv:2610.39302v1) on random finite worlds, written from the statements and proofs in the
paper alone. Nothing here imports or copies the authors' code.

Purpose
-------
Provide the building blocks that ``tests/test_theory_rederived.py`` uses to check each
statement numerically: random worlds with a prescribed marginal, spectral embeddings, the
objective of Proposition 1, orthogonal Procrustes, and nuisance (observation-level) worlds.

Inputs
------
Pseudo-random generators (``numpy.random.Generator``) supplied by the caller.

Outputs
-------
Plain numpy arrays and dictionaries; no files are written.

How to run
----------
Imported by the tests: ``uv run --project . --python 3.12 --extra dev pytest
tests/test_theory_rederived.py``.

Status
------
Registered (Study 1, re-derivation half; see ``data/PREREGISTRATION.md``).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
Notation follows the paper: ``Pi`` is the positive-pair matrix (``Pi[z, z'] = pi(z, z')``),
``p`` the marginal, ``D = diag(p)``, ``K = D^{-1/2} Pi D^{-1/2}`` with eigenvalues
``1 = mu_0 >= mu_1 >= ...``. "Centred" eigenpairs are those of ``K`` restricted to the
orthogonal complement of ``v_0 = D^{1/2} 1`` (the paper's ``H``), so ties at eigenvalue 1 for a
disconnected graph are handled without ambiguity. Embeddings are arrays of shape ``(n, k)``
whose rows are the embeddings of the states.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import null_space

# --------------------------------------------------------------------------------------
# Random worlds
# --------------------------------------------------------------------------------------


def random_marginal(n: int, rng: np.random.Generator) -> np.ndarray:
    """Draw a strictly positive marginal on ``n`` states.

    Parameters
    ----------
    n : int
        Number of states.
    rng : numpy.random.Generator
        Source of randomness.

    Returns
    -------
    numpy.ndarray
        Probability vector of shape ``(n,)`` whose smallest entry is at least ``0.1 / n``.
    """
    p = rng.dirichlet(np.full(n, 3.0))
    return 0.9 * p + 0.1 / n


def symmetric_sinkhorn(W: np.ndarray, p: np.ndarray, tol: float = 1e-13) -> np.ndarray:
    """Scale a symmetric positive matrix to a symmetric one with row sums ``p``.

    Finds ``s > 0`` with ``diag(s) W diag(s) 1 = p`` by damped fixed-point iteration, so the
    result is a symmetric positive-pair matrix whose two marginals both equal ``p``.

    Parameters
    ----------
    W : numpy.ndarray
        Symmetric matrix with positive entries, shape ``(n, n)``.
    p : numpy.ndarray
        Target marginal, shape ``(n,)``, positive, summing to one.
    tol : float, optional
        Maximum absolute deviation of the row sums from ``p`` at convergence.

    Returns
    -------
    numpy.ndarray
        Matrix ``Pi`` with ``Pi == Pi.T``, ``Pi.sum(1) == p`` and ``Pi.sum() == 1``.

    Raises
    ------
    RuntimeError
        If the iteration does not converge.
    """
    s = np.sqrt(p / W.sum(axis=1))
    for _ in range(200_000):
        r = s * (W @ s)
        if np.max(np.abs(r - p)) < tol:
            return s[:, None] * W * s[None, :]
        s = s * np.sqrt(p / r)
    raise RuntimeError("symmetric Sinkhorn scaling did not converge")


def random_world(
    n: int, rng: np.random.Generator, kind: str = "random", p: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Draw a random finite world: a marginal and a symmetric positive-pair matrix.

    Parameters
    ----------
    n : int
        Number of states.
    rng : numpy.random.Generator
        Source of randomness.
    kind : {"random", "clustered", "anticlustered"}, optional
        ``random``: log-normal affinities. ``clustered``: three blocks with strong within-block
        affinity (small spectral gaps at the top). ``anticlustered``: strong affinity between
        blocks, which produces negative eigenvalues of ``K``.
    p : numpy.ndarray, optional
        Marginal to use; drawn with :func:`random_marginal` when omitted.

    Returns
    -------
    tuple of numpy.ndarray
        ``(p, Pi)`` with ``Pi`` symmetric, positive, with both marginals equal to ``p``.
    """
    if p is None:
        p = random_marginal(n, rng)
    G = np.exp(rng.normal(size=(n, n)))
    if kind != "random":
        block = rng.integers(0, 3, size=n)
        same = block[:, None] == block[None, :]
        boost = 30.0
        G = G * np.where(same if kind == "clustered" else ~same, boost, 1.0)
    W = 0.5 * (G + G.T)
    return p, symmetric_sinkhorn(W, p)


def mix_kernels(Pi_a: np.ndarray, Pi_b: np.ndarray, t: float) -> np.ndarray:
    """Convex combination of two positive-pair matrices with the same marginal.

    Parameters
    ----------
    Pi_a, Pi_b : numpy.ndarray
        Symmetric positive-pair matrices sharing a marginal.
    t : float
        Weight of ``Pi_b`` in ``[0, 1]``.

    Returns
    -------
    numpy.ndarray
        ``(1 - t) * Pi_a + t * Pi_b``, which has the same marginal as both inputs.
    """
    return (1.0 - t) * Pi_a + t * Pi_b


def random_stationary_chain(p: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Draw a row-stochastic matrix ``A`` whose stationary law is ``p``.

    A positive matrix is scaled (Sinkhorn) to have row sums and column sums both equal to
    ``p``; then ``A = D^{-1} W`` is row-stochastic and ``p^T A = p^T``. The chain is in
    general not reversible.

    Parameters
    ----------
    p : numpy.ndarray
        Target stationary law, shape ``(n,)``.
    rng : numpy.random.Generator
        Source of randomness.

    Returns
    -------
    numpy.ndarray
        Row-stochastic matrix of shape ``(n, n)`` with ``p @ A == p``.
    """
    n = len(p)
    M = np.exp(rng.normal(size=(n, n)))
    r = np.ones(n)
    c = np.ones(n)
    for _ in range(200_000):
        r = p / (M @ c)
        c = p / (M.T @ r)
        W = r[:, None] * M * c[None, :]
        if max(np.abs(W.sum(1) - p).max(), np.abs(W.sum(0) - p).max()) < 1e-13:
            return W / p[:, None]
    raise RuntimeError("Sinkhorn scaling did not converge")


# --------------------------------------------------------------------------------------
# Spectral objects
# --------------------------------------------------------------------------------------


def marginal_of(Pi: np.ndarray) -> np.ndarray:
    """Return the marginal of a symmetric positive-pair matrix.

    Parameters
    ----------
    Pi : numpy.ndarray
        Symmetric matrix of pair probabilities.

    Returns
    -------
    numpy.ndarray
        Row sums of ``Pi``.
    """
    return Pi.sum(axis=1)


def normalized_adjacency(Pi: np.ndarray) -> np.ndarray:
    """Return ``K = D^{-1/2} Pi D^{-1/2}`` for the marginal ``D = diag(Pi 1)``.

    Parameters
    ----------
    Pi : numpy.ndarray
        Symmetric matrix of pair probabilities.

    Returns
    -------
    numpy.ndarray
        The normalized adjacency matrix of the positive-pair graph.
    """
    d = 1.0 / np.sqrt(marginal_of(Pi))
    return d[:, None] * Pi * d[None, :]


def centred_eigensystem(Pi: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Eigen-decompose ``K`` on the complement of its top eigenvector ``v_0``.

    Parameters
    ----------
    Pi : numpy.ndarray
        Symmetric matrix of pair probabilities with positive marginal.

    Returns
    -------
    p : numpy.ndarray
        The marginal, shape ``(n,)``.
    mu : numpy.ndarray
        Eigenvalues ``mu_1 >= ... >= mu_{n-1}`` of ``K`` on ``H = v_0^perp``.
    V : numpy.ndarray
        Orthonormal eigenvectors as columns, shape ``(n, n - 1)``, each orthogonal to
        ``v_0 = sqrt(p)``.
    """
    p = marginal_of(Pi)
    K = normalized_adjacency(Pi)
    B = null_space(np.sqrt(p)[None, :])  # orthonormal basis of H, shape (n, n - 1)
    w, U = np.linalg.eigh(B.T @ K @ B)
    order = np.argsort(-w)
    return p, w[order], B @ U[:, order]


def spectral_embedding(Pi: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Spectral embedding ``Phi_pi(z) = (v_1(z), ..., v_k(z)) / sqrt(p(z))``.

    Parameters
    ----------
    Pi : numpy.ndarray
        Symmetric matrix of pair probabilities.
    k : int
        Embedding dimension, ``1 <= k < n``.

    Returns
    -------
    Phi : numpy.ndarray
        Array of shape ``(n, k)``; centred and whitened under ``p`` by construction.
    mu : numpy.ndarray
        All centred eigenvalues ``mu_1 >= ... >= mu_{n-1}``.
    """
    p, mu, V = centred_eigensystem(Pi)
    return V[:, :k] / np.sqrt(p)[:, None], mu


def optimal_value(mu: np.ndarray, k: int) -> float:
    """Return ``2 * sum_{i<=k} (1 - mu_i)``, the minimum of Proposition 1.

    Parameters
    ----------
    mu : numpy.ndarray
        Centred eigenvalues in decreasing order.
    k : int
        Embedding dimension.

    Returns
    -------
    float
        The claimed minimum of the objective over centred whitened maps into ``R^k``.
    """
    return float(2.0 * np.sum(1.0 - mu[:k]))


def gap(mu: np.ndarray, k: int) -> float:
    """Return ``mu_k - mu_{k+1}`` with ``mu_{n} := -inf`` expressed as ``+inf``.

    Parameters
    ----------
    mu : numpy.ndarray
        Centred eigenvalues ``mu_1 >= ... >= mu_{n-1}`` (index ``k`` is ``mu[k - 1]``).
    k : int
        Embedding dimension.

    Returns
    -------
    float
        The eigengap after the ``k``-th centred eigenvalue; infinite when ``k = n - 1``.
    """
    if k >= len(mu):
        return float("inf")
    return float(mu[k - 1] - mu[k])


def objective(h: np.ndarray, Pi: np.ndarray) -> float:
    """Evaluate ``E_{(z,z')~pi} ||h(z) - h(z')||^2`` (the prediction term of Proposition 1).

    Parameters
    ----------
    h : numpy.ndarray
        Embedding of the states, shape ``(n, k)``.
    Pi : numpy.ndarray
        Pair probabilities, shape ``(n, n)``.

    Returns
    -------
    float
        Expected squared distance between the embeddings of a positive pair.
    """
    sq = np.sum((h[:, None, :] - h[None, :, :]) ** 2, axis=-1)
    return float(np.sum(Pi * sq))


def whiten_under(h: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Centre and whiten rows of ``h`` under the probability weights ``w``.

    Parameters
    ----------
    h : numpy.ndarray
        Array of shape ``(m, k)`` with full column rank under ``w``.
    w : numpy.ndarray
        Probability weights, shape ``(m,)``.

    Returns
    -------
    numpy.ndarray
        ``h`` with weighted mean zero and weighted covariance ``I_k``.
    """
    hc = h - w @ h
    C = (hc * w[:, None]).T @ hc
    evals, evecs = np.linalg.eigh(C)
    return hc @ (evecs / np.sqrt(evals)) @ evecs.T


def is_centred_whitened(h: np.ndarray, w: np.ndarray, atol: float = 1e-9) -> bool:
    """Check ``E_w h = 0`` and ``E_w h h^T = I``.

    Parameters
    ----------
    h : numpy.ndarray
        Embedding, shape ``(m, k)``.
    w : numpy.ndarray
        Probability weights, shape ``(m,)``.
    atol : float, optional
        Absolute tolerance.

    Returns
    -------
    bool
        Whether the two constraints of Proposition 1 hold.
    """
    mean_ok = np.allclose(w @ h, 0.0, atol=atol)
    cov_ok = np.allclose((h * w[:, None]).T @ h, np.eye(h.shape[1]), atol=atol)
    return bool(mean_ok and cov_ok)


def random_feasible_map(
    w: np.ndarray, k: int, rng: np.random.Generator, scale: np.ndarray | None = None
) -> np.ndarray:
    """Draw a random centred whitened map into ``R^k`` under the weights ``w``.

    Parameters
    ----------
    w : numpy.ndarray
        Probability weights over the ``m`` points, shape ``(m,)``.
    k : int
        Output dimension.
    rng : numpy.random.Generator
        Source of randomness.
    scale : numpy.ndarray, optional
        Optional per-column scale applied before whitening to vary conditioning.

    Returns
    -------
    numpy.ndarray
        Array of shape ``(m, k)`` satisfying the constraints of Proposition 1.
    """
    h = rng.normal(size=(len(w), k))
    if scale is not None:
        h = h * scale
    return whiten_under(h, w)


def procrustes_min_sqerr(A: np.ndarray, B: np.ndarray, w: np.ndarray) -> float:
    """Return ``min_{Q in O(k)} E_w ||Q a - b||^2`` by orthogonal Procrustes.

    With ``M = E_w[a b^T]`` the minimum is ``E||a||^2 + E||b||^2 - 2 ||M||_*`` (nuclear norm,
    von Neumann's trace inequality, attained at the polar factor of ``M``).

    Parameters
    ----------
    A, B : numpy.ndarray
        Embeddings of the same ``m`` points, shape ``(m, k)``.
    w : numpy.ndarray
        Probability weights, shape ``(m,)``.

    Returns
    -------
    float
        The smallest weighted mean squared distance over rotations (and reflections) of ``A``.
    """
    M = (A * w[:, None]).T @ B
    nuclear = np.linalg.svd(M, compute_uv=False).sum()
    return float(w @ np.sum(A**2, axis=1) + w @ np.sum(B**2, axis=1) - 2.0 * nuclear)


def maximize_by_orthogonal_iteration(
    Pi: np.ndarray, k: int, rng: np.random.Generator, max_iter: int = 50_000, tol: float = 1e-13
) -> np.ndarray:
    """Find a minimizer of Proposition 1 by subspace iteration, without calling an eigensolver.

    On ``H = v_0^perp`` the objective on whitened maps ``h = D^{-1/2} V`` (``V^T V = I``) is
    ``2k - 2 tr(V^T K V)``. Orthogonal iteration on ``K_H + I`` (positive semi-definite, with
    the same eigenvectors) from a random start ascends ``tr(V^T K V)``; it converges to the top
    ``k``-dimensional invariant subspace whenever there is a gap. The result is a numerical
    check of the uniqueness claim that does not use the spectral formula itself.

    Parameters
    ----------
    Pi : numpy.ndarray
        Pair-probability matrix.
    k : int
        Embedding dimension.
    rng : numpy.random.Generator
        Source of the random starting point.
    max_iter : int, optional
        Iteration cap.
    tol : float, optional
        Stop when the subspace projector changes by less than this in Frobenius norm.

    Returns
    -------
    numpy.ndarray
        Centred whitened embedding of shape ``(n, k)`` found by the iteration.
    """
    p = marginal_of(Pi)
    K = normalized_adjacency(Pi)
    B = null_space(np.sqrt(p)[None, :])
    S = B.T @ K @ B + np.eye(B.shape[1])
    V, _ = np.linalg.qr(rng.normal(size=(B.shape[1], k)))
    for _ in range(max_iter):
        V_new, _ = np.linalg.qr(S @ V)
        if np.linalg.norm(V_new @ V_new.T - V @ V.T) < tol:
            V = V_new
            break
        V = V_new
    return (B @ V) / np.sqrt(p)[:, None]


# --------------------------------------------------------------------------------------
# Theorem 2
# --------------------------------------------------------------------------------------


def theorem2_sides(Pi1: np.ndarray, Pi2: np.ndarray, k: int) -> dict[str, float]:
    """Compute both sides of the kernel-mismatch bound of Theorem 2.

    Left side: ``min_Q (E_p ||Phi_1 - Q Phi_2||^2)^{1/2}``. Right side:
    ``(2 sqrt(2) / delta) * min(sqrt(k) ||K_1 - K_2||_2, ||K_1 - K_2||_F)`` with
    ``delta = mu_k - mu_{k+1}`` of ``K_2``.

    Parameters
    ----------
    Pi1, Pi2 : numpy.ndarray
        Two symmetric positive-pair matrices with the same marginal.
    k : int
        Embedding dimension.

    Returns
    -------
    dict
        Keys ``lhs``, ``rhs``, ``delta``, ``spec_norm``, ``fro_norm``.
    """
    p = marginal_of(Pi1)
    Phi1, _ = spectral_embedding(Pi1, k)
    Phi2, mu2 = spectral_embedding(Pi2, k)
    delta = gap(mu2, k)
    diff = normalized_adjacency(Pi1) - normalized_adjacency(Pi2)
    spec = float(np.linalg.norm(diff, 2))
    fro = float(np.linalg.norm(diff, "fro"))
    lhs = float(np.sqrt(max(procrustes_min_sqerr(Phi1, Phi2, p), 0.0)))
    rhs = float((2.0 * np.sqrt(2.0) / delta) * min(np.sqrt(k) * spec, fro))
    return {"lhs": lhs, "rhs": rhs, "delta": delta, "spec_norm": spec, "fro_norm": fro}


def frobenius_from_pairs(Pi1: np.ndarray, Pi2: np.ndarray) -> float:
    """Evaluate the paper's form of ``||K_1 - K_2||_F^2``.

    The sum is ``sum_{z,z'} (pi_1 - pi_2)^2 / (p(z) p(z'))``.

    Parameters
    ----------
    Pi1, Pi2 : numpy.ndarray
        Two positive-pair matrices with the same marginal.

    Returns
    -------
    float
        The sum above.
    """
    p = marginal_of(Pi1)
    return float(np.sum((Pi1 - Pi2) ** 2 / np.outer(p, p)))


# --------------------------------------------------------------------------------------
# Theorem 3 and Proposition 3: worlds with nuisance
# --------------------------------------------------------------------------------------


def random_nuisance_encoder(
    p: np.ndarray, q: np.ndarray, k: int, rng: np.random.Generator, state_share: float
) -> np.ndarray:
    """Draw a random encoder on observations ``(z, nu)``, centred and whitened under ``p x q``.

    The raw map is ``a * g(z) + (1 - a) * h(z, nu)`` with Gaussian ``g`` and ``h``, so
    ``state_share = a`` controls how much of the embedding depends on the state alone.

    Parameters
    ----------
    p : numpy.ndarray
        State marginal, shape ``(n,)``.
    q : numpy.ndarray
        Nuisance distribution, shape ``(m,)``.
    k : int
        Embedding dimension (at most ``n * m - 1``).
    rng : numpy.random.Generator
        Source of randomness.
    state_share : float
        Mixing weight in ``[0, 1]`` of the state-only component.

    Returns
    -------
    numpy.ndarray
        Array of shape ``(n, m, k)``: the embedding of observation ``(z, nu)``.
    """
    n, m = len(p), len(q)
    g = rng.normal(size=(n, 1, k))
    h = rng.normal(size=(n, m, k))
    raw = state_share * g + (1.0 - state_share) * h
    w = (p[:, None] * q[None, :]).reshape(-1)
    return whiten_under(raw.reshape(n * m, k), w).reshape(n, m, k)


def scene_explained_fraction(F: np.ndarray, p: np.ndarray, q: np.ndarray) -> float:
    """Compute ``rho(f) = tr(C_f^{1/2}) / k`` with ``C_f = Cov E[f(x) | z]``.

    Parameters
    ----------
    F : numpy.ndarray
        Centred embedding of observations, shape ``(n, m, k)``.
    p : numpy.ndarray
        State marginal.
    q : numpy.ndarray
        Nuisance distribution (independent of the state).

    Returns
    -------
    float
        The scene-explained fraction in ``[0, 1]``.
    """
    return float(
        np.sum(np.sqrt(np.clip(state_covariance_eigenvalues(F, p, q), 0.0, None))) / F.shape[2]
    )


def state_covariance_eigenvalues(F: np.ndarray, p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Return the eigenvalues of ``C_f = Cov E[f(x) | z]``.

    Parameters
    ----------
    F : numpy.ndarray
        Embedding of observations, shape ``(n, m, k)``.
    p : numpy.ndarray
        State marginal.
    q : numpy.ndarray
        Nuisance distribution (independent of the state).

    Returns
    -------
    numpy.ndarray
        Eigenvalues in ascending order, shape ``(k,)``.
    """
    cond = np.einsum("m,zmk->zk", q, F)  # E[f | z]
    cond = cond - p @ cond
    C = (cond * p[:, None]).T @ cond
    return np.linalg.eigvalsh(C)


def paired_alignment_error(
    F1: np.ndarray, F2: np.ndarray, p: np.ndarray, q1: np.ndarray, q2: np.ndarray
) -> float:
    """Return ``min_Q E ||Q f_1(x_1) - f_2(x_2)||^2`` over paired observations.

    A pair is ``(z, nu_1, nu_2)`` with ``z ~ p`` and independent nuisances ``nu_m ~ q_m``. The
    error is ``2k - 2 ||Sigma||_*`` with ``Sigma = E[f_1 f_2^T]`` for centred whitened encoders.

    Parameters
    ----------
    F1, F2 : numpy.ndarray
        Centred whitened embeddings of the two modalities, shapes ``(n, m1, k)`` and
        ``(n, m2, k)``.
    p : numpy.ndarray
        State marginal.
    q1, q2 : numpy.ndarray
        Nuisance distributions of the two modalities.

    Returns
    -------
    float
        The best-rotation mean squared distance between paired embeddings.
    """
    k = F1.shape[2]
    u = np.einsum("m,zmk->zk", q1, F1)
    v = np.einsum("m,zmk->zk", q2, F2)
    Sigma = (u * p[:, None]).T @ v
    return float(2.0 * k - 2.0 * np.linalg.svd(Sigma, compute_uv=False).sum())


def good_view_kernel(Pi: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Return the kernel ``Pi (x) q q^T`` of a good-view JEPA (Proposition 3 (i)).

    Observation ``(z, nu)`` is indexed ``z * m + nu``.

    Parameters
    ----------
    Pi : numpy.ndarray
        World kernel on states.
    q : numpy.ndarray
        Nuisance distribution of the modality.

    Returns
    -------
    numpy.ndarray
        Pair matrix on the ``n * m`` observations.
    """
    return np.kron(Pi, np.outer(q, q))


def corruption_joint(A: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Return the joint law ``A^T D_p A`` of two corruptions of one draw.

    Parameters
    ----------
    A : numpy.ndarray
        Row-stochastic corruption kernel with stationary law ``p``.
    p : numpy.ndarray
        Stationary law.

    Returns
    -------
    numpy.ndarray
        Symmetric matrix with both marginals equal to ``p``.
    """
    return A.T @ np.diag(p) @ A


def bad_view_kernel(A: np.ndarray, p: np.ndarray, B: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Return the kernel of a bad-view JEPA with ``Gamma = A (x) B`` (Proposition 3 (ii)).

    Parameters
    ----------
    A, B : numpy.ndarray
        Row-stochastic corruption kernels on states and on nuisances, with stationary laws
        ``p`` and ``q``.
    p, q : numpy.ndarray
        The stationary laws.

    Returns
    -------
    numpy.ndarray
        ``(A^T D_p A) (x) (B^T D_q B)`` on observations indexed ``z * m + nu``.
    """
    return np.kron(corruption_joint(A, p), corruption_joint(B, q))


def corruption_eigenvalues(A: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Return the eigenvalues ``1 = alpha_0 >= alpha_1 >= ...`` of ``A^* A`` on ``L2(p)``.

    They are the eigenvalues of the normalized adjacency of the joint ``A^T D_p A``.

    Parameters
    ----------
    A : numpy.ndarray
        Row-stochastic kernel with stationary law ``p``.
    p : numpy.ndarray
        Stationary law.

    Returns
    -------
    numpy.ndarray
        Eigenvalues in decreasing order, shape ``(n,)`` (including the constant one).
    """
    K = normalized_adjacency(corruption_joint(A, p))
    return np.sort(np.linalg.eigvalsh(K))[::-1]


def product_spectrum(alpha: np.ndarray, beta: np.ndarray) -> list[tuple[float, int, int]]:
    """List ``(alpha_i * beta_j, i, j)`` for ``(i, j) != (0, 0)``, sorted decreasingly.

    Parameters
    ----------
    alpha, beta : numpy.ndarray
        Eigenvalues of ``A^* A`` and ``B^* B`` in decreasing order.

    Returns
    -------
    list of tuple
        Entries ``(xi, i, j)`` ordered by ``xi`` decreasing (the paper's ``xi_1 >= xi_2 >= ...``).
    """
    entries = [
        (float(a * b), i, j)
        for i, a in enumerate(alpha)
        for j, b in enumerate(beta)
        if (i, j) != (0, 0)
    ]
    entries.sort(key=lambda t: -t[0])
    return entries


def nuisance_directions_in_top_k(spectrum: list[tuple[float, int, int]], k: int) -> int:
    """Count the entries among the top ``k`` of ``spectrum`` with ``j >= 1`` (the paper's ``r``).

    Parameters
    ----------
    spectrum : list of tuple
        Output of :func:`product_spectrum`.
    k : int
        Embedding dimension.

    Returns
    -------
    int
        Number of the ``k`` leading eigenfunctions that vary with the nuisance.
    """
    return sum(1 for _, _, j in spectrum[:k] if j >= 1)
