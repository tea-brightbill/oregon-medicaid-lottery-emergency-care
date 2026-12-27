# Counting limits and the repeat-minus-first comparison

**Post-review sensitivity analysis · v1.0**  
The original primary comparison is the offer effect on visits two through five. Comparing repeat and first contributions is secondary. This analysis was planned after the reviewer identified sensitivity to the counting limit and supplied four adjusted comparisons.

[Plan](../docs/SupplementPlan.md) · [Local record](../evidence/supplement_lock.json) · [Methods](../docs/Methods.md) · [Report](../report/Study.html#p12)

![Changes in the repeat-minus-first gap across counting limits](../figures/06_counting_limits.png)

## All twelve gaps per 1,000 adults

The pointwise column concerns one comparison at a time. The right column controls the twelve-comparison family using Bonferroni. SEs use the complete household-clustered covariance.

| Cap | Specification | Gap | SE | Pointwise 95% | Simultaneous 95% |
|---:|---|---:|---:|---:|---:|
| 2 | Common adjusted | −3.24 | 4.82 | −12.69 to +6.21 | −17.06 to +10.58 |
| 2 | Design only | −3.77 | 4.85 | −13.28 to +5.73 | −17.67 to +10.12 |
| 2 | Person shares | −3.82 | 4.86 | −13.34 to +5.69 | −17.74 to +10.09 |
| 3 | Common adjusted | +7.05 | 6.69 | −6.07 to +20.16 | −12.13 to +26.22 |
| 3 | Design only | +6.20 | 6.99 | −7.50 to +19.90 | −13.83 to +26.23 |
| 3 | Person shares | +6.06 | 7.02 | −7.70 to +19.82 | −14.06 to +26.17 |
| 4 | Common adjusted | +14.38 | 8.83 | −2.93 to +31.70 | −10.93 to +39.69 |
| 4 | Design only | +13.09 | 9.58 | −5.69 to +31.87 | −14.36 to +40.54 |
| 4 | Person shares | +12.90 | 9.63 | −5.97 to +31.78 | −14.70 to +40.50 |
| 5 | Common adjusted | +22.48 | 10.78 | +1.35 to +43.62 | −8.42 to +53.38 |
| 5 | Design only | +20.71 | 11.94 | −2.69 to +44.11 | −13.50 to +54.92 |
| 5 | Person shares | +20.54 | 12.01 | −3.00 to +44.09 | −13.88 to +54.96 |

## Reading the comparisons

At two, the second visit alone is compared with the first. At three, the second and third are compared with the first. The adult sample, design and controls do not change. Adding each new threshold changes the estimand. Differences between caps are not independent studies.

All twelve cumulative repeat effects had positive pointwise intervals. The increase is a population-level count contribution, not evidence about the probability of returning among existing ED users. The adjusted gap at five was the sole gap excluding zero pointwise. Each simultaneous gap interval included zero. These data do not establish that one contribution consistently dominates the other. Neither equal effects nor an absence of repeat use follows from this uncertainty.

## Aggregate evidence and reproducibility

- [48 rows of point estimates, SEs and intervals](results/cap_effects.csv). One row for each model, cap and component. Only gap rows have a family size, simultaneous critical value and simultaneous limits. Empty fields elsewhere are deliberate. First contributions repeat by construction. All estimates and SEs are in units per 1,000 adults.
- [12 sets of variance terms](results/covariance_terms.csv). The first-repeat covariance is retained. All variance components are in squared units per 1,000. The final column is the offer effect on reaching that threshold.
- [12 reviewer comparisons](results/reference_comparison.csv). All four adjusted gaps and eight pointwise limits matched the prior references within 0.005 per 1,000. Small signed differences reflect two-decimal rounding. Neither input program estimates coefficients from those reference values.
- [Independent R checks](results/R_checks.csv). R adds marginal variances and pairwise cross-terms recursively from the original household covariance. It reads Python output only after creating its own estimates and intervals. All 408 numeric checks passed. Python's standard-library verifier provides a third reconstruction.

See [reproduction instructions](../docs/Reproduce.md) for the aggregate-only workflow and the distinct requirements of original participant-level replication. No enrollment adjustment, new observations, treatment models or patient-level inference enter the supplement.
