# Reading the numerical archive

For the separately locked counting-limit investigation, see the [supplementary results and field definitions](../supplement/README.md), [mathematics](Methods.md) and [supplementary plan](SupplementPlan.md). The following dictionary describes the original 13 results files. None was changed for v1.0.

All effects use selected minus unselected. For offer estimates, multiply estimates, standard errors and endpoints by 1,000 for visits or adults per 1,000 study adults. Use 100 for percentage points on binary outcomes. Coverage estimates scaled by 1,000 have a complier interpretation under the stated instrumental-variable assumptions. No row describes any identified person.

## Files

| File | Contents |
|---|---|
| [cohort](../results/cohort.csv) | Key counts, denominators, enrollment-list coverage and censoring audit. |
| [observed](../results/observed.csv) | Raw totals and means by offer. Differences between raw means omit the design control. |
| [balance](../results/balance.csv) and [joint test](../results/balance_joint.csv) | Arm means and size-controlled differences. The inclusion check uses the full list. The joint test covers the six ED-sample measures. |
| [weights](../results/weights.csv) | Person shares and size-only regression weights. The two multiple-entry strata are combined for display only. |
| [first stages](../results/first_stages.csv) | Effect on Medicaid, clustered uncertainty, squared t statistic and fitted dimensions. |
| [effects](../results/effects.csv) | All 73 reported combinations of specification, estimand and outcome. A zero in the p column indicates numerical underflow at extreme test statistics. Use the interval. |
| [joint covariance](../results/joint_covariance.csv) | Three complete 7 by 7 matrices for the reduced forms and enrollment. Values are unscaled, in squared or cross-product units per adult. |
| [coarsening](../results/coarsening.csv) | Extremes of the adjusted repeat point estimate from recoding the 24 suppressed follow-up counts, conditional on baseline coding. |
| [replication models](../results/replication_models.csv) | Original-style prior outcome adjustments with public count restrictions. FS denotes first stage. |
| [comparison](../results/comparison.csv) | Thirteen reference estimates and eight corresponding standard errors. Differences are public-use reanalysis minus printed reference. |
| [observed pairs](../results/observed_pairs.csv) | Diagnostic based on visible counts in both periods. This is not the main cohort. |
| [R checks](../results/R_checks.csv) | Maximum absolute discrepancies and tolerances by check. |

## Joint numerical reconstruction

The three specifications are adjusted, design and person_share. The first uses listed-size indicators plus prior use controls. Design uses listed size alone. Person_share fits separate offer effects within each listed size and averages using the observed person distribution. We do not estimate a separate IV model for the latter sensitivity. The ITT row D is the offer effect on any Medicaid. IV rows describe coverage under additional assumptions.

The primitive vector b consists of D, ge1 through ge5 and released. Each ge term is the effect on reaching that threshold. The field released always represents visits limited to 22, including treating suppressed upper-bin records as reaching 22. It is not the unrestricted count. The larger-cap result requires that extra assumption. There is no direct measurement of hidden individual counts.

For a chosen weight vector w, the ITT estimate is w'b with variance w'Vw. The first visit is ge1. R sums ge2 through ge5. T sums all five. R_minus_A subtracts ge1 from R. The cap-three measures stop at ge3. Repeat_released subtracts ge1 from released. Above5_released subtracts T from released. Letter case follows the CSV keys.

The coverage ratio for an outcome is w'b divided by b_D. Its gradient is (w minus the ratio times the D basis vector) divided by b_D. Apply that gradient on both sides of V. The resulting variance includes covariance with the first stage and matches the structural-residual calculation. Standard errors come from household scores. Default intervals use the 97.5th percentile of a t distribution with 22,187 degrees of freedom. Threshold rows use the 99.5th percentile for simultaneous coverage. The first-visit row A and ge1 therefore have different intervals but identical estimates.

## Source crosswalk

The three Stata files use person_id as their join key. The descriptive list provides household_id, treatment, numhh_list, birthyear_list, female_list, english_list and first_day_list. The ED table provides sample_ed, any_visit_ed, any_visit_pre_ed, num_visit_cens_ed and num_visit_pre_cens_ed. Enrollment is ohp_all_ever_firstn_30sep2009 from the state programs table. Variables are described in the original codebooks. No keys are exported. The state program data include enrollment via other routes, including coverage in the unselected arm.
