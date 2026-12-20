# 0001. The argument's spine is Li's corollary; this repository adds the cross-modal formula and boundary simulations

- Status: accepted
- Date: 2026-12-17
- Deciders: Carlos Ulisses Flores

## Context and problem statement

Balestriero and LeCun (arXiv:2610.39302) prove that, for the positive-pair distribution pi, a whitened JEPA objective has a minimiser fixed by the top eigenspace of a kernel built from pi, and read this as convergence of representations across modalities. Li (arXiv:2611.16182) observed that when positive pairs are two observations of the same state, the pair kernel over states is the identity, so the theorem does not single out any minimiser for k below the number of states minus one. Li's Theorem 1 then locates the whitened minimiser in the top eigenspace of T_s = AA*, with (A phi)(x) = E[phi(Z) | X = x], an operator on functions of the observation, and, as the Study 2c registration puts it, the non-zero spectrum of T_s equals that of the confusion operator C(z, z') = sum_x P(x | z) P(z' | x). The pre-registration of 2026-12-15 already cites Li for thesis (a); the question is which result carries the argument of the article and what the repository claims as its own.

## Considered options

- Present the argument as new: a critique of the theorem built from the simulations.
- Present Li's result as the spine, credit it, and claim only what this repository adds.
- Do not build on Li; report only the simulations of Study 2.

## Decision outcome

Option 2. The spine of the argument is Li's Theorem 1 and its corollary (the whitened minimiser is the top eigenspace of T_s = AA*). It is credited to Li in the registrations, the citation file and the findings. What this repository adds, and tests, is: (i) the cross-modal formula R(V_k(C_A), V_k(C_B)), the Procrustes disagreement between the top-k eigenspaces of the confusion operators of two modalities, which predicts how far two encoders of different modalities can disagree; (ii) boundary simulations that test where the account holds and where it does not (Studies 2, 2b and 2c); (iii) the census of the same operator on real caption data (Study 7).

## Consequences

Good: no claim of priority over Li; each study is tied to a stated consequence of Li's theorem. Bad: the findings depend on the reading of Li's theorem; a different reading changes what the studies test, and Li's text is a preprint. The simulations are of one encoder family on synthetic worlds and do not by themselves show anything about real modalities. Study 7 covers three frozen text encoders on one dataset.

## More information

Frozen files that record this: `data/PREREGISTRATION.md` (thesis, bridge (a)), `data/STUDY2C-PREREGISTRATION.md` section 1 and 2, `data/STUDY7-PREREGISTRATION.md` section 1. Reference: `CITATION.cff`. Results: `docs/findings.md`.
