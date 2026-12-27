# Medicaid access and repeat emergency department use

**Oregon Health Insurance Experiment · Health economics · Study 10 · v1.0**

How much did emergency department use change after households won the opportunity to apply for Medicaid? Oregon’s 2008 lottery allows us to compare the number of people who used an emergency department (ED) and the number of additional visits beyond their first.

[Scientific report (PDF)](report/Study.pdf) · [Offline HTML](report/Study.html) · [Policy summary](docs/Policy.md) · [Counting limits](supplement/README.md) · [Reproduce](docs/Reproduce.md) · [Verify](docs/Verification.md)

## The main result

Across **24,646 adults in 22,188 households**, lottery selection increased second through fifth visits by an estimated **40.7 per 1,000 adults** (95% interval 16.7 to 64.8). The study covered twelve Portland-area hospitals from March 10, 2008 through September 30, 2009. Adults who never visited stay in the denominator.

| Effect of lottery selection per 1,000 adults | Change | Pointwise 95% interval |
|---|---:|---:|
| Adults with a recorded visit | +18.2 | +6.8 to +29.6 |
| Second through fifth visits, primary | +40.7 | +16.7 to +64.8 |
| Total visits through the fifth | +58.9 | +27.8 to +90.1 |
| Repeat minus first contribution, secondary | +22.5 | +1.3 to +43.6 |

![Adjusted effects of selection on first, repeat and total visits through five](figures/01_components.png)

## Does the repeat contribution exceed the first?

**The answer depends on which visits count.** At a cap of two we compare second visits with first visits. At five we compare up to four repeat visits with one first visit. The population stays fixed, but the quantity being estimated changes.

In an exploratory post-review analysis, the adjusted gap moved from −3.24 to +7.05, +14.38 and +22.48 per 1,000 as the cap rose from two to five. The estimated increase in repeat visits had a positive pointwise interval at every cap in all three specifications. Only the adjusted five-visit gap excluded zero pointwise. **All twelve simultaneous intervals for the gap included zero.** We retain the original five-visit primary outcome and treat the ranking as uncertain.

![All twelve gaps with pointwise and Bonferroni intervals. The latter include zero throughout.](figures/06_counting_limits.png)

[Report pages 12–14](report/Study.html#p12) · [Supplementary plan](docs/SupplementPlan.md) · [All 48 estimates](supplement/results/cap_effects.csv) · [Reviewer comparisons](supplement/results/reference_comparison.csv)

## Why design and measurement matter

- **Household selection.** More people listed meant more chances of selection. The raw mean through five was slightly lower among those selected. Accounting for listed household size reversed the comparison. Uncertainty allows for dependence within households.
- **Coverage.** The opportunity to apply raised any Medicaid enrollment by 24.64 percentage points. Under additional assumptions, the instrumental-variable estimate is 165.2 additional second through fifth visits per 1,000 people induced to enroll (95% interval 68.2 to 262.3). This local interpretation depends on take-up, other offer pathways, spillovers and coverage timing.
- **Censoring.** The release protects high counts. Allowing each of 24 suppressed follow-up counts to contribute zero to four repeat visits gives a point-estimate range of 34.4 to 43.2 per 1,000, conditional on prior coding. [All eight discrepancies with printed benchmarks](docs/Verification.md) concern visit counts. No hidden count is reconstructed.
- **Interpretation.** Someone entering the ED for the first time in the window can also contribute repeat visits. The study does not isolate return behavior among individual users. Historical, geographically restricted data cannot establish medical necessity, costs, welfare or the effect of a current expansion.

## Explore the evidence

| Question | Materials |
|---|---|
| What was specified before estimation? | [Primary protocol](docs/Protocol.md) · [Local lock](evidence/protocol_lock.json) · [Post-review lock](evidence/supplement_lock.json) |
| How were the effects calculated? | [Methods and estimands](docs/Methods.md) · [Results dictionary](docs/Results.md) · [Cohort](results/cohort.csv) |
| Which findings agree with the paper? | [All 21 comparisons](results/comparison.csv) · [Sources and definitions](docs/Sources.md) |
| Can the arithmetic be reconstructed? | [Effects](results/effects.csv) · [Joint covariance](results/joint_covariance.csv) · [Input fingerprints](evidence/sources.json) · [Manifest](MANIFEST.sha256) |

Run `python -B verify.py` from an untouched checkout with standard Python 3.12 or later. This checks the files and recomputes contrasts and intervals from published aggregates. Independent R code can rerun the entire supplement from these aggregates. Reproducing the original participant-level estimates requires a separately authorized NBER download. Open the HTML file locally to use the navigation and expandable figure tables.

## Credit and responsibility

Finkelstein, Amy. *Oregon Health Insurance Experiment Public Use Data*, 2013. [National Bureau of Economic Research](https://doi.org/10.60592/rx0z-sp89). Published targets come from [Taubman et al., Science (2014)](https://doi.org/10.1126/science.1246183) and its supplement. See [attribution and conditions](NOTICE.md).

The portfolio owner directed the research and retains responsibility for interpretation and release. Codex assisted with design, computation, documentation and verification. ChatGPT assisted with planning and a separate scientific and aggregate review of the initial results. That review did not independently refit participant-level models. No external peer review or clinical endorsement is claimed.
