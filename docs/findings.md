# Findings

Results of each study, read from the frozen output files. The path of the file is next to every number. Verdicts are
worded as the decision files and registrations word them. Where a median or a count is computed here from the per-run or
per-cell values in a file, the sentence says so. Nothing in this page is a new analysis; the questions, thresholds and the
limits of each study are in the registrations under `data/`, and the decisions behind them in `docs/adr/`.

Notation: R is the Procrustes disagreement between two representations (0 = identical up to rotation, 1 = the maximum
the registration allows); k is the representation dimension; |Z| is the number of world states.

## Study 1: reproduction of the paper's theory (confirmatory by design)

- Upstream tests at the pinned commit `5f660895d370083eeecb6a8da86407835cf50ceb`: 19 test functions, 37 cases, 37 passed,
  0 failed (`output/study1/upstream.json`; the source recorded there is a local mirror at that commit).
- Independent re-derivation against upstream functions on 60 random worlds (`output/study1/crosscheck.json`): the largest
  absolute differences are 1.1e-15 (spectrum), 7.1e-15 (value of the Proposition 1 minimum), 1.9e-14 (minimizer rotation
  distance), 3.4e-14 (Theorem 2 operator norm), 1.3e-11 (Theorem 2 bound) and 5.3e-08 (Theorem 3 bound).
- The registration states that this study cannot refute the thesis and is reported as reproduction.

## Study 2: which minimizer does gradient training pick?

Registered grid: 288 cells of 20 encoder pairs; decision file `output/study2/decision.json`.

- **Verdict per combination.** All eight combinations of |Z| (45, 90), arm (independent, shared) and encoder (linear,
  MLP) have status `faulty` (a P2.1 or P2.3 control cell fails). The number of failing control cells is: |Z| = 45:
  independent linear 2, independent MLP 2, shared linear 10, shared MLP 11; |Z| = 90: independent linear 4, independent
  MLP 4, shared linear 9, shared MLP 12.
- **P2.2** (same-state kernels, shared arm, MLP; the registered 80% rule): `undecidable`. Of the 16 P2.2 cells, 16 are
  present and 0 are counted, so there is no pass fraction (`p22_cells`, `p22_counted`, `p22_pass_fraction`,
  `p22_verdict`).
- The independent arm, reported as a sanity check, has a pass fraction of 0.0
  (`independent_arm_sanity_pass_fraction`).
- The shared-arm rendering tables are numerically rank-deficient at both sizes (condition numbers 3.0e7 and 2.7e7 at
  |Z| = 45 in `combinations["45|shared|linear"].rendering_tables`), which Amendment 2 gives as the reason the shared-arm controls fail
  (`data/PREREGISTRATION-AMENDMENT-2.md`, section 2.1).

Post hoc diagnosis (`output/study2/linear_optimum.json`, 72 linear cells, written after the run): the closed-form
population optimum for a linear encoder predicts the measured median R. The largest absolute difference between
`R_predicted` and `R_measured_median` is 0.0031 over the 40 independent-arm cells and 0.0446 over the 32 shared-arm cells
(largest in `n45_k8_class0.2_shared_linear_s0.1`: predicted 0.0553, measured 0.0999). This diagnosis does not change the
registered verdict.

## Study 2b: linear encoders under observation noise

Registered after seeing the Study 2 run, with predictions frozen before training (`data/study2b_predictions.json`);
decision file `output/study2b/decision.json`.

- **Verdict: `formula_verified`.**
- Informative cells: 94 of 96 confirm (`fraction_informative_confirming` 0.9792; threshold 0.90). Negative controls: 36 of
  36 (`fraction_controls_confirming` 1.0). The formula beats the null comparator in all informative cells
  (`fraction_formula_beats_null` 1.0; `null_comparator_holds` true).
