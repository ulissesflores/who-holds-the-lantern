# Pre-registration — Who Holds the Lantern?

Frozen on 2026-12-15 (America/Sao_Paulo), before any simulation or training in this repository was run.
The SHA-256 of this file is timestamped with OpenTimestamps (Bitcoin) and RFC 3161 (FreeTSA); see
`timestamps/`. This file is never edited after the stamp: amendments are appended below "Amendments",
dated, and never rewrite the frozen text. Paper numbering is used throughout.

## Object of study

Balestriero, R., & LeCun, Y. (2026). *Proving and Improving the Platonic Representation Hypothesis with
JEPAs* (arXiv:2610.39302v1). Upstream code: `github.com/galilai-group/prh-proof`, pinned at commit
`5f660895d370083eeecb6a8da86407835cf50ceb` (2026-11-22).

## Thesis

The theorem is correct and conditional; the headline is not. Convergence is fixed by the positive-pair
distribution π, i.e., by whoever decides which observations count as "the same scene". Three bridges between
theorem and headline:

- **(a) Uniqueness.** With same-state pairs (π = diag(p), K = I), every centred whitened state function minimizes
  the objective, so uniqueness up to rotation fails for k < |Z| − 1 (Li, arXiv:2611.16182). Tested in Study 2.
- **(b) Metric.** Mutual k-NN on 1,024 pairs captures coarse structure only (Koepke et al., arXiv:2604.18572).
  Cited, not tested here.
- **(c) Baseline.** Part of the retrieval gap between the good-view JEPA and next-token prediction on caption pairs
  may come from the read-out position, not the objective (Bernwald, alphaXiv, 2026-11-09, preliminary, one seed).
  Tested in Study 4.

## Study 1 — Reproduction of the paper's theory (confirmatory by design)

