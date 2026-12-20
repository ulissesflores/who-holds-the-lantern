# Study 7: the caption lantern seen through frozen encoders (separate registration)

Status: frozen when its SHA-256 is timestamped (OpenTimestamps + RFC 3161), before the registered run embeds any
caption. One pipeline check ran before the freeze (section 6).

## 1. Question and provenance

Li (arXiv:2611.16182) shows that with same-state positive pairs the pair kernel over world states is the identity, so
Balestriero and LeCun's Theorem 1 is vacuous there. Captions of one photograph are such pairs: at the level of world
states their pair kernel is the identity, and this study does **not** change that. Li's own Theorem 1 locates the
minimizer of the whitened objective in the top eigenspace of T_s = AA*, with (Aφ)(x) = E[φ(Z) | X = x], an operator on
functions of the observation.

This study asks what determines the optimum of a **linear JEPA head on a frozen text encoder** trained on same-image
caption pairs of Flickr30k (the setting of the evaluated papers' caption experiments, with the encoder frozen). For
features f, that optimum is the top-k generalized eigenvectors of (P, S), with S the covariance of f and P the
symmetrized covariance between paired captions (the Study 2b formula). The generalized eigenvalues ρ_i are the
Rayleigh-Ritz values of T_s on the span of the centred features, assuming the five captions of an image are
conditionally i.i.d. given the image; they are lower bounds of the non-trivial eigenvalues of T_s. They are not a
test of whether captions identify their image: even then ρ for a linear feature is the share of its variance that lies
between images, below 1 whenever the feature varies across captions of one image.

Questions: (C1) the restricted spectrum (descriptive); (C2) is the top-k optimum identified at this sample size?
(C3) can the faithful end be certified? (C4) do different frozen encoders yield the same image-level representation,
or does the encoder, as part of the lantern, decide it? C4 is the real-data counterpart of the cross-modal measure of
Study 2c.

## 2. Data and feature maps (pinned)

- **Captions.** `flickr_annotations_30k.csv` of the dataset `nlphuji/flickr30k`, revision
  `2b239befc81b6e3f035ce6bd52f5f4d60f5625f7`, SHA-256
  `395990db603ab8bafd5c7ab2746b22058bb1e75b78b3eb56ad755931364ac137` (the file Study 3 used). Split `train`; the run
  stops unless it holds exactly 29,000 images with 5 captions each. Captions are never copied into the repository.
- **TF-IDF.** scikit-learn `TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True)` with the
  vocabulary restricted to terms that occur in the captions of at least 2 distinct images (document frequency counted
  per image, so that no term enters only through the captions of one image), then `TruncatedSVD(n_components=768,
  random_state=0)`; both fitted on all train captions, without pairing information. Other options are library
  defaults.
- **BERT.** `google-bert/bert-base-uncased`, revision `86b5e0934494bd15c9632b12f734a8a67f723594`, weights
  `model.safetensors` SHA-256 `68d45e234eb4a928074dfd868cead0219ab85354cc53d20e772753c6bb9169d3`; masked-language-model
  pre-training only; mean of the last hidden layer over non-padding tokens; inputs truncated to 64 tokens.
- **Platonic JEPA.** Folder `text_jepa/` of `galilai-group/platonic-captioner-photo`, revision
  `c93499dfd07fc19c03469074216d9ae26f409f39`, weights `text_jepa/model.safetensors` SHA-256
  `9b53aee225a56aec1339e011cb2fd53ce34b88f17b56a070d02b12f9722d83c8`; trained on English Wikipedia text only; readout
  as stated in that folder's `config.json`: "last hidden state of [CLS] (add_pooling_layer=False)", 64 tokens. The
  folder's `mean.safetensors` is hashed but not used: features are centred as in section 3.
- The SHA-256 of every downloaded file (weights, configuration, tokenizer) is recorded in the research trail before
  the registered run, and the run refuses files that differ. Embedding on the CPU in float32, batch 256; the
  embedding matrices are kept outside the repository and their SHA-256 recorded.

## 3. Estimator

- Features are centred on the mean of the captions in use. S = covariance over captions; P = mean over the 10
  unordered same-image caption pairs of (f_a f_bᵀ + f_b f_aᵀ)/2. Generalized eigenproblem P w = ρ (S + εI) w with
  ε = 1e-6 · trace(S)/d; eigenvalues sorted descending; W_k = top-k eigenvectors.
- **Splits.** Images are split at random into two halves with split seeds 0-19 (the second half gets the extra image
  when the count is odd). Each half is centred on its own mean.
- **Cross-fitted spectrum.** Directions from one half; pair correlation ρ̃_i = wᵢᵀ P_other wᵢ / wᵢᵀ S_other wᵢ on the
  other half, both directions (40 values per index); reported as the median and the 40 values. Cross-fitted gaps
  ρ̃_k − ρ̃_(k+1) are reported as their 40 values. The in-sample spectrum on all images is reported with a bootstrap
  interval (200 image resamples, seed 0) for ρ_k only.
- **Split-half replicability** at k ∈ {32, 128}: for each split, W_k from each half; every caption is projected
  through both, averaged per image over its 5 captions, centred and whitened with uniform weights over images; R is the
  Study 2 Procrustes measure between the two; the largest principal angle is also reported. **Null:** the same on the
  same halves after replacing, within each half, the pairing by a random permutation π of images without fixed points
  (a single cycle, seeded by the split seed and the half): for every caption-index pair a < b, caption a of image z is
  paired with caption b of image π(z). 20 null splits.
- **Cross-map agreement** at k ∈ {32, 128}: per-image top-k representations of each feature map from all images (same
  construction), R between every two maps; chance reference per map: R between its representation and the same
  representation with images permuted (seeds 0-19), median.

## 4. Decision rules (per feature map, or pair of maps, and k ∈ {32, 128})

- **C1, restricted spectrum.** Descriptive: in-sample and cross-fitted spectra and gaps.
- **C2, identification.** "Identified" if the median split-half R ≤ 0.05 and it is below the 5th percentile of the
  null; "not identified" if the median split-half R ≥ 0.20 or it is not below the null's 5th percentile; otherwise
  "weakly identified". Because the permuted pairing leaves almost no signal, the discrimination rests on the 0.05 and
  0.20 thresholds; the same R threshold is looser at k = 128 than at k = 32, hence the reported largest angle.
- **C3, faithful end.** A lower bound certifies only the faithful end: "faithful end" if the cross-fitted median
  ρ̃_k > 0.9; otherwise reported as "lower bound ρ̃_k; position of the unrestricted operator undetermined".
- **C4, who decides.** For each pair of maps: "encoder-independent" if R ≤ 0.05; "encoder-dependent" if R ≥ 0.20 and R
  is below both maps' chance references; otherwise "mixed". Summary: "the encoder decides" if every pair is
  encoder-dependent at k = 32; "the captions decide" if every pair is encoder-independent at k = 32; otherwise mixed.
- Stated expectation (not a rule): C2 "identified" at k = 32 and weaker at k = 128.
- The run is executed once: it refuses to overwrite an existing result. No step is rerun; all maps, splits and nulls
  are reported.

## 5. What this study cannot show

It measures the operator only on the span of three frozen feature maps (lower bounds of the eigenvalues of T_s), on
one caption dataset, on the text side. It does not address the pair kernel over world states (which stays the
identity for same-image captions), does not train any encoder, and does not test the evaluated papers' theorems.

## 6. Frozen artefacts

- Code: the bundle SHA-256 and the SHA-256 of every downloaded file are recorded in the research trail before the
  registered run; the bundle packs `code/`, `scripts/` and `pyproject.toml`, and the run checks it before starting.
- Pipeline check before the freeze: one smoke run on the downloaded files (the first 300 train images, 1,500
  captions, 2 splits, 10 bootstrap resamples, SVD rank 200), written outside the repository. Only the structure of
  its output and the finiteness of its numbers were inspected; no value was read. Its output SHA-256 is in the
  research trail. It exposed two code defects, fixed before the freeze, neither of which changes a registered
  quantity: a spectrum slice that misaligned when the spectrum is shorter than the kept length, and a deprecated
  precision argument (float32 either way).