- A cell confirms when at least 19 of its 20 pairs converged and both R values are within the tolerance. Taken alone, the cross-modal part (A-B) holds in 95 of 96 informative cells and the
  same-modality part (A-A') in 95 of 96.
- The two informative cells that do not confirm are `n90_k8_dirichlet_independent_linear_s0.5` (world 3102; error of
  the A-A' median 0.0054) and `n45_k8_same_shared_linear_s0.1` (world 3102; error of the A-B median 0.0055); the registered
  tolerance is max(0.003, 0.05 times the prediction).
- Descriptive cells, not counted: 24 cells, 22 confirm (the two that do not are `n90_k4_class0.5_shared_linear_s0.5`,
  world 3101, and `n45_k4_class0.2_shared_linear_s0.5`, world 3103).
- Descriptive MLP cells (`secondary_mlp_cells_not_counted`, world 3101, |Z| = 45, sigma 0.5; medians over the 20 values
  of `R_AB` and `R_AAprime`): same-state kernel, k = 4: A-B 0.760, A-A' 0.625; k = 8: A-B 0.642, A-A' 0.521. Class kernel
  0.2, k = 4 and k = 8: both below 2e-5.
- The registration states what this study cannot show: it does not test the paper's theorem for the function class the
  paper assumes and does not change the Study 2 verdict.

## Study 2c: what decides what a flexible encoder learns from same-state pairs

Registered with predictions frozen before training (`data/study2c_predictions.json`); decision file
`output/study2c/decision.json` (status `complete`, 42 cells, `nan_pairs_total` 0).

| Hypothesis | Verdict | Evidence in the file |
| --- | --- | --- |
| H1, the operator decides where it has a gap | confirmed | band fit cells 10 of 11 confirm (0.9091), band cross-modal cells 30 of 30 (1.0), formula beats the null in 26 of 29 cells with a null (0.8966), discrimination 7 of 7 (1.0) |
| H2, where the objective is silent the rendering geometry decides | confirmed | 3 of 3 smooth worlds pass |
| H3, without geometry nothing decides | confirmed | `R_faithful` of the three unstructured worlds: 0.578, 0.604, 0.628 |
| H4, inverted U in unstructured worlds | confirmed | 3 of 3 worlds pass |
| H5, the dark end | confirmed | 5 of 6 worlds pass (smooth world 3201 does not: `R_dark` 0.0035, `R_star` 0.0001) |

The H1 evidence is mainly from smooth worlds: by family, the unstructured family has one band fit cell and it does not
confirm (`per_family.unstructured.fraction_fit_confirming` 0.0; `R_fit_c` 0.1225 in world 3303, sigma 6.0). The frozen
registration states this limit (`data/STUDY2C-PREREGISTRATION.md`, section 7). The study is synthetic and one encoder
family; it says nothing directly about real modalities.

## Study 3: spectrum of the caption pairing kernel (descriptive)

Flickr30k training split: 29,000 images, 5 captions each, 145,000 captions (`output/study3/results.json`). Kernels use
`all-MiniLM-L6-v2`, whose training pairs include Flickr30k captions (`data/STUDY3-NOTES.md`, Note 2), so the spectra
describe that encoder on this dataset. Global reading (`literal`, the reading registered as primary; both readings
carry equal weight per Note 1):

| tau | components | largest component | multiplicity of eigenvalue 1 | relative eigengap at k = 32 / 128 / 384 | unique top-k eigenspace (k = 32, 128, 384) |
| --- | --- | --- | --- | --- | --- |
| 0.6 | 15 | 28,986 | 14 | 3.1e-05 / 1.6e-03 / 3.7e-04 | yes, yes, yes |
| 0.7 | 1,206 | 27,713 | 1,205 | 0 / 0 / 0 | no, no, no |
| 0.8 | 10,769 | 16,478 | 10,768 | 0 / 0 / 0 | no, no, no |
| 0.9 | 23,521 | 780 | 23,520 | 0 / 0 / 0 | no, no, no |
| 1.0 (same image) | 29,000 | 1 | 28,999 | 0 / 0 / 0 | no, no, no |

Source: `per_tau` entries of `output/study3/results.json`. At tau = 1 every non-trivial eigenvalue is 1 by construction
(Note 1). The per-component reading, which removes the top mode of every component, is in the same file under
`per_component`.

## Study 4: read-out replication (GPU)

"Pooled" is the default pooling of the next-token model: the mean over the non-padding tokens, as in
[`prh/models.py`](https://github.com/galilai-group/prh-proof/blob/5f660895d370083eeecb6a8da86407835cf50ceb/prh/models.py)
of the upstream code at the pinned commit.

Six registered runs, none collapsed, none replaced; decision file `output/study4/decision.json` (`status` `decided`).
R@1 is a fraction in the file; the registered decision uses points.

| Run | Primary R@1 | Primary mutual 10-NN | Pooled R@1 (next-token only) |
| --- | --- | --- | --- |
| good-view JEPA, seed 0 | 0.254 | 0.2288 | n/a |
| good-view JEPA, seed 1 | 0.246 | 0.2343 | n/a |
| good-view JEPA, seed 2 | 0.255 | 0.2305 | n/a |
| next-token ([SEP] read-out), seed 0 | 0.224 | 0.1855 | 0.149 |
| next-token ([SEP] read-out), seed 1 | 0.209 | 0.1671 | 0.130 |
| next-token ([SEP] read-out), seed 2 | 0.228 | 0.1743 | 0.139 |

- **D = 3.1333 points; `verdict_D` is `inconclusive`** under the registered bands (replicates if D <= 2.0; does not
  replicate if min(JEPA) - max(NTP-[SEP]) > 2.0).
- Thesis (c): G_s = 0.7305, 0.6493, 0.7899 for the three seeds, all above 0.25; `thesis_c_supported` is true.
- Mutual 10-NN: `mknn_audit_replicates` is true (the JEPA lead over next-token with the [SEP] read-out is smaller than
  its lead over the pooled read-out in every seed, and above 0.03).
- With three seeds the test has low power, as the registration says. The secondary image JEPA was not run
  (`data/PREREGISTRATION-AMENDMENT-4.md`).

## Study 5: arithmetic of the paper's numbers

`output/study5/results.json`, from `data/study5_paper_numbers.json` (the numbers as printed in the paper): 185 items; 172
recomputable, 13 not recomputable from the paper's own quantities. Of the 172: 157 match (4 of them using inputs the paper does not print),
15 diverge. Of the 15, 13 are explained by rounding of the printed inputs and 2 are not:

- `S5-143` (Appendix C, "Other vision families", p. 34): the text says "each of the six"; Table 18 has nine rows.
- `S5-153` (Section 4.4 and Appendix C): the grid as described gives 47 cells; the text says 45.

## Study 7: census of the caption pair operator on three frozen text encoders

`output/study7/results.json` (29,000 images, 5 captions each, 20 split-half draws, 200 bootstrap resamples). The
generalized eigenvalues are lower bounds of the non-trivial eigenvalues of Li's operator (ADR 0006). Medians are computed
here from the 20 values of `split_half_R` and `split_half_R_null` per map and k.

| Map | k | Median split-half R | Median R under permuted pairing | C2 label | Cross-fitted rho_k (`C3_value`) | C3 label |
| --- | --- | --- | --- | --- | --- | --- |
| TF-IDF + SVD | 32 | 0.040 | 0.717 | identified | 0.655 | lower bound; position of the unrestricted operator undetermined |
| TF-IDF + SVD | 128 | 0.067 | 0.565 | weakly identified | 0.364 | same |
| BERT mean | 32 | 0.045 | 0.709 | identified | 0.519 | same |
| BERT mean | 128 | 0.097 | 0.584 | weakly identified | 0.210 | same |
| text JEPA (CLS) | 32 | 0.044 | 0.725 | identified | 0.651 | same |
| text JEPA (CLS) | 128 | 0.077 | 0.582 | weakly identified | 0.327 | same |

- Cross-map R at k = 32 (`cross_map.32.R`): TF-IDF-BERT 0.437, TF-IDF-JEPA 0.376, BERT-JEPA 0.224; chance reference
  (permuted images) about 0.972. At k = 128: 0.431, 0.422, 0.364; chance about 0.944.
- **C4 summary at k = 32: "the encoder decides"** (`C4_summary_k32`); every pair of maps is labelled
  `encoder-dependent` at k = 32 and at k = 128 (`cross_map.<k>.C4.pairs`).
- The census does not test whether captions identify their image, and covers the text side of one dataset
  (`data/STUDY7-PREREGISTRATION.md`, section 5).

## Post hoc: contrasts on the printed Table 7 of the evaluated paper

`output/table7_contrasts.json`, arithmetic on the printed values (`data/paper_table7.json`); differences are in the units
of the printed scores (WiT and Flickr R@1). "Separated" is the flag in the file: the lower end of the printed interval of the higher row is above the upper end of the lower row.

| Contrast | Factor | WiT difference | WiT separated | Flickr R@1 difference | Flickr separated |
| --- | --- | --- | --- | --- | --- |
| V1: 50M-recap3-good vs 50M-recap3-bad | views | 0.062 | yes | 0.086 | yes |
| V2: 50M-llava2-good vs 50M-llava2-bad | views | 0.004 | no | 0.061 | yes |
| T1: 50M-llava2-bad vs 50M-alt-bad | texts | 0.036 | yes | 0.126 | yes |
| T2: 50M-recap3-bad vs 50M-alt-bad | texts | 0.007 | yes | 0.091 | yes |
| N1: 2M-alt-para-good vs 2M-alt-bad | confounded | 0.005 | yes | 0.053 | yes |

Ratios of the text-to-view differences (`ratios`): T1/V1 0.58 (WiT) and 1.47 (Flickr R@1); T1/V2 9.00 and 2.07; T1/N1
7.20 and 2.38.

## What this page does not contain

No number from the article text is repeated here unless it is in one of the files above. The pre-registered statement of
what is not claimed is in `data/PREREGISTRATION.md`, section "What is not claimed".
