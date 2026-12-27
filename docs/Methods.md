# Mathematical methods and estimands

## Target and design

The original [protocol](Protocol.md) and [post-review plan](SupplementPlan.md) have separate locks. Adults in the original ED study are the units. Let $Z_h$ be selection of household $h$ for an opportunity to apply and $D_i$ any Medicaid enrollment in the common window. Let $B_{ij}$ indicate that adult $i$ reached at least $j$ recorded ED visits. All outcomes include the zero-use group. An adult with a first visit and several more can contribute to both terms.

For a visit cap $K$, define

$$A_i=B_{i1},\qquad R_{iK}=\sum_{j=2}^K B_{ij},\qquad T_{iK}=A_i+R_{iK},\qquad G_{iK}=R_{iK}-A_i.$$

$T_{iK}$ is the lesser of the count and $K$. The original primary endpoint is $R_{i5}$. The secondary gap compares changes in aggregate contributions. Changing $K$ changes the endpoint. The change in the gap when $K$ rises by one is the effect on reaching that next threshold. A shift in the distribution of counts need not imply a change in the probability of returning conditional on use. Such conditioning would select on a post-assignment outcome.

## Three fixed offer contrasts

- **Common adjustment** uses linear regression on the offer with a full set of indicators for number listed, prior any use, prior count through five and a prior suppression indicator.
- **Design only** uses the same size indicators without prior-use variables. Each size stratum receives weight proportional to its number of adults times the realized within-stratum variance of the binary offer (using the stratum size as divisor). This is the regression weighting implied by residualizing the offer.
- **Person shares** averages size-specific offer contrasts using the observed fractions of adults. This calculation holds those weights fixed. The two multiple-entry strata are combined only in the released descriptive weights file.

The original number listed matters because any selected person could open access for the household. Under conditional randomization, adequate overlap, consistent exposure and appropriate geographic inclusion, these target offer effects for the study design. Distinguish the default regression weighting from standardizing to the observed list-size distribution. Do not interpret any specification as nationwide policy transport.

## From clustered scores to linear combinations

With design matrix $X$, contrast vector $l$, adult regression weights $a=X(X'X)^{-1}l$ and multivariate residuals $u_i$, define the household vector $s_h=\sum_{i\in h}a_i u_i$. The accepted covariance is

$$V=\frac{H}{H-1}\frac{n-1}{n-p}\sum_h s_h s_h'.$$

There are $H=22{,}188$ clusters, $n=24{,}646$ people and $p$ design columns. The original covariance already contains this correction. Never apply it a second time.

Use the stored seven-vector $b$ ordered as coverage, five reach indicators and the released count through 22. First and repeat weights are $a_1=e_1$ and $r_K=\sum_{j=2}^{K} e_j$, where $e_j$ selects the **threshold** at $j$. Coverage and the count through 22 always have weight zero. Total uses $a_1+r_K$ and gap uses $r_K-a_1$. In units per 1,000 adults,

$$\widehat \theta=1000\,w'b,\qquad SE(\widehat\theta)=1000\sqrt{w'Vw}.$$

The variance of the gap subtracts twice the covariance of the first and cumulative repeat contributions. The total adds it. Summing interval endpoints or treating thresholds as independent gives incorrect uncertainty. The [variance terms](../supplement/results/covariance_terms.csv) are in squared units per 1,000, except for the added threshold effect.

## Three interval conventions

For $H-1=22{,}187$ degrees of freedom the new pointwise intervals use the 0.975 quantile of Student's t. For the twelve supplementary gaps use $1-0.05/(2\times12)$, giving 2.8655576060 standard errors on each side. The family includes four caps times three specifications even though the same people and estimates appear repeatedly. Bonferroni uses the sum of marginal error probabilities, so a cross-model covariance is unnecessary. This is approximate coverage under clustered inference. It cannot adjust for deciding to investigate the pattern after seeing earlier results.

The original five-threshold display instead uses five comparisons. The first-visit contribution has the same coefficient as the first threshold but its new interval is pointwise. The original secondary five-visit gap retains its pointwise interval. Its wider simultaneous interval answers a separate question.

## Coverage, measurement and scope

The article-style fits use each outcome's own pre-period measure. The common decomposition uses the same matrix across outcomes. In the original just-identified 2SLS regressions, dividing the offer coefficient by the enrollment first stage gives a local coverage contrast under conditional independence, relevance, exclusion, monotonicity and consistent treatment versions. Treatment timing and household spillovers complicate those conditions. The [results guide](Results.md) documents covariance propagation for those ratios. No supplementary gap is divided by enrollment.

The original right-tail convention for 24 blank follow-up counts and 12 prior counts is retained. See [sources](Sources.md) and the [measurement stress test](../results/coarsening.csv). The public-use caps, the paper's truncation and deliberate restriction to the first five visits are distinct. No exact hidden frequency can be recovered from these contrasts.
