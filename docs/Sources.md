# Sources and measurement decisions

## Primary material

1. Finkelstein, Amy. *Oregon Health Insurance Experiment Public Use Data*, 2013. National Bureau of Economic Research. Public-use data and replication programs. [Dataset DOI](https://doi.org/10.60592/rx0z-sp89) and [access conditions](https://www.nber.org/research/data/oregon-health-insurance-experiment-data). The landing page identifies the official distribution. Obtain an authorized copy separately. Noncommercial work only. Observe the restrictions on identification and contact, applicable laws and bibliographic attribution. No rights to the input or third-party code are conveyed here.
2. Oregon Health Insurance Experiment. *Evidence from Emergency Department Data*. [Analysis plan archived March 6, 2013](https://www.nber.org/sites/default/files/2020-02/analysis-plan-emegency-department-2013-03-06.pdf), especially pp. 5–6. Dates refer to the historical study. The analysis here is retrospective.
3. Taubman SL, Allen HL, Wright BJ, Baicker K, Finkelstein AN. Medicaid increases emergency-department use. Evidence from Oregon’s Health Insurance Experiment. *Science*. 2014, 343(6168), 263–268. [Article DOI](https://doi.org/10.1126/science.1246183) and [bibliographic record](https://pubmed.ncbi.nlm.nih.gov/24385603/). Table 2 gives the all-visit estimates. Figures in this portfolio are independently drawn.
4. Taubman et al. [Supplementary materials](https://economics.mit.edu/sites/default/files/2022-12/OHIE_Science_2014_Supplemental%20Appendix.pdf). See pp. 2–5, public-use discussion on p. 11 and Tables S1, S2, S6, S7, S8, S15 and S16. The table labels matter because different regressions can have different first stages.

## Cohort and time

In 2008 Oregon drew individuals from a waiting list. Selection opened an application opportunity to household members. Listing more people changed the chance of selection. Enrolling then required further steps. The design calls for adjustment for the original number listed and inference clustered by household. A simple insured-versus-uninsured comparison would mix the effect of coverage with differences in need and enrollment behavior.

The published ED analysis starts with the restricted Oregon lottery study population of 74,922 people. Of these, 24,646 lived in the qualifying Portland-area ZIP codes at sign-up. The authors used statewide hospital discharge information to identify ZIP codes relying heavily on the twelve covered hospitals. Geographic restriction reduces missed visits but cannot eliminate differential capture, migration, or record-linkage errors. The estimand concerns recorded encounters. Care elsewhere may be absent. A zero describes this system's records.

Pre-period ED use covers January 1, 2007 through March 9, 2008. The main common ED window runs from March 10, 2008 through September 30, 2009. Draws and enrollment occurred over time. An offer effect thus includes months before some households could use the opportunity. The any-Medicaid indicator is a coarse representation of heterogeneous coverage spells. Appendix narrative on p. 5 mentions July 30, 2009, while Table S7 and the analysis plan specify September 30. The state-program codebook entry 6, variable label and ed_prepare_data.do all support September 30. Entry 6's headline nonmissing count is inconsistent with its own detailed tabulation. All 74,922 entries are populated on direct inspection.

## Count restrictions

The authors describe truncation of study counts at twice the 99th percentile among positive observations. Table S8 lists 44 as the study cutpoint for all visits. Separate privacy controls further top-code some public-use counts. The largest numeric public value is 22. See the [protocol](Protocol.md) for the conservative measurement decisions. Neither mechanism is equivalent to deliberately restricting the research outcome to the first five recorded visits. A bounded outcome trades scope for less dependence on sparse large values. It says nothing about the composition of visits beyond the cap.

## Interpretation of published numbers

The comparison table uses fractions instead of percentage points for binary variables. Table S7 adjusts for listed size. Table S2 includes prior use for the overall ED outcome and prints a first stage at slightly different precision and adjustment. S16 supplies more decimal places for the linear any-use result. The any-use and count paper specifications use their own prior outcomes. Subtracting their published coefficients cannot replace a common-design component analysis. Table S8 reports a conditional mean for people with visits. Table 2's unconditional count includes everyone.

