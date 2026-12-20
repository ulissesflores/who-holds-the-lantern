# Amendment 2 to the pre-registration — 2026-12-15 (America/Sao_Paulo)

Amendment 1 lives in `data/PREREGISTRATION-AMENDMENTS.md`, whose stamped hash must not change, so this amendment has
its own file. Its SHA-256 is timestamped like the original before any registered cell runs.

**Results that existed when this was written.** No registered cell of Study 2 (|Z| ∈ {45, 90}, pair seeds 0-19) had
been run. Off the grid (|Z| ∈ {12, 40, 81}, pair seeds ≥ 100, 4 pairs per cell) the following existed: a 48-cell smoke
run over all kernels, arms, encoders and noise levels at |Z| = 12; and control-cell diagnostics (class kernel only) on
training budget, learning-rate schedules, a fixed evaluation set, and size. Study 1 (both halves), Study 3 and Study 5
were complete. Every choice below was made from the control cells (class kernel) and from the rendering tables, which
are fixed by the world seed and contain no training outcome; no choice was made from same-state cells.

## 2.1 Why

1. With the frozen recipe (Adam, constant lr 1e-3, 5,000 steps), shared-geometry control cells do not reach the
   analytic minimum: the loss spikes and does not settle, also at 50,000 steps.
2. The shared-geometry rendering is numerically rank-deficient. Computed from the world seed for the registered sizes
   (centred 128-dimensional table, rank at relative tolerance 1e-6 / 1e-10; condition number over the top |Z| − 1
   singular values):

   | |Z| | arm | modality A | modality B |
   |---|---|---|---|
   | 45 | independent | 44 / 44; 3.5 | 44 / 44; 3.9 |
   | 45 | shared | 38 / 44; 3.0e7 | 38 / 44; 2.7e7 |
   | 90 | independent | 89 / 89; 11.5 | 89 / 89; 9.8 |
   | 90 | shared | 47 / 74; 1.7e14 | 52 / 78; 1.6e13 |

   At |Z| = 90 the shared arm cannot represent the class contrasts with a linear encoder (about half of their norm
   lies outside the reachable space), and the MLP did not converge at the neighbouring size |Z| = 81 under any tested
   recipe. Whitening to k = |Z| − 1 dimensions is impossible there, so P2.3 fails by construction in those cells.
3. The rule of Amendment 1.4 for σ > 0 compares means of noisy batch losses whose own fluctuation exceeds the 1%
   threshold.

Under the frozen rules, items 1-2 would make P2.1 or P2.3 fail and Study 2 be declared faulty for reasons unrelated to
the paper; worse, non-convergence would push P2.2 cells towards "fail", the outcome the thesis expects.

## 2.2 Recipe

Adam with learning rate 1e-2 and cosine decay to zero over 5,000 steps, batch 1,024, for every cell. Chosen on control
cells: it removes the loss spikes and makes the MLP control cells converge up to |Z| = 40; 20,000 steps added nothing.

## 2.3 Convergence when σ > 0

A fixed evaluation set of 16,384 positive pairs per modality, with noise drawn once from seed 7000 + cell index, is
whitened jointly as in training. A run converges if |L(5,000) − L(4,000)| ≤ max(1e-3, 0.02 · L(5,000)) on this set and
no value is NaN. For σ = 0 the frozen rule (within 1e-3 of the analytic minimum) applies unchanged.

## 2.4 Validity is decided per (|Z|, arm, encoder)

P2.1 and P2.3 are evaluated separately for each combination of |Z|, arm and encoder. A P2.2 cell (kernels i-ii,
k ∈ {4, 8}, σ ∈ {0.1, 0.5}, shared arm, MLP) is **counted** only if every P2.1 cell and every P2.3 cell with the same
|Z|, the shared arm and the MLP passes. The 80% rule of P2.2 applies to the counted cells. If no P2.2 cell is counted,
P2.2 is reported as undecidable, never as passed or failed. Combinations that fail P2.1 or P2.3 are reported with
their rendering rank and condition number, and declare that combination faulty, not the whole study.

## 2.5 Execution

The registered grid (288 cells, 20 pairs each) runs once, from the code whose hash is recorded in the research trail
before the run, on a hosted GPU runtime (Google Colab) in float64; this replaces "float64 on CPU" in Amendment 1.6,
and the device, GPU model and library versions are recorded per cell. Each cell writes its result atomically; after
an interruption, the run resumes with the cells that have no result file. No cell is rerun.
