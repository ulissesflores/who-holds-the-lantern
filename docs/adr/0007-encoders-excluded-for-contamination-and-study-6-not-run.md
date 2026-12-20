# 0007. Encoders exposed to the dataset's pairing are excluded; Study 6 was not run

- Status: accepted
- Date: 2026-12-17
- Deciders: Carlos Ulisses Flores

## Context and problem statement

Study 3 builds its kernels with the sentence encoder all-MiniLM-L6-v2. Its model card lists Flickr 30k caption pairs (317,695) and COCO image captions (828,395) among its training pairs, so the encoder was trained to place captions of the same Flickr30k image close together, and its thresholded kernels are partly a learned copy of the same-image pairing. A draft design of a further real-data study (called Study 6 in the trail) would have used that encoder and a frozen image encoder.

## Considered options

- Use the sentence encoder for the real-data study.
- Use feature maps without that exposure and say so.
- Drop real data altogether.

## Decision outcome

Option 2. `data/STUDY3-NOTES.md` (Note 2) records the exposure and states that the Study 3 spectra describe that encoder on that dataset and are not evidence about caption similarity free of that training. Study 7 uses TF-IDF fitted without pairing information, BERT-base with masked-language-model pre-training only, and a text JEPA trained on Wikipedia text only. Study 6 was revised before registration (the reasons are recorded in the research trail), replaced by Study 7, and never run; no number in this repository comes from it.

## Consequences

Good: the real-data census does not rest on an encoder that has seen the pairing. Bad: the Study 3 results remain with the exposed encoder, and the study numbering skips 6; the draft design is only in the research trail, not in a file of this repository.

## More information

`data/STUDY3-NOTES.md` (Note 2), `data/STUDY7-PREREGISTRATION.md` (section 2), `output/study3/results.json`, `output/study7/results.json`, `docs/research-trail/`.
