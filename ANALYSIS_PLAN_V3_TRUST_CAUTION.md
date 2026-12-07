# Analysis plan, version 3: perceived reliability and the concern about being misled

Written 7 December 2026 (Europe/London), after exploration of both waves. Nothing in this plan was pre-registered.

## Status of this plan
The study was pre-registered as a latent profile analysis (OSF, https://osf.io/5t67n/). That analysis is retained as a
secondary analysis and is documented in `ANALYSIS_PLAN_REANALYSIS.md`. The analyses below were specified **after** the
following had been seen in both waves: the profile solutions; item-level correlations of the item "ChatGPT might mislead
with inaccurate information" (Q22e) with all use, capability and satisfaction items; cross-tabulations of Q22e with
Q19e and Q24g; an exploratory multilevel regression of Q22e on the registered composites; and an exploratory logistic
regression among students who agreed with Q19e and Q24g. The analyses are therefore exploratory. The only protection
against capitalising on chance is that every estimate is reported separately for the two independent waves and that
all operational choices listed here are varied in the robustness analyses.

## Why the focus changed
1. Q22e is worded "ChatGPT might mislead with inaccurate information" and belongs to a block of ten concerns.
2. The registered "trust and satisfaction" composite contains "satisfied with the accuracy of the information" (Q24g)
   and "satisfied with the quality of information" (Q24f); the registered "perceived capability" composite contains
   "can provide reliable information" (Q19e). The association of Q22e with these composites is concentrated in these
   three items, which are close to the semantic opposite of Q22e. A regression of Q22e on the composites would
   therefore mainly restate the item content.
3. The substantive question is not whether the two are negatively related (they are, by content) but how the two
   judgements are combined: among students who regard ChatGPT's information as reliable and accurate, how many also
   endorse the concern that it might mislead, and who are they?

## Sample
Primary: the registered analytic sample (ChatGPT users aged 18-99 with at most 30% missing construct items and complete
data on the seven registered indicators; n = 27,915). Models with covariates use respondents with an identified country,
complete covariates and a valid agreement index. Sensitivity: all ChatGPT users aged 18-99 who answered Q19e, Q24g and Q22e.

## Measures
- Concern about being misled (Q22e), five-point agreement; agree = 4-5, neutral = 3, disagree = 1-2.
- Perceived reliability of ChatGPT's information: mean of Q19e, Q24f, Q24g.
- Trusting students: agreed or strongly agreed with both Q19e and Q24g. Doubting students: disagreed with at least one.
  Others: intermediate.
- Use intensity: registered composite (Q15, Q18a-l). Other perceived capabilities: Q19a-d, f-j. General satisfaction:
  Q24a, d, e (the registered composite without the two information items). Other concerns: the nine other Q22 items.
- Agreement index (twelve statements unrelated to ChatGPT), as in version 2.
- Covariates: gender, age, study level, field, mode of study, public institution, full-time status, institutional
  ChatGPT policy (yes / don't know / no), paid version of ChatGPT, world region.

## Analyses
A. Description by wave: response distributions of the focal items; joint distribution of Q22e with the trust groups;
   agreement with each of the ten concerns among trusting and other students (is the difference specific to Q22e?).
   Confidence intervals clustered by country.
B. All users, by wave and pooled: random-intercept (country) linear models of standardised Q22e on perceived
   reliability, use intensity, other capabilities, general satisfaction and the agreement index; then adding covariates;
   then adding the other concerns. Checks: cumulative-logit model with country-clustered standard errors; within- and
   between-country decomposition; random slope of perceived reliability; wave interaction.
C. Trusting students, by wave and pooled: random-intercept (country) logistic regression (adaptive Gauss-Hermite
   quadrature) of endorsing the concern (agree vs not), and of rejecting it (disagree vs not), on the predictors above.
   A covariate association is interpreted only if it has the same sign and p < .05 in each wave separately.
D. Difference between waves in the focal proportions: raw, and adjusted for country (fixed effects) and student
   characteristics among countries with at least 50 respondents in each wave.
E. Countries: share of trusting students endorsing the concern in countries with at least 50 trusting students;
   stability of country shares across waves; association with the Human Development Index (ecological, descriptive).
F. Robustness of the headline proportion (trusting students endorsing / rejecting the concern): alternative definitions
   of trusting students; excluding straight-liners; lowest third of the agreement index; ChatGPT-only users in Wave 2;
   the broader sample; equal weight per country.
G. Link to the registered person-centred analysis: distribution of the trust groups over the three profiles.


## Addendum (7 December 2026, later the same day): analyses added after the first results had been examined

A first draft of the manuscript was based on sections A to G. Re-examination showed that several claims of the draft
went beyond the data. The analyses below were added in response, **after all results of sections A to G had been
seen**. They are exploratory and were chosen because they were expected to weaken or qualify the draft's
claims; all of them are reported, whatever their result. Script: `code/12b_additional.py`
(results in `output/trust_caution_extra.json`).

1. Both ends of the response scale. For each of the ten concerns: difference between the high-reliability group and
   other students in the percentage sharing the concern, the percentage rejecting it, the percentage neutral and the
   standardised mean; the same against the intermediate group only; the focal concern relative to each student's own
   mean on the other nine.
2. Association without cut-points. Polychoric correlations of the concern item with each of the three information
   items; complete five-by-five cross-tabulations; comparison of observed conditional percentages with those implied
   by the bivariate normal threshold model.
3. Response styles. Extreme responding (proportion of answers 1 or 5) and midpoint responding (proportion of answers 3)
   on 29 agreement items unrelated to ChatGPT (Q35a-n, Q40a-o); description within thirds of each index and of the
   agreement index.
4. Language versions. Description and the model coefficient of perceived reliability within each language version of
   the questionnaire (variable `source` of the datasets).
5. Countries. Differences between the high-reliability group and other students within each country with at least 50
   students in the group; rank correlation within country.
6. Use. Total and conditional association of use intensity with the concern; coefficient within the three reliability
   groups and test of the interaction; the 13 use items entered together; description by level of the general use item.
7. Reported institutional policy. Linear probability models with fixed effects for country-by-wave and for
   institution-by-wave cells (institution names typed by respondents, normalised; cells with at least 40 respondents);
   difference between policy groups on each of the ten concerns.
8. Data quality and sampling. Screen for country-by-wave clusters (n >= 100) in which Q19e and Q24g correlate below
   .15; results without the flagged clusters; concentration of the sample across countries; overlap of institutions
   between waves.
9. Inference. Cluster-robust (country) standard errors for the linear mixed models (replacing model-based standard
   errors in `12_trust_caution.py`); Holm adjustment over the 25 predictors of each pooled logistic model within the
   high-reliability group; the rule "same sign and p < .05 in each wave" of section C is replaced by "Holm-adjusted
   p < .05 in the pooled model and same sign in both waves", reported also for ordinary logistic regression with
   country-clustered standard errors.

Changes of wording made at the same time: the groups are called high, intermediate and low perceived reliability
(not trusting and doubting students); the outcome is called the concern about misleading information; respondents are
said to share or reject the concern. The country-level association with the Human Development Index (section E) is no
longer reported in the article. The labels in the result files (`trusting`, `doubting`, `agree`, `cautious`,
`unguarded`) are those of the first draft and were not renamed.
