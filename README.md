# Statistical-reporting audit of Sharpe et al., Applied Cognitive Psychology 2023

**Author:** lordmaster (mithril-logic)

## Summary

Sharpe et al., "Cognition and lifeguard detection performance," *Applied Cognitive Psychology*, 2023, [10.1002/acp.4139](https://doi.org/10.1002/acp.4139), contains four clear inconsistencies between reported statistics: a correlation marked as significant, a Cohen's *d* value, a partial η² value, and the degrees of freedom of four interaction tests. None is explained by rounding of the printed values.

This audit presents these findings as reporting inconsistencies and concerns. Typographical errors, calculation slips, alternative conventions, or a mixture of adjusted and unadjusted analyses could explain them. The findings do not establish how the underlying data were produced, and no intent is attributed to anyone. The same audit also examines two related 2025 papers as secondary items: an article in *Europe's Journal of Psychology* ([10.5964/ejop.15577](https://doi.org/10.5964/ejop.15577)) and a *Safety Science* article ([10.1016/j.ssci.2025.106957](https://doi.org/10.1016/j.ssci.2025.106957)).

Most ACP statistics checked agree. Of 25 tests (7 correlations, 5 regression t-tests, 2 regression F-tests, and 11 Experiment 2 F-tests), 24 reported p-values are compatible with the reported statistics allowing for rounding. Ten of the 11 Experiment 2 partial η² values agree with their F and degrees of freedom. Experiment 1 and Experiment 2 participant counts are internally consistent.

## ACP 2023 findings

ACP page numbers are the printed pages, which match the PDF pages of the bundled University of Chichester copy of the typeset article.

### 1. Experience–reasoning correlation reported as significant (p. 6, §4)

The correlation between lifeguard experience and reasoning ability is reported as *r* = .133, *p* < .05. For *n* = 111 (df = 109), a Pearson correlation test gives:

| Calculation | p-value |
|---|---:|
| Two-tailed | .16405 |
| Two-tailed, allowing for rounding of *r* | .16246–.16566 |
| One-tailed | .08203 |

The two-tailed critical value at α = .05 is *r* = .1865; with *r* = .133, a two-tailed test would require *n* = 218 to reach .05. In the same paragraph, detection versus reasoning is also *r* = .133 and is correctly reported as *p* > .05.

A one-tailed test does not reconcile this result, and a correction for multiple comparisons would only increase the p-value. A typographical error in *r* or in the inequality for *p* is a possible explanation. The effect of a different test or a different effective sample size cannot be assessed without the data; the ACP data are available on request (p. 12). This is a secondary result of Experiment 1.

### 2. Cohen's d for high versus low working-memory groups (p. 9, §8.1)

The high working-memory capacity (WMC) group has *M* = 15.21, *SD* = 1.76; the low WMC group has *M* = 10.143, *SD* = 1.43. There are 14 participants in each group. The reported effect size is *d* = 1.418.

| Calculation | Value |
|---|---:|
| Reported *d* | 1.418 |
| Pooled-SD Cohen's *d* from means and SDs | 3.15994 (rounding range 3.14675–3.17321) |
| Conventional conversion from ANCOVA F(1,25) = 56.278: 2√(F/28) | 2.83544 |
| Half of the F-based conversion: √(F/28) | 1.41772 |

The reported value matches, to rounding, half of the conventional F-based conversion. It is not half of the value calculated from the raw means and SDs. Another between-group effect size, for the 16-bather condition, agrees: reported *d* = .339, calculated .33904.

Covariate adjustment can explain a difference between an adjusted effect size and one based on raw descriptive statistics. It does not, by itself, explain why the reported value is half the conventional conversion from the adjusted F. The most natural innocent explanation is the omission of the factor of 2, or another calculation or transcription slip. Under every calculation above, the difference remains large and in the same direction.

### 3. Partial η² for the covariate × time interaction (p. 10, §8.3)

The paper reports F(10,250) = 1.666, *p* > .05, partial η² = .031. The standard conversion gives:

partial η² = F × df1 / (F × df1 + df2) = 1.666 × 10 / (1.666 × 10 + 250) = .062477.

Half of that value is .031238. The calculated p-value is .08915, consistent with nonsignificance. A sphericity correction multiplies both degrees of freedom by the same factor and leaves partial η² unchanged. A typographical error or a calculation slip remains possible. The discrepancy affects the reported size of the effect, not its nonsignificance.

### 4. Degrees of freedom and covariate adjustment (p. 10, §8.2)

Experiment 2 has 28 participants in two groups. The paper states that experience was treated as a covariate for all analyses (p. 9, §7.4). With two groups and one covariate, the expected residual degrees of freedom are 28 − 3 = 25 per numerator degree of freedom. Seven of the 11 Experiment 2 tests follow this pattern. The four interactions below instead use 28 − 2 = 26, the residual degrees of freedom expected without the covariate.

| Interaction | Reported test | Df expected with covariate | Reported partial η² | Partial η² if the same F is used with adjusted df |
|---|---|---:|---:|---:|
| WMC × time | F(10,260) = 3.806 | F(10,250) | .128 | .13213 |
| WMC × bather | F(2,52) = 26.774 | F(2,50) | .507 | .51713 |
| time × bather | F(20,520) = 5.516 | F(20,500) | .175 | .18076 |
| three-way | F(20,520) = 2.390 | F(20,500) | .084 | .08726 |

Each reported partial η² agrees with its printed degrees of freedom. These are integer ratios, so a fractional sphericity correction is not a natural explanation. The four results may come from a separate unadjusted ANOVA, or the degrees of freedom may have been transcribed incorrectly; the paper does not describe a separate unadjusted analysis. Holding F fixed, all four interactions remain *p* < .001 with the adjusted degrees of freedom.

![ACP reported and recalculated values](figures/fig1_acp_reported_vs_recalculated.png)

### ACP comparison that is not treated as a contradiction

On p. 10, §8.1, within-participant comparisons give *d* = 6.772 for 16 versus 32 bathers and *d* = 7.87 for 16 versus 48 bathers. Using the average variance of the two conditions gives 5.02716 and 7.93119. A within-participant *d* can instead use the SD of difference scores or covariate-adjusted values, which are not reported. This difference is therefore not counted among the inconsistencies.

## Secondary: Europe's Journal of Psychology 2025

Smith et al., "An investigation of the 10:20 protection rule for detecting aquatic hazards," *Europe's Journal of Psychology*, 2025. The authors' public [OSF workbook](https://osf.io/pkhrx/) contains 25 participants and 49 columns, with no missing values. The overlapping data in the bundled JASP file agree with the workbook. No duplicate participant rows were found.

### Segmented and overall hazard records

The paper defines segments containing 12, 12, and 11 hazards in the 35-hazard video and 15, 15, and 15 hazards in the 45-hazard video (PDF p. 6 / journal p. 199). Each participant's overall count and percentage identify which video was used. Converting the recorded segment percentages back to integer counts, allowing for rounding to one decimal place, yields disagreements for **12 of 50 participant-condition records**, across **7 of 25 participants**. The other 18 participants agree completely.

| Participant | Excel row | Condition | Video hazards | Overall count | Segment percentages | Sum of segments | Sum using other video's segments |
|---|---:|---|---:|---:|---|---|---|
| P4 | 4 | 10:20 | 35 | 11 | 33.3, 26.7, 13.3 | incompatible | 11 |
| P4 | 4 | Natural | 45 | 7 | 8.3, 41.7, 9.1 | incompatible | 7 |
| P5 | 5 | 10:20 | 35 | 26 | 66.7, 60.0, 46.7 | incompatible | 26 |
| P5 | 5 | Natural | 45 | 21 | 50.0, 66.7, 63.6 | incompatible | 21 |
| P9 | 7 | 10:20 | 35 | 22 | 58.3, 66.7, 54.5 | 7 + 8 + 6 = 21 | incompatible |
| P13 | 10 | Natural | 45 | 21 | 33.3, 80.0, 20.0 | 5 + 12 + 3 = 20 | incompatible |
| P21 | 16 | 10:20 | 35 | 35 | 80.0, 93.3, 60.0 | incompatible | 35 |
| P21 | 16 | Natural | 45 | 26 | 66.7, 66.7, 90.9 | incompatible | 26 |
| P30 | 24 | 10:20 | 35 | 15 | 40.0, 53.3, 53.3 | incompatible | 22 |
| P30 | 24 | Natural | 45 | 22 | 50.0, 33.3, 45.5 | incompatible | 15 |
| P32 | 26 | 10:20 | 35 | 34 | 41.7, 66.7, 81.8 | 5 + 8 + 9 = 22 | incompatible |
| P32 | 26 | Natural | 45 | 22 | 73.3, 86.7, 66.7 | 11 + 13 + 10 = 34 | incompatible |

"Incompatible" means at least one segment percentage does not correspond to an integer count for that video. Overall counts are in columns AN:AO and segment percentages in AR:AW of the "Data summary sheet". For example, P21 has an overall 10:20 count of 35/35 (100%), but its segments are 80.0%, 93.3%, and 60.0%.

![EJOP hazard record comparison](figures/fig2_ejop_hazard_records.png)

Several records are consistent with simple data-entry explanations:

- For P4, P5, and P21, using the other video's segment sizes reconstructs the recorded overall counts exactly in both conditions (6 records). This is compatible with a denominator error.
- P9 and P13 each differ by one count.
- P32 is consistent if its two overall condition counts were exchanged.
- P30's segment counts reconstructed with the other video's denominators equal the overall counts of the opposite conditions, which is consistent with exchanged segment data.

Undocumented differences in coding windows could also account for some differences. The paper describes these composite scores as preliminary.

### Sensitivity of the 10:20 time effect

The reported 10:20 time effect, F(2,48) = 3.295, *p* = .046 (PDF p. 6 / journal p. 199), reproduces from the workbook. The post hoc comparison also reproduces using the pooled error: *t* = 2.53939, Bonferroni-adjusted *p* = .04320 with df = 48 (reported *t* = 2.54, *p* = .043).

If P30's two segment blocks are exchanged without changing the percentages, the time effect becomes F = 2.8367, *p* = .06848, and the pooled post hoc adjusted *p* becomes .06388. This hypothetical change affects one participant only and does not resolve the other records. It shows that the borderline result can be sensitive to these discrepancies; it is not a definitive corrected analysis.

### Other EJOP reporting discrepancies

- **Frustration (PDF p. 9 / journal p. 202):** t(24) = .986, reported *p* = .197, *d* = .197. The two-tailed *p* from the reported *t* is .33397; the one-tailed *p* is .16698. The JASP data give *p* = .33373, matching the value saved in JASP. The reported *p* equals the adjacent reported *d*, so copying the effect size is a plausible explanation. Both p-values are nonsignificant.
- **Natural-condition fixations (PDF p. 7 / journal p. 200):** the text gives a mean of 3781 and Table 2 gives a mean of 3795. The data mean is 3780.64 and the median is 3795. Table 2 also lists 3795 as the median, so the median may have been copied into the mean cell.

## Secondary: Safety Science 2025

Cahart et al., "Lifeguard training sharpens brain dynamics in novices during drowning detection," *Safety Science*, 2025. The data are available on request (p. 10).

Standard Benjamini–Hochberg false discovery rate (FDR) adjustment does not produce an adjusted p-value smaller than the original p-value. For six of the nine t-tests below, the reported FDR-adjusted *p* is smaller than the parametric *p* calculated from the reported *t*, for both two-tailed and one-tailed tests, allowing for rounding.

| Location | Comparison | Reported statistic | Reported pFDR | Two-tailed parametric p | One-tailed parametric p | Comparison with reported pFDR |
|---|---|---|---:|---:|---:|---|
| p. 5 | Correct detections, pre/post | t(15) = −1.99 | .020 | .06514 | .03257 | **Discrepant** |
| p. 5 | Effort, pre/post | t(15) = 2.88 | .020 | .01145 | .00573 | Compatible |
| p. 6 | D6 pre/post | t(15) = 3.72 | .003 | .00205 | .00103 | Compatible |
| p. 6 | D6 pre/lifeguards | t(15) = 2.79 | .047 | .01373 | .00687 | Compatible |
| p. 6 | R1 pre/post | t(15) = −2.07 | .026 | .05613 | .02806 | **Discrepant** |
| p. 6 | R2 pre/post | t(15) = 1.75 | .046 | .10054 | .05027 | **Discrepant** |
| p. 6 | R2 pre/lifeguards | t(15) = 1.74 | .044 | .10233 | .05117 | **Discrepant** |
| p. 7 | R6 pre/post | t(15) = −2.48 | .009 | .02549 | .01275 | **Discrepant** |
| p. 7 | R6 pre/lifeguards | t(15) = −2.19 | .021 | .04474 | .02237 | **Discrepant** |

![Safety Science FDR comparison](figures/fig3_ssci_fdr.png)

The imaging analyses used permutation tests with 10,000 permutations (p. 4). Permutation p-values need not equal parametric p-values, which could explain the imaging discrepancies; the underlying permutation distributions are not shown. The behavioral analysis on p. 5 is described in terms of paired t-tests conducted in MATLAB, and no permutation procedure is specified for it (pp. 4–5). That behavioral discrepancy is therefore the strongest concern for this paper. Undocumented permutation or other nonparametric methods, or a transcription error, remain possible explanations.

Minor additional items:

- On p. 6, §3.3.1, three between-group imaging comparisons are printed with t(15). The final groups are 18 lifeguards and 16 controls (p. 2); an equal-variance independent test would have df = 32, whereas df = 15 fits paired tests on 16 controls. A conventional or reused label for permutation tests could explain this.
- On p. 6, §3.3.1, the D6 means are printed as 9.0% versus 6.4% for two different comparisons with different *t* values. Rounding to one decimal place can make distinct means appear identical.
- The network-assignment threshold is *p* < .01/*k* (p. 4). Assuming 105 observations, the D1 correlations *r* = .23 and *r* = .25 (p. 6) give *p* = .01826 and .01011, above .01/12 = .000833. The number of elements entering these correlations is not explicit, so this observation is conditional.

## Prior public discussion

Checked on 31 December 2026. Crossref returned no updates for any of the three DOIs, and OpenAlex marked all three articles as not retracted. The Retraction Watch article of 30 December 2026 about related lifeguard research did not name these three papers. Web searches found no PubPeer comments on these papers, but direct PubPeer searches required a verification challenge, so the absence of PubPeer comments could not be confirmed.

## Data and checksums

The bundled files are unmodified copies downloaded from the URLs listed in [data/MANIFEST.md](data/MANIFEST.md). [SHA256SUMS](SHA256SUMS) lists SHA-256 checksums for all source files, the computed results, and the figures. The articles are distributed under Creative Commons Attribution licenses; the authors retain their copyright. The EJOP data remain subject to the rights of their authors and are redistributed here from the public OSF project cited by the article.

## Reproducing

Requires Python 3 and Poppler utilities (`pdftotext`).

```bash
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py
python3 scripts/reproduce.py --figures
```

Both commands verify source checksums, check key reported values against the PDFs, recompute every result, write `outputs/results.json`, and compare the generated files with the recorded checksums. `--figures` also regenerates the three figures. Missing source files are downloaded from their original URLs. A passing run exits with status 0; it confirms the reproducibility of the audit, including the inconsistencies described above.

Methods: Pearson correlation *t* = *r* √((n − 2) / (1 − *r*²)); pooled Cohen's *d* uses equal group sizes; partial η² = F × df1 / (F × df1 + df2). Reported values are allowed to vary by half a unit in their last printed decimal place.

## Repository layout

- `README.md`: this write-up
- `data/`: unmodified source files and source manifest
- `scripts/reproduce.py`: reproduction script
- `outputs/results.json`: computed results
- `figures/`: figures generated by the reproduction script
- `SHA256SUMS`: checksums of sources, results, and figures