Upstream: `pytest tests/test_theory.py` at the pinned commit (19 tests; the upstream test named "prop3" is the
paper's Proposition 4). Ours: independent re-derivations of Proposition 1, Theorems 2-3 and Proposition 3 on random
finite worlds. This study cannot refute the thesis and is reported as reproduction. Any failure is reported verbatim.

## Study 2 — Which minimizer does gradient training pick? (risk-bearing for thesis (a))

**States and kernels.** |Z| ∈ {45, 90} (divisible by every C used), p uniform unless stated; k ∈ {4, 8, |Z| − 1}. Kernels, with K = D^{-1/2} π D^{-1/2}:

- (i) same-state: π = diag(p);
- (ii) same-state with p ~ Dirichlet(1) (seeded);
- (iii) class kernel with C = k + 1 classes of equal size (for k = |Z| − 1: C = 5):
  π(z, z') = p(z) [ (1 − w) 1{z = z'} + w 1{c(z) = c(z')} / n_c ], w ∈ {0.2, 0.5}. Its centred spectrum is
  eigenvalue 1 with multiplicity C − 1 and 1 − w elsewhere, so the relative gap at k = C − 1 is w ≥ 0.2.

**Renderings (two "modalities" A and B; independent noise ν ~ N(0, σ²I), σ ∈ {0.1, 0.5}, drawn per view).**

- *Independent arm:* x_m = R_m e_z + ν, with R_m a fixed random 128 × |Z| matrix per modality (128 ≥ |Z|, so the k = |Z| − 1 control is representable) (one-hot through random features).
- *Shared-geometry arm:* each state has a latent coordinate u(z) ∈ [0, 1]² (seeded uniform); x_m = φ_m(u(z)) + ν, with
  φ_m fixed random Fourier features (128 dims, frequencies drawn per modality from N(0, 3²)). Both modalities are smooth
  maps of a common geometry, so an inductive bias could restore agreement.

**Encoders and objective.** Linear map and a 2-layer MLP (width 128, ReLU), followed by a hard whitening layer
(batch ZCA, the W-MSE form), so every iterate is exactly whitened under the batch. Loss = mean squared distance between
the whitened embeddings of the two views of a positive pair (the objective of Proposition 1 in its hard-constraint
form). Adam, lr 1e-3, 5,000 steps, batches of 1,024 positive pairs sampled from π. Twenty independent pairs of encoders
(seeds 0-19) per cell.

**Measure.** After training, embeddings are re-centred and whitened under p (over observations when σ > 0).
R = min_{Q ∈ O(k)} E_{z~p} ‖Q Ã(z) − B̃(z)‖² / (2k); 0 = identical up to rotation, 1 = Li's bound. Full
distributions are reported.

**Convergence.** A run converges if its final loss is within 1e-3 of the analytic minimum 2 Σ_{i≤k} (1 − μ_i) (σ = 0
cells; for σ > 0 the noise floor is estimated from the k = |Z| − 1 control). Unconverged or NaN runs count as failures.

**Predictions and decision rules (unit = cell; a cell passes if ≥ 19 of 20 pairs give R < 0.05).**

- **P2.1** (kernel iii, k = C − 1 ∈ {4, 8}, both arms, both encoders): every cell passes. If any fails, the simulation is
  declared faulty, never the paper, unless the frozen test suite reproduces the failure analytically.
- **P2.2** (kernels i-ii, k ∈ {4, 8}, **shared-geometry arm, MLP**; decided on this arm only): our expectation is that
  cells fail. **If ≥ 80% of these cells pass, the article states that Li's objection is logically right but does not bite
  in practice for gradient training with a shared-geometry rendering.** Otherwise it states that the inductive bias of
  these encoders does not restore uniqueness. The independent arm is reported as a sanity check, not as evidence.
- **P2.3** (control, k = |Z| − 1, kernels i-ii, σ = 0): every cell passes. If not, Study 2 is declared invalid
  (training does not reach the minimizer) and reported as such.

## Study 3 — Spectrum of the paper's own pairing (descriptive, no prediction)

Over the Flickr30k training-split images: K = D^{-1/2} W D^{-1/2}, with W_ij = number of caption pairs (one caption
of image i, one of image j, self-pairs included) whose cosine similarity under the public sentence encoder
`sentence-transformers/all-MiniLM-L6-v2` exceeds τ ∈ {0.6, 0.7, 0.8, 0.9}, plus the exact same-image kernel (τ = 1).
The constant eigenvector is excluded. Reported: number of connected components, the full spectrum, and the relative
eigengap (λ_k − λ_{k+1}) / λ_k for k ∈ {32, 128, 384} (384 = the encoder width; 32 and 128 = the paper's nuisance analysis).

## Study 4 — Replication of the read-out audit (risk-bearing for thesis (c); GPU)

**Arms (upstream recipe and `train.py` unchanged: Flickr30k, 200 epochs, batch 256, AdamW lr 5e-4, SIGReg 0.02).**
Next-token prediction on caption pairs (`--modality text --objective ntp --caption-views`) and good-view text JEPA
(`--modality text --caption-views`), seeds 0, 1, 2 each.

**Image side.** Primary: frozen DINOv2 ViT-B/14 (`evaluate.py embed dinov2`), the reference against which the audit's
numbers were reported. An image JEPA (`--modality image`, seed 0) is secondary and descriptive, run only if the compute
ceiling allows.

**Read-outs of the next-token model.** Primary: `evaluate.py embed <ckpt> <out> --last-token`, i.e. the state at
[SEP] of `[CLS] a [SEP]`. Before any test-set evaluation, we verify on one checkpoint that this index is the [SEP] token;
no code change. Also reported: the model's default pooling (the paper's). No read-out is chosen on test pairs.

**Metrics.** Rotation fitted on the 1,014 validation pairs; image-to-caption R@1 (key `R@1`, not `wR@1`) among the
1,000 test captions; mutual 10-NN on the 1,000 test pairs; backbone features (`--key embedding`); final checkpoints only.

**Decision rules (R@1 in points).**

- D = mean(JEPA) − mean(NTP-[SEP]). **Replicates** if D ≤ 2.0; **does not replicate** if min(JEPA) − max(NTP-[SEP]) > 2.0;
  otherwise inconclusive.
- Co-primary for thesis (c), paired within checkpoint: G_s = (SEP_s − pool_s) / (mean(JEPA) − pool_s). (c) is supported
  if G_s > 0.25 for all three seeds.
- Mutual 10-NN (a separate claim): the audit replicates on this metric if the JEPA lead over NTP-[SEP] is smaller than
  its lead over NTP-pooling in every seed, and stays > 0.03.

**Failure handling.** Collapse = final R@1 < 0.005 or effective rank < 10; a collapsed run is reported and replaced once
by seed 3 (then 4), logged as an amendment. A Colab disconnect is resumed with `--resume` from the last checkpoint and
flagged; a run is never restarted from scratch with the same seed. GPU type, bf16 support and the commit of
`stable-pretraining` are recorded per run. With three seeds and the paper's ±1.5-point half-range, the test is
low-powered; the article says so.

**Compute ceiling.** 150 Colab compute units. If a pilot shows the design exceeds it, the secondary image JEPA is
dropped first, then nothing else; any reduction is recorded as a dated amendment before training continues.

## Study 5 — Arithmetic of the paper's numbers

Every number quoted from the paper is recomputed from primary quantities in its tables and parameters. Tolerance:
half a unit of the last reported digit. Each divergence becomes a line in the article.

## What is not claimed

We do not retrain the large models, do not claim the authors hid anything (π is in the statement of Theorem 1), and do
not claim the Platonic Representation Hypothesis is false.

## Amendments

(none)
