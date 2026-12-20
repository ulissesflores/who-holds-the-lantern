# 0014. Cross-platform re-derivation reads the Study 2c predictions as the decision rule does

- Status: accepted
- Date: 2026-12-19
- Deciders: Carlos Ulisses Flores

## Context and problem statement

`run_all.py` re-derives the decision files and predictions from the frozen outputs and compares each with its frozen
counterpart: identical bytes, or, for files produced by floating-point linear algebra, equal JSON within a relative
tolerance of 1e-9. Every check passed on the machine used for the seal (Apple silicon, macOS). Before publication the
continuous-integration job was rehearsed on a second machine: x86-64 Linux (Ubuntu 24.04) with OpenBLAS, under Python
3.11 (numpy 2.4.6, scipy 1.17.1) and Python 3.12 (numpy 2.5.5, scipy 1.18.1). Two checks failed there under both
versions. The files regenerated under Python 3.12 are kept in `output/crossplatform/linux-x86_64/` with the environment
that produced them, and `tests/test_provenance.py` (`test_cross_platform_evidence`) asserts every number below.

- **Study 4 decision**, compared byte for byte: four effective ranks differ in the 15th significant digit (largest
  relative difference below 2e-15). Every verdict and flag is identical.
- **Study 2c predictions**, compared within 1e-9: every flag, eigenvalue, gap, `sigma*` and `sigma_c`, and every value
  of the 55 band entries, the 30 band cross-modal pairs and the 7 discriminating cells agree, but 1,999 other values
  differ. 1,728 of them are in cells whose spectral gap is exactly zero (the unstructured worlds at sigma 0.5 and 1);
  there the operator does not determine its top eigenvectors, each library returns its own basis (entries differ by up
  to 6.4), and the precision, `R_pred` and alternative `R` computed from that basis change with it. The other 271 are
  in cells whose smallest gap lies between 3.9e-7 and 5.2e-5, and differ by at most 1.25e-9. The band of section 4 of
  the Study 2c registration requires a gap of at least 0.005. The decision file re-derives byte for byte on both
  machines.

## Considered options

- Keep the comparison and let `python run_all.py` fail on Linux, documenting why.
- Leave the Study 2c predictions out of the continuous-integration run.
- Allow the 1e-9 tolerance for the Study 4 decision, and compare the Study 2c predictions strictly except where the
  eigenvectors are not determined and the registered rule does not read them, counting and printing what differs
  there.

## Decision outcome

Option 3. Option 1 makes the documented single command fail on the most common platform for a reason that does not
touch any verdict. Option 2 hides the difference instead of reporting it.

- The Study 4 decision joins the files compared within 1e-9.
- `compare_study2c_predictions` in `run_all.py` fails on any difference in structure, text or flags, on any non-finite
  value, and on any numeric difference outside 1e-9, except at the places listed by `study2c_unread`: `V_k` and
  precision of a modality outside the band whose gap (either Monte Carlo replicate) is below the band minimum,
  `R_pred` of a cross-modal pair outside the band that involves such a modality, and the alternatives' `R` of a cell
  that is not discriminating when modality A is such a modality. The exemption follows the gap, not the band flag
  alone: an entry outside the band for another reason (a small eigenvalue or a loose precision) is still compared
  strictly. When exempt values differ, the check says how many and how large, and never prints `identical bytes`.
- `tests/test_provenance.py` locks both directions: an exempt value may change and is reported; a band value, an entry
  outside the band with a wide gap, a non-finite value, a flag or an eigenvalue may not.
- The tests read the operator the same way. `tests/test_study2c.py` compares its fresh computation of one world with
  this rule, and checks the eigenvector of the toy channel up to a common sign: its four entries have equal magnitude,
  and which one a build treats as the largest decides the sign.

## Consequences

- `python run_all.py` passes on both machines and prints, line by line, which files matched byte for byte and which
  matched under a tolerance or under this rule.
- No verdict of the registered rule and no number of the article depends on an exempt value: the rule reads
  eigenvectors and precision only from band entries, `R_pred` only from band pairs and the alternatives only in
  discriminating cells, and every band entry has a gap of at least 0.005. The decision file does report descriptive
  medians measured at training time against the frozen eigenvectors of every cell (`R_fit` where modality A is outside
  the band, and `R_fit_B`). Where the gap is zero those medians depend on the basis the sealing machine returned and
  are not properties of the operator; no verdict reads them.
- The frozen predictions stay the registered ones: their SHA-256 is recorded in the registration and the registered run
  refuses a different file. A regenerated file is only compared, never used.
- The rule was chosen after the Linux run was seen. What it relaxes is limited to values no verdict reads, in cells
  where the eigenvectors are not determined, and the measurement that motivated it is published with it.

## More information

`run_all.py`, `output/crossplatform/linux-x86_64/`, `REPRODUCIBILITY.md` ("What cannot be re-run bit for bit"),
`data/STUDY2C-PREREGISTRATION.md` (section 4, the band), ADR 0004 (Study 2 grid on local CPU in float64), ADR 0012
(verification-first CI).
