# Reanalysis plan — written before the wave-1 results for k ≥ 5 and before any wave-2 replication analysis

Date/time of writing: 2026-10-23 01:46 (Europe/London). At this point the fit summaries (log-likelihood, BIC, aBIC,
entropy, smallest class, start replication) of the primary model were available for k = 1–5 in Wave 1 and k = 1–4 in
Wave 2; no alignment, replication or similarity analysis had been run and no profile shape of the new primary model had
been inspected. The selection rule below was therefore not written blind to fit statistics, and is reported as such.

## Why a reanalysis
1. The registered convergence criterion (EM log-likelihood change < 1e-6) was not implemented: the previous code used
   the scikit-learn default tolerance (1e-3 on the mean per-case log-likelihood, about 28 log-likelihood units at
   n = 27,915). Runs stopped after about 8 iterations; replication counts computed on unconverged runs are invalid.
2. With class-specific variances, the Gaussian mixture likelihood is unbounded. In these data 16.6% of respondents give
   an identical response to all five trust/satisfaction items, 14.0% to all seven negative-emotion items and 11.8% to
   all seven positive-emotion items; components collapse onto these mass points.

## Primary measurement model
Seven registered indicators. Six composites (use intensity, perceived capability, trust/satisfaction,
ethical-regulatory awareness, positive emotion, negative emotion; within-wave z-scores) are class-conditionally
independent Gaussians with class-specific means and class-invariant variances. Limitation awareness (single
five-category item Q22e) is a categorical indicator with class-specific response probabilities.

## Estimation
EM; two-stage random starts (1,000 initial-stage runs of 50 iterations; the best 200 iterated to convergence,
relative log-likelihood change < 1e-8); k = 1–8.

## Design
Derivation in Wave 1 (2023–2024); replication in Wave 2 (2024–2025), with an independent estimation in Wave 2 using
the same protocol, followed by the multi-group similarity sequence of Morin et al. (2016): configural, structural
(means and response probabilities equal), dispersion (variances equal), distributional (class proportions equal).

## Selection rule (operationalising the registered joint criteria and the registered parsimony rule)
A value k is retained if, in Wave 1:
 (a, b) the BIC and the sample-size-adjusted BIC curves show a slope reduction at k, defined as: the decrease from
        k to k + 1 classes is less than half the decrease from k − 1 to k (for both criteria);
 (c) entropy ≥ .70;
 (d) smallest class ≥ 5% (modal assignment);
 (e) the best log-likelihood is reproduced within 10 units by at least 50 of the 200 final-stage optimisations;
and, in Wave 2 (replication):
 (r1) the independent Wave-2 solution with the same k contains, for every Wave-1 profile, a Hungarian-aligned profile
      with cosine similarity ≥ .90 (the amended H5 threshold; RMSD reported);
 (r2) structural similarity is supported (at least two of BIC, CAIC and aBIC lower than for the configural model);
 (r3) case-level agreement in Wave 2 between classification with Wave-1 parameters and with Wave-2 parameters,
      ARI ≥ .60 (the registered threshold);
 (r4) criteria (c)–(e) also hold in Wave 2.
(f) Interpretability is judged last. As registered, if several k satisfy all criteria the smallest is chosen.
If no k satisfies all criteria, this is reported, and the k satisfying the largest number of criteria is described
as the best-supported but not fully replicated solution.

## Downstream
If distributional similarity is supported for the selected k, the profiles are estimated on the pooled data for the
auxiliary analyses; otherwise wave-specific models are used. Distal outcomes: BCH-adjusted means with country-cluster-
robust standard errors, in each wave and pooled. Covariates: ML three-step multinomial logit, country-cluster-robust.
Sensitivity: the registered estimator run as registered (class-specific variances, tol 1e-6, 200 starts, k = 2–7,
pooled); ethics subscales; missingness thresholds 20/50/70%; Europe-only; per-region replication; Wave 2 without
multi-tool users.

---
## Erratum and notes (added 23 October 2026, after the analyses; the text above is unchanged)
1. The heading "written before the wave-1 results for k ≥ 5" is inaccurate. The paragraph below it is correct: fit
   summaries for k = 1–5 in Wave 1 and k = 1–4 in Wave 2 had been seen when the rule was written.
2. The cosine threshold of .90 is described above as "the amended H5 threshold". It was not part of the OSF
   registration; it was introduced in an earlier, unpublished version of this analysis. The registered metric was a
   Pearson correlation of profile means > .70.
3. No value of k met all criteria. Under the fallback rule, k = 2, 3 and 4 each failed two criteria (k = 2: entropy in
   both waves; k = 3 and 4: the quantified slope criterion). The tie was broken after the results were known by giving
   the registered entropy threshold precedence over the quantified slope criterion, and then by the registered
   parsimony rule (k = 3). This is reported in the manuscript.
4. Holm corrections were applied as registered (across profile contrasts for each covariate; across the four
   country-level models), and pairwise outcome contrasts were corrected by the Benjamini–Hochberg procedure.
