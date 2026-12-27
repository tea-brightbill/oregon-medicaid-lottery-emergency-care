# Computational verification | v1.0

## Release checks

The initial archive and its manifest were verified before the supplement. The [preserved initial manifest](../evidence/initial_manifest.sha256) identifies the original 44 non-manifest files. The original protocol, reference values, source evidence, protocol lock, all 13 analytical CSVs, original estimators, all five original figures and the other protected artifacts remain byte-identical. The verifier checks 33 unchanged non-manifest files, with separate hashes for the old manifest and [supplementary record](../evidence/supplement_lock.json).

- Python used matrix products. R independently accumulated threshold variances, cross-covariances and the first-visit covariance. All 408 values matched within the locked tolerances. The maximum absolute discrepancy was 5.69 × 10^-14 or less. The largest difference for a critical value was 1.34 × 10^-15 or less. Degrees of freedom and family sizes matched exactly.
- All four reviewer estimates and eight pointwise endpoints agreed to two decimals. Numerical discrepancies from rounding are retained in the [comparison file](../supplement/results/reference_comparison.csv).
- [The offline verifier](../verify.py) reconstructs the original and supplementary arithmetic, including all 48 new rows and 12 simultaneous intervals. It checks stored R diagnostics without executing R. [Rerun instructions](Reproduce.md) distinguish these checks from actual aggregate recomputation or participant-level refitting.
- The final 15-page PDF matched 441 HTML body text and table elements. All six embedded figures matched the PNG pixels. The printed supplementary tables match the CSV at two decimals. All 30 HTML links point to valid anchors. Offline Chrome at 1,366 and 390 pixels exercised keyboard entry, all six figure tables, navigation and page width. The displayed 12-row gap table was checked against the supplementary figure's expandable table. Poppler page renderings were inspected visually.

## The eight original discrepancies

All 21 printed targets and observed values remain in [comparison.csv](../results/comparison.csv). Thirteen values agree to the displayed precision. The eight differences below use public-use reanalysis minus publication, in visits per adult. The restriction of counts and treatment of prior censoring complicate exact comparison. No discrepancy was removed or tuned away.

| Benchmark | Field | Printed | Reanalysis | Difference |
|---|---|---:|---:|---:|
| S6 · pre count control | estimate | 0.815 | 0.809654 | -0.005346 |
| S6 · pre count diff | estimate | 0.002 | 0.001168 | -0.000832 |
| S6 · pre count diff | se | 0.027 | 0.025418 | -0.001582 |
| Table 2 · count control | estimate | 1.022 | 1.015779 | -0.006221 |
| S16 · count itt | estimate | 0.101 | 0.102797 | +0.001797 |
| S16 · count itt | se | 0.029 | 0.026903 | -0.002097 |
| Table 2 · count iv | estimate | 0.408 | 0.417080 | +0.009080 |
| Table 2 · count iv | se | 0.116 | 0.108543 | -0.007457 |

## Original verification record

The retained checks below refer to the initial release, including its 12-page report. The v1.0 checks above apply to the integrated final editions. No participant-level analysis was rerun for this release.

### Initial checks

| Check | Evidence |
|---|---|
| Source | NBER site, owner-authorized browser session, HTTPS, ZIP integrity, source hashes, supplementary methods, Stata field labels, codebooks and author scripts. The hash identifies the retrieved version. No independent publisher signature is claimed. |
| Before estimation | The dated local protocol and source hashes were recorded after pooled feasibility checks and before new treatment contrasts. The published article was already known. |
| Linkage | Each file had a unique person key. Both 74,922-row lists matched, as did all 24,646 ED rows. No rows lost. All included households had consistent assignment. |
| Python | Seven joint offer coefficients and 49 covariance entries per specification. Direct structural IV estimates and covariance agree with ratios computed from the reduced forms. |
| Independent R | Separate Stata reads and key matching, QR residualization, direct outcome construction, household score sums, IV residuals, paired-count diagnostic, coding extrema, arm totals and balance. The 435 comparisons in [R_checks.csv](../results/R_checks.csv) had maximum absolute error 1.641 × 10^-10 for the balance test. Count checks matched exactly. |
| Aggregate audit | [verify.py](../verify.py) recomputes 73 estimates, standard errors and endpoints using the primitive offer coefficients and their joint covariance. The t approximation uses a large-df expansion to third order. Numeric tolerance is 1e-9 for rounded floating-point checks. |
| Report | Body text and tables agreed across 12 pages, including 253 text and table elements. All five embedded images matched the source PNG pixels. The HTML contains 24 internal navigation links. |
| Presentation | Poppler-rendered pages were inspected. Offline Chrome at 1366 and 390 pixels displayed all five graphics and expanded data tables, navigated to the findings and back, and required no network request. |
| Clean rerun | A working copy without results, figures or reports regenerated 13 CSVs, 5 PNGs and both report editions byte for byte using the same reference environments. This is local deterministic reproduction. |

### Interpretation and review

1. **Count censoring.** The study's authors warn that count outcomes differ in the public files. A documented right-tail bin supports a bounded primary analysis. Twenty-four follow-up values and twelve prior values were not numeric. The analysis does not assume those are observed counts of exactly 22 or 17. It treats them as reaching the corresponding cap for the larger-cap comparisons. This stronger assumption and the baseline ambiguity remain limitations. A follow-up recoding stress test is in [coarsening.csv](../results/coarsening.csv).
2. **Which comparison is primary.** The offer effect on visits two through five is primary. The difference between that effect and the first-visit contribution is secondary. Two alternative intervals for the difference include zero. The coverage comparison requires additional assumptions.
3. **Comparison to the literature.** Printed values mix distinct controls. Thirteen of 21 values match at the article's display precision. The remaining eight are count-based. Original protected tallies and unavailable controls prevent exact replication of every original table or balance test.
4. **Scope of independence.** The R implementation uses different computational steps on the same original files with the same scientific definitions. The standard-library verifier checks algebra using stored coefficients and covariance. It cannot independently validate the source values, causal assumptions, data collection or transportability. Human scientific review of this package remains separate.

### Original amendments and operational corrections

No changes were made to the locked estimands or protocol after model results were computed. During packaging, sizes two and three were combined in the descriptive weights export to avoid disclosing small offer-arm counts. The estimators retain three categories. Additional independent checks were added for balance and arm totals. No model or cohort was chosen to reproduce published values. The official source transfer needed an authenticated HTTPS request. Unconfirmed browser downloads were not used.

[Protocol](Protocol.md) · [Source evidence](../evidence/sources.json) · [Reproduction](Reproduce.md) · [Review estimates](../results/effects.csv)
