# Amendments to the pre-registration

`data/PREREGISTRATION.md` is frozen and timestamped; editing it would break its hash. Its last section says amendments
are "appended below", which cannot be done without changing the stamped bytes, so amendments live in this file instead.
Each amendment is dated, states whether any registered result existed when it was written, and is never rewritten.
Its hash is recorded in the research trail and timestamped like the original.

## Amendment 1 — 2026-12-15 (America/Sao_Paulo)

**Results that existed when this was written:** none from Studies 2-5. Study 1, upstream half only: `pytest
tests/test_theory.py` at the pinned commit (37 cases passed). No simulation of Study 2 had been run, on or off the grid.

**Why.** Reading the frozen text against an implementation exposed five under-specifications in Study 2 and one
miscount in Study 1. Each is closed below before any registered cell is run. No prediction, threshold or decision rule
is changed.

### 1.1 Study 1: test count

"19 tests" counts test functions. With parametrization the upstream suite runs 37 cases. Both counts are reported.

### 1.2 Study 2: noise grid

The frozen grid lists σ ∈ {0.1, 0.5}, while the convergence rule and P2.3 refer to σ = 0 cells. The grid is
σ ∈ {0, 0.1, 0.5} for every kernel, size, k, arm and encoder.

### 1.3 Study 2: what σ = 0 can and cannot show

- Kernels (i)-(ii) at σ = 0: both views of a positive pair are the same input, so the loss is zero at initialization
  and gradients vanish. These cells measure the agreement of untrained encoders. They are reported, labelled
  "degenerate", and **excluded from P2.2**, which is decided on σ ∈ {0.1, 0.5} only.
- P2.3 (k = |Z| − 1): a centred map into |Z| − 1 dimensions that is whitened under p spans the whole centred space, so
  any two such maps differ by an orthogonal matrix and R = 0 by construction, trained or not. P2.3 therefore checks the
  measurement pipeline (whitening, Procrustes, R), not the optimizer. Its decision rule is unchanged. Evidence that
  training reaches the minimizer comes from P2.1 at σ = 0, where the analytic minimum is known.

### 1.4 Study 2: convergence when σ > 0

The frozen rule estimates a noise floor "from the k = |Z| − 1 control", which is defined at σ = 0 and has no analytic
relation to the k-dimensional optimum under noise. For σ > 0, a run converges if the mean loss over steps 4,751-5,000
differs from the mean over steps 4,501-4,750 by less than 1% relative or 1e-3 absolute, and no value is NaN. For σ = 0,
the frozen rule (within 1e-3 of 2 Σ_{i≤k} (1 − μ_i)) applies unchanged. The k = |Z| − 1 runs at σ > 0 are reported as
descriptive floors.

### 1.5 Study 2: measurement under noise

After training, each encoder embeds 64 independent noisy renderings per state (σ = 0: the clean rendering). Primary
measure: per-state mean embeddings Ā(z), B̄(z), centred and whitened under p over states, then
R = min_{Q ∈ O(k)} E_{z~p} ‖Q Ā(z) − B̄(z)‖² / (2k). Secondary, reported for every cell and never used for a decision:
the literal frozen reading (whitening over all 64·|Z| observations, then per-state means without re-whitening, same
normalizer).

### 1.6 Study 2: whitening layer and numerics

One whitening matrix is estimated per step from the joint batch (both views, 2,048 rows) and applied to both views. It
is computed by Cholesky factorization of the batch covariance plus 1e-6·I, in float64 on CPU. When one matrix serves
both views, ZCA and Cholesky whitening differ by an orthogonal factor that cancels in the squared distance, so the loss
and its gradient are identical to the ZCA form named in the frozen text; Cholesky is used because the gradient of an
eigendecomposition is unstable when eigenvalues are close.

### 1.7 Study 2: seeds

World quantities (R_m, Fourier frequencies, u(z), the Dirichlet p) use seed 2026 per cell. Pair s ∈ {0, …, 19} uses
encoder seeds 1000 + 2s (modality A) and 1001 + 2s (modality B), and batch-and-noise seeds 5000 + 2s (A) and
5001 + 2s (B): each encoder is trained on its own modality, and the two encoders of a pair never share batches, which
would otherwise push them towards agreement. Code is developed
and debugged only off the registered grid (|Z| = 12, pair seeds ≥ 100). The code's hash is recorded in the research
trail before the registered grid is run, and the grid is run once.

### 1.8 Study 2: rendering scale

The frozen text does not fix the scale of the renderings, without which σ has no meaning. Both arms have unit variance
per input coordinate: R_m has i.i.d. N(0, 1) entries, and each Fourier feature is √2 cos(ωᵀu(z) + b) with ω ~ N(0, 3²I)
and b ~ U[0, 2π). σ = 0.1 and σ = 0.5 are therefore per-coordinate signal-to-noise ratios of 100 and 4.
