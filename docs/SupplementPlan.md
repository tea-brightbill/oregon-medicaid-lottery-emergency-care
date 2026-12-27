# Post-review supplementary plan | Cumulative ED visit counts

## Status and motivation

This is one exploratory, post-review investigation. The primary protocol, five-visit outcome, inferential hierarchy, replication targets and results stay fixed. The owner reported that independent scientific and aggregate review accepted the original analysis. The reviewer had already examined variation across caps and supplied adjusted reference values. This plan records decisions before the supplementary calculations here, after exposure to those values. It is a local record, not a prospective registration or independent confirmation.

**Question.** How does the difference between the aggregate contribution of repeat visits and the first visit change when the count stops at the second, third, fourth or fifth visit?

## Fixed inputs and population

Use the original [offer estimates](../results/effects.csv), [joint household covariance](../results/joint_covariance.csv) and [model dimensions](../results/first_stages.csv), with fingerprints recorded in the [supplementary lock](../evidence/supplement_lock.json). All are verified against the accepted [initial manifest](../evidence/initial_manifest.sha256). No data acquisition, new participants, outcome-dependent exclusions, adjustment changes or refitting. The 24,646 adults in 22,188 households, study window, 24 suppressed follow-up counts, right-tail interpretation and all [original restrictions](Protocol.md) remain unchanged.

For each of adjusted, design and person_share, use only the opportunity-to-apply ITT estimates. Respect the original size indicators, the common prior-use controls in the adjusted model, and the observed size-share weights for standardization. A participant with no visits contributes zero. There is no restriction to users. Do not divide by the first stage.

## Estimands and intervals

Let b be the seven original coefficients ordered D, ge1, ..., ge5, released and V their within-specification joint covariance in unscaled adult units. Here gej is the change in probability of at least j visits. Let e_j select gej. For every K in {2, 3, 4, 5} use these weights.

| Quantity | Weight |
|---|---|
| First A | e_1 |
| Cumulative repeat R_K | sum of e_j from j = 2 through K |
| Total T_K | e_1 + R_K weight |
| Gap G_K | R_K weight minus e_1 |

D and released receive zero weight. Compute 1000 w'b and 1000 sqrt(w'Vw), including all off-diagonal terms. No additional finite-sample correction. For all 48 rows, give two-sided pointwise 95% t intervals with 22,187 degrees of freedom (household count minus one). Do not reuse the original simultaneous intervals for individual thresholds. For **all twelve** G_K comparisons also use the two-sided critical value at 1 - 0.05/(2 × 12). The family spans all caps and specifications, including the previously reported secondary gap at five. Bonferroni controls family-wise error conservatively without an independence requirement, subject to the original large-sample clustered approximation. It does not correct for choosing this question after review. No extra comparisons, subgroup searches or selection of a preferred cap.

Raising K changes the counted visits and hence the target. Reaching a threshold is a population outcome. The effect for each next threshold need not be positive. Do not treat the added visits as behavioral responses among identified patients. Report the sign and uncertainty of R_K separately from whether G_K exceeds zero. Interpret no clinical mechanism, welfare or cost effect. Retain K = 5 as primary for R only, regardless of the supplement.

## Known references and verification

[Reviewer values](reviewer_caps.csv) for adjusted gaps are included to two decimals. Keep these separate from the calculations. Compare unrounded estimates and pointwise endpoints to displayed references using half a last-place unit (0.005 per 1,000 plus numerical tolerance). Explain any mismatch without tuning.

Use Python matrix operations and an independent R calculation summing named covariance entries. Compare all row labels, point estimates, standard errors, degrees of freedom, critical values, pointwise limits and the twelve pairs of simultaneous limits. Verify additivity, cap increments, fixed first contribution, agreement with original cap-three and cap-five quantities, positive variance and interval nesting. Use exact checks for integer counts and identifiers, absolute tolerance 1e-10 for critical values and 1e-8 for reported quantities per 1,000. Keep full precision in CSVs. Check the offline reconstruction using the Python standard library. Preserve all outcomes, including negative or inconclusive comparisons.
