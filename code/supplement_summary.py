"""Create the numerical supplement from the product CSVs."""
from pathlib import Path
import csv
base=Path('supplement')
def read(name):
    with (base/'results'/(name+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
items=read('cap_effects')
assert len(items)==48
C={(r['specification'],int(r['cap']),r['component']):r for r in items}
def vv(r,k):return f"{float(r[k]):+.2f}".replace('-','−')
def ci(r,sim=False):
    end='_family95' if sim else '95'
    return vv(r,'lower'+end)+' to '+vv(r,'upper'+end)
lines=['''# Counting limits and the repeat-minus-first comparison

**Post-review sensitivity analysis · v1.0**  
The original primary comparison is the offer effect on visits two through five. Comparing repeat and first contributions is secondary. This analysis was planned after the reviewer identified sensitivity to the counting limit and supplied four adjusted comparisons.

[Plan](../docs/SupplementPlan.md) · [Local record](../evidence/supplement_lock.json) · [Methods](../docs/Methods.md) · [Report](../report/Study.html#p12)

![Changes in the repeat-minus-first gap across counting limits](../figures/06_counting_limits.png)

## All twelve gaps per 1,000 adults

The pointwise column concerns one comparison at a time. The right column controls the twelve-comparison family using Bonferroni. SEs use the complete household-clustered covariance.

| Cap | Specification | Gap | SE | Pointwise 95% | Simultaneous 95% |
|---:|---|---:|---:|---:|---:|''']
for k in [2,3,4,5]:
    for sp,title in [('adjusted','Common adjusted'),('design','Design only'),('person_share','Person shares')]:
        r=C[sp,k,'gap']
        lines.append(f"| {k} | {title} | {vv(r,'estimate')} | {float(r['cluster_se']):.2f} | {ci(r)} | {ci(r,True)} |")
lines.append('''
## Reading the comparisons

At two, the second visit alone is compared with the first. At three, the second and third are compared with the first. The adult sample, design and controls do not change. Adding each new threshold changes the estimand. Differences between caps are not independent studies.

All twelve cumulative repeat effects had positive pointwise intervals. The increase is a population-level count contribution, not evidence about the probability of returning among existing ED users. The adjusted gap at five was the sole gap excluding zero pointwise. Each simultaneous gap interval included zero. These data do not establish that one contribution consistently dominates the other. Neither equal effects nor an absence of repeat use follows from this uncertainty.

## Aggregate evidence and reproducibility

- [48 rows of point estimates, SEs and intervals](results/cap_effects.csv). One row for each model, cap and component. Only gap rows have a family size, simultaneous critical value and simultaneous limits. Empty fields elsewhere are deliberate. First contributions repeat by construction. All estimates and SEs are in units per 1,000 adults.
- [12 sets of variance terms](results/covariance_terms.csv). The first-repeat covariance is retained. All variance components are in squared units per 1,000. The final column is the offer effect on reaching that threshold.
- [12 reviewer comparisons](results/reference_comparison.csv). All four adjusted gaps and eight pointwise limits matched the prior references within 0.005 per 1,000. Small signed differences reflect two-decimal rounding. Neither input program estimates coefficients from those reference values.
- [Independent R checks](results/R_checks.csv). R adds marginal variances and pairwise cross-terms recursively from the original household covariance. It reads Python output only after creating its own estimates and intervals. All 408 numeric checks passed. Python's standard-library verifier provides a third reconstruction.

See [reproduction instructions](../docs/Reproduce.md) for the aggregate-only workflow and the distinct requirements of original participant-level replication. No enrollment adjustment, new observations, treatment models or patient-level inference enter the supplement.''')
(base/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

