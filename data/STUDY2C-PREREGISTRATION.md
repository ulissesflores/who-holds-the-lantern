# Study 2c: who decides what a flexible encoder learns from same-state pairs (separate registration)

Status: frozen when its SHA-256 is timestamped (OpenTimestamps + RFC 3161), before any training on the worlds below.

## 1. Provenance and honesty statement

Studies 2 and 2b are closed and are not revised here. Study 2b verified, for linear encoders, a closed-form optimum
under observation noise (94 of 96 informative cells). Its descriptive MLP cells showed that a flexible encoder trained
on same-state pairs with well-separated renderings does not reach a unique solution (median R between two encoders
of one modality 0.62 at k = 4).

Since then, a full reading of Li (arXiv:2611.16182) established that, for same-state pairs observed through a common
channel P(x | z), every global minimizer of the whitened objective spans a subspace of the top eigenspace of
T_s = AA*, with (Aφ)(x) = E[φ(Z) | X = x] (Li, Theorem 1). The non-zero spectrum of T_s equals that of the
**confusion operator** C(z, z') = Σ_x P(x | z) P(z' | x) acting on functions of the state. Li states that nonlinear
encoders and real modalities are not covered. This study tests that consequence on trained nonlinear encoders, for two
modalities with different channels, and asks what decides the representation where the objective does not (no gap).

**Pilot.** Before writing this registration, two exploratory pilots were run on worlds and seeds that this study never
uses (world seeds 9001-9003, 9101-9103, 9201; encoder seeds from 90,000; 4 pairs per cell). They are reported as
exploratory and are the reason several hypotheses below exist. Pilot facts that shaped the design:

- In the band where the confusion operator has a gap, the trained MLP's per-state representation matched the
  operator's top-k eigenspace (R ≈ 0.004) and the R between two modalities matched the operator prediction (error
  ≤ 0.02).
- With faithful smooth renderings (no gap), encoders of one modality agreed across seeds (R ≤ 0.02) and matched the
  continuation of the operator's top eigenspace from a larger noise level; a modality whose rendering resolves the
  other latent coordinate disagreed completely (R = 1.0).
- With faithful unstructured renderings (random tables), encoders of one modality disagreed (R 0.50-0.61), and
  disagreement fell at intermediate noise and rose again at high noise.

