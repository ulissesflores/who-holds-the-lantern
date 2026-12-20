# Study 3: dated notes (post hoc, after the run)

The Study 3 section of `PREREGISTRATION.md` is frozen and is not edited. These notes were written after its run
(`output/study3/results.json`) and change no number; they fix how the results may be read.

## Note 1 (2026-12-17): two readings of "the constant eigenvector is excluded"

The frozen text excludes "the constant eigenvector". When the graph of a kernel has C connected components, that
sentence has two readings, and both are computed and reported in `results.json`:

- **Global**: only the global constant mode is removed, so eigenvalue 1 keeps multiplicity C − 1 (the component
  indicators).
- **Per component**: the top mode of every component is removed, leaving only the fluctuations inside components.

`results.json` labels the global reading "primary". That label was assigned after the numbers were seen, so it carries
no evidential weight: the two readings stand on equal footing, and any statement that depends on the choice reports
both.

At τ = 1 (the exact same-image kernel) every image is its own component and every non-trivial eigenvalue equals 1 by
construction; this restates the argument of Li (arXiv:2611.16182) and is not an empirical finding. The empirical
content of Study 3 is the spectrum at τ = 0.6 (one component of 28,986 images plus 14 isolated images, with unique
but nearly degenerate top-k eigenspaces) and the number of components at τ ≥ 0.7 (1,206, 10,769 and 23,521 at
τ = 0.7, 0.8 and 0.9).

## Note 2 (2026-12-17): the sentence encoder saw Flickr30k captions in training

The kernels use cosine similarity under `sentence-transformers/all-MiniLM-L6-v2` (revision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`). Its model card lists, among its training pairs, Flickr 30k caption pairs
(317,695) and COCO image captions (828,395). The encoder was therefore trained to place captions of the same Flickr30k
image close together, and the thresholded kernels are partly a learned copy of the same-image pairing rather than a
text similarity independent of the dataset. The spectra describe this encoder on this dataset; they are not evidence
about caption similarity free of that training.

Study 7 (`STUDY7-PREREGISTRATION.md`) uses feature maps without this exposure: TF-IDF fitted without pairing
information, BERT-base with masked-language-model pre-training only, and a text JEPA trained on Wikipedia text only.