H3 and the B90 condition of H2 are therefore replications of pilot findings on new worlds, not tests of new
predictions. A hypothesis stated informally before the pilots ("seed disagreement is an inverted U in noise in every
world") failed for smooth worlds in the pilot; it survives here only for unstructured worlds (H4).

**Independent review.** A first version of this registration was reviewed before freezing. The review found that its
H1 could not separate "the operator decides" from "the rendering geometry decides" (all band cells were smooth, and
unstructured cells were excluded only by Monte Carlo precision), that its null comparator was too weak, and that some
decision paths existed only in code. This version answers those points: more Monte Carlo draws, a precision threshold
of 0.02, a discrimination test inside H1, a leave-one-out null per modality, and explicit paths for every verdict.
These changes were made from the operator predictions only; no training on the registered worlds had happened.

## 2. Claims under test

- **H1 (the operator decides where it has a gap).** In band cells (§4), the trained encoder's per-state representation
  equals the top-k eigenspace of its modality's confusion operator at that noise level, closer to it than to the
  operator at another noise level or to the principal components of the rendering when those differ; and the R between
  two modalities equals R(V_k(C_A), V_k(C_B)).
- **H2 (where the objective is silent, the rendering geometry decides).** In smooth worlds at the most faithful noise
  level, encoders of one modality agree across seeds, match the continuation of their operator's top eigenspace, and a
  modality whose lantern resolves the other latent direction disagrees with them.
- **H3 (without geometry nothing decides).** In unstructured worlds at the most faithful noise level, encoders of one
  modality disagree across seeds.
- **H4 (inverted U, unstructured worlds).** Seed disagreement is lower at the noise level of the largest operator gap
  than at both ends of the grid. This tests the shape of seed disagreement; in unstructured worlds the largest gap may
  stay below the band threshold, so H4 does not claim identification by the operator.
- **H5 (the dark end).** Seed disagreement at the noisiest level exceeds that at the level of the largest gap.

This is a synthetic study of one encoder family; it says nothing directly about real modalities (Study 7 is the
real-data counterpart).

## 3. Design

- **States.** n = 36, uniform p, same-state pairs (Π = diag p). Smooth family: state z = 6i + j has latent
  u = (i/5, j/5), i, j ∈ {0, ..., 5}.
- **Smooth renderings.** A modality with angle θ draws G ~ N(0, 1)^(128×2) and then b ~ U[0, 2π)^128, sets
  Ω = (G · diag(6, 1.5)) R(θ)ᵀ with R(θ) the 2 × 2 rotation, and renders t(u) = √2 cos(Ω u + b). Per world the
  generator `numpy.random.default_rng(world_seed)` draws, in order, A (θ = 0), B0 (θ = 0), B45 (θ = π/4) and
  B90 (θ = π/2). B0 has A's lantern with independent features; B90 resolves the other latent coordinate.
- **Unstructured renderings.** `default_rng(world_seed)` draws A and then B, each 36 × 128 with N(0, 1) entries.
- **Modality index.** The position of the table in the world: smooth (A, B0, B45, B90) = (0, 1, 2, 3); unstructured
  (A, B) = (0, 1). Stream A′ uses table 0.
- **Observation.** x = t(z) + σε, ε ~ N(0, I_128).
- **Worlds and noise grids.** Smooth: world seeds 3201, 3202, 3203; σ ∈ {1, 2, 3, 4, 6, 10, 16}. Unstructured: world
  seeds 3301, 3302, 3303; σ ∈ {0.5, 1, 2, 4, 6, 10, 16}. 42 cells (world × σ).
- **Encoder and recipe.** Study 2 MLP (Linear 128-128, ReLU, Linear 128-k), k = 4, Study 2 recipe unchanged
  (Adam 1e-2 with cosine decay to 0, 5,000 steps, batch 1,024, joint batch whitening, float64 on CPU).
- **Streams.** Pair seeds s = 300-319. Smooth cells: streams A, A′ (A's table), B0, B45, B90; unstructured cells: A,
  A′, B. Stream j of pair s uses encoder seed 100000 + 10s + j and batch-and-noise seed 200000 + 10s + j.
- **Evaluation.** For every stream, two independent sets of 1,024 noisy renderings per state, from generators seeded
  300000 + 10s + j and 400000 + 10s + j (never used in training). Per-state means are centred and whitened under p;
  R is the Study 2 Procrustes measure. The first set gives every reported R; the R between the two sets of the same
  stream is that stream's **evaluation floor**. Corrected values, computed per pair before taking medians:
  R_c(X-Y) = R(X-Y) − (floor_X + floor_Y)/2, and for a comparison of stream A with a fixed target,
  R_target,c = R_target − floor_A/2.
- **Operators.** For each world, modality and σ, C is estimated by Monte Carlo with 32,000 draws per state (generator
  `default_rng([world_seed, modality index, round(1000σ), replicate])`, replicate 1; one `normal(draws, 128)` call per
  state in state order), symmetrized, centred with H = I − 11ᵀ/n; V_k are the top-k eigenvectors of HCH times √n
  (sign fixed so that the largest-magnitude entry is positive), with eigenvalues λ_1 ≥ λ_2 ≥ ....
  gap_k = λ_k − λ_(k+1). Replicate 2 gives a second estimate; **precision** = R(V_k, V_k′). The principal components of
  modality A, PCA_k, are the top-k left singular vectors of A's centred clean table times √n.

## 4. Frozen predictions and cell classes

`data/study2c_predictions.json`, generated by `scripts/study2c_predict.py` before any training (SHA-256 in §8), gives
for every world, modality and σ: the eigenvalues λ_1..λ_(k+1) of both replicates, gap_k of both replicates, precision,
V_k (replicate 1), and for every cross-modal pair the predicted R_pred = R(V_k(C_A), V_k(C_B)). Classes, computed from
the operators only:

- **Band cell** for modality A: gap_k(A) ≥ 0.005, λ_k(A) ≥ 0.1 and precision(A) ≤ 0.02 (replicate 1 values). A
  cross-modal band cell also needs the same three conditions for B.
- **Faithful end**: the smallest σ of the family's grid. **Dark end**: σ = 16. **σ*** of a world: the grid σ with the
  largest mean of the two replicates' gap_k(A) (first σ on a tie). **σ_c** of a world and modality: the smallest grid σ
  at which that modality is a band cell.
- **Alternatives** (H1), for each band cell of A: the continuation V_k(σ_c) and PCA_k. An alternative **applies** in
  a cell if its R to V_k(σ) is at least 0.1 (both R values are frozen in the predictions file). A **discriminating
  band cell** is a band cell of A where at least one alternative applies.

## 5. Measures

Per pair: R(A-A′), R(A-B) for every B, R_fit = R(A, V_k(C_A(σ))), R_cont = R(A, V_k(C_A(σ_c))) when σ_c exists,
R_PCA = R(A, PCA_k), R_fit of every B stream against its own operator (descriptive), and the floors. Per cell: medians
over the 20 pairs of the corrected values; pairs with non-finite values are dropped from that median and counted.
Secondary, descriptive only: the disattenuated value 1 − (1 − R)/√((1 − floor_X)(1 − floor_Y)).

## 6. Decision rules

- **Common rules.** A cell or world whose required median is not finite (all its pairs non-finite) is "not
  assessable": it is reported and removed from that hypothesis's denominator. Every verdict is evaluated in the order
  not testable, confirmed, refuted, partial ("partial" is any outcome that is neither confirmed nor refuted). A
  comparison "the formula wins" requires a strictly smaller error (a tie is a loss).
- **H1.** A band fit cell confirms if median R_fit,c ≤ 0.05. A band cross-modal cell confirms if
  |median R_c(A-B) − R_pred| ≤ max(0.05, 0.1 · R_pred). **Null comparator**, per band cross-modal cell: the mean
  R_pred over the band cross-modal cells of the same family and the same B, at all σ and worlds except this
  (world, σ); the formula must win in the cell. **Discrimination**, per discriminating band cell: median
  R_fit,c is strictly below the median corrected R to every alternative that applies there (R_cont,c and R_PCA,c, each
  corrected by floor_A/2).
  **Not testable** if there is no band fit cell or no band cross-modal cell. **Confirmed** if ≥ 80% of band fit cells
  confirm, ≥ 80% of band cross-modal cells confirm, the formula wins in ≥ 80% of band cross-modal cells with a null,
  and, if any discriminating cell exists, ≥ 80% of them pass the discrimination. **Refuted** if fewer than 50% of band
  fit cells or of band cross-modal cells confirm, or, if any discriminating cell exists, fewer than 50% pass the
  discrimination. Results are also reported separately per family. If no discriminating cell exists, the report states
  that H1 does not separate the operator from the rendering geometry.
- **H2** (each smooth world, faithful end; premise gap_k(A) < 0.005 there). The world passes if median
  R_c(A-A′) ≤ 0.05, median R_cont,c ≤ 0.05 and median R_c(A-B90) ≥ 0.8. A world failing the premise, or without σ_c
  for A, cannot pass. **Not testable** if no world meets the premise. **Confirmed** if ≥ 2 of 3 worlds pass;
  **refuted** if no world that meets the premise satisfies the first two conditions.
- **H3** (each unstructured world, faithful end). **Confirmed** if median R_c(A-A′) ≥ 0.3 in ≥ 2 of 3 worlds;
  **refuted** if it is ≤ 0.1 in all assessable worlds.
- **H4** (each unstructured world). The world passes if median R_c(A-A′) at σ* is at least 0.05 below its value at
  the faithful end and at least 0.05 below its value at the dark end. **Confirmed** if ≥ 2 of 3 worlds pass;
  **refuted** if none does.
- **H5** (all six worlds). The world passes if median R_c(A-A′) at σ = 16 is at least 0.03 above its value at σ*.
  **Confirmed** if ≥ 4 of 6 worlds pass; **refuted** if ≤ 1 passes.
- **Integrity.** The decision script refuses to run unless the predictions file matches §8 and every one of the 42
  cell records is a registered run (not smoke) with 5,000 steps, pair seeds 300-319 and 1,024 evaluation draws.
- Thresholds were chosen knowing the pilots: applied to them (4 pairs), the rules confirm H1 at the one pilot band
  cell, H2 in the pilot smooth world and H3 in the pilot unstructured world.
- No cell is rerun; every cell and world is reported, with the full per-pair distributions.

## 7. What this study cannot show

It does not test real modalities, other encoder families, other objectives or other recipes. It does not revisit
Studies 2 or 2b. H2 and H3 identify what decides in this synthetic family; they do not establish the mechanism of the
encoder's preference. If no discriminating band cell exists, H1 cannot separate the operator from the rendering
geometry.

The frozen classes (computed from the predictions file before any training) limit H1 further: 11 band fit cells, 10 of
them smooth and one unstructured (world 3303, σ = 6); 30 band cross-modal cells, 29 smooth and one unstructured (the
same cell, which has no leave-one-out null). Seven cells discriminate, six smooth and one unstructured, all against the
rendering's principal components (R between 0.22 and 0.35); the continuation alternative applies nowhere, because the
operator's top eigenspace barely moves across the smooth band. H1 is therefore mainly a test in smooth worlds. In
unstructured worlds the largest gaps of A lie just below the band threshold (0.0027-0.0049 at σ = 4 and 0.0032-0.0047
at σ = 6, replicate 1, except world 3303 at σ = 6); the threshold was kept as first registered and not lowered after
seeing the predictions.

## 8. Frozen artefacts

- Predictions: `data/study2c_predictions.json`, SHA-256 `fdc85df3936422b58f6bee67501e6bb260f7e51a97d5bd07ef323949129b7ef8`.
- Code: the bundle SHA-256 is recorded in the research trail before the run (the bundle contains this document, so its
  hash cannot appear here).
