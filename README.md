# Ratings of the reliability of ChatGPT's information and the concern that it might mislead — analysis code (v3)

Code, analysis plans and result files for the manuscript *University students who rate ChatGPT's information as reliable
more often reject than share the concern that it might mislead: evidence from two international surveys*. The study is
a secondary analysis of two openly available datasets of the Global ChatGPT Student Survey and was described in a prespecified analysis plan deposited on the
Open Science Framework (https://osf.io/yugr3/) as a latent profile analysis.

## Status of the analyses
| Analysis | Status | Plan | Scripts |
|---|---|---|---|
| Joint distribution of reliability ratings and the concern about misleading information; ten concerns; multilevel models; use; reported policy; language versions and countries (the analysis of the article) | **Not pre-registered; exploratory**; specified after both waves had been analysed, partly after the first results had been examined | `ANALYSIS_PLAN_V3_TRUST_CAUTION.md` (7 December 2026, with addendum) | `12_trust_caution.py`, `12b_additional.py`, `13_figures_tc.py`, `mlm.py` |
| Latent profile analysis (secondary analysis; Supplementary Material 2) | Prespecified but not formally registered; estimated with documented deviations | `ANALYSIS_PLAN_REANALYSIS.md` (23 October 2026) | `01`–`10` |

Version history. Versions before 2.0 used a convergence tolerance (scikit-learn default, 1e-3 on the mean per-case
log-likelihood) that stopped the EM algorithm before convergence; their latent profile estimates should not be used.
Version 2.0 (October 2026) corrected this and made a revised latent profile analysis primary. Version 3.0 (December
2026) keeps that analysis unchanged as a secondary analysis and adds the item-level analysis, after it was found that
the profile differences on the item "ChatGPT might mislead with inaccurate information" are concentrated in three items
of the registered composites whose content is close to the opposite of that item.

Labels. In the result files and scripts the reliability groups are still called `trusting`, `intermediate` and
`doubting`, and sharing / rejecting the concern `agree` / `reject`; the manuscript calls them the high-reliability,
intermediate and low-reliability groups.

## Data
Download the two datasets and place them in `data/`:

| Wave | Dataset | File in `data/` |
|---|---|---|
| 1 (2023–2024) | https://doi.org/10.17632/ymg9nsn6kn.2 | `wave1_final_dataset.xlsx` (the file `final dataset.xlsx`) |
| 2 (2024–2025) | https://doi.org/10.17632/nv2343nwsb.2 | `wave2_final_dataset.xlsx` (the file `final_dataset.xlsx`) |

Country-level indicators are in `data/country/` (Human Development Index from the Gapminder Systema Globalis mirror of
UNDP data; GDP per capita, internet users and tertiary enrolment from the open-numbers mirror of the World Bank World
Development Indicators).

## Pipeline (run from `code/`, in order)
Python 3 with the packages in `requirements.txt`.

| Script | Purpose | Approx. time (2 cores) |
|---|---|---|
| `00a_load_raw.py` | Read the two Excel files | 1 min |
| `00b_harmonise.py` | Harmonise waves, eligibility, composites, samples (reproduces 45,569 / 29,144 / 27,915) | 1 min |
| `00_data.py` | Analysis file (registered indicators, agreement index) and covariate file | < 1 min |
| `12_trust_caution.py` | **Analysis of the article, part 1**: description, ten concerns, linear and logistic mixed models, differences between waves, countries, robustness, link to the profiles. Needs `output/final_k3.json` and `output/labels_k3.json` (copied from `results/` if `04_final.py` has not been run) | 4 min |
| `12b_additional.py` | **Analysis of the article, part 2** (addendum to the plan): both ends of the scale, polychoric correlations and cross-tabulations, response styles, language versions, country differences, use, reported policy, data screening, Holm adjustment. Run after `12_trust_caution.py`; needs `data/w1.pkl` and `data/w2.pkl` | 1 min |
| `13_figures_tc.py` | Figures 1–3 of the article and Figures S1 and S2 | < 1 min |
| `01_search.py SAMPLE equal 1 1,2,...,8` | Latent profile analysis: two-stage random-start search (1,000/200) for k = 1–8 in `w1`, `w2` | 1–3 h per wave |
| `02_select.py equal 1 2,3,4,5,6` | Replication of Wave 1 solutions in Wave 2; similarity sequence | 1 h |
| `03_prereg_estimator.py 2,3,4,5,6,7 200` | Registered specification estimated as registered | 1.5 h |
| `04_final.py 3`, `04b_labels.py` | Final pooled three-profile model; profile labels | 5 min |
| `05_desc.py` | Sample description, reliability, correlations, point masses | < 1 min |
| `06_aux.py 3` | BCH distal outcomes, ML three-step multinomial model, country-level correlations | 2 min |
| `07_robust.py 3 PART` | Robustness of the profiles: `subscales`, `missing`, `regions`, `europe`, `multitool`, `classvar`, `ars`, `nine` | 5–30 min each |
| `08_ars_distal.py 3`, `08b_extra.py` | Outcomes adjusted for the agreement index; omega, further summaries | 10 min |
| `09_figures.py` | Profile figures (Figures S3 to S5 of Supplementary Material 2) | < 1 min |
| `10_tolerance_check.py 6 20 1e-3` | Illustration of premature termination with the library default tolerance | 1 min |

`mlm.py` implements the random-intercept linear model (profile REML) and the random-intercept logistic model (adaptive
Gauss–Hermite quadrature), cluster-robust standard errors and fixed-effects regressions used by `12_trust_caution.py`
and `12b_additional.py`; the mixed models were checked against statsmodels and simulated data.
`mixlpa.py` implements the latent profile model and `stepthree.py` the three-step methods. Random seeds are fixed.

## Results and documents
`results/` contains the result files behind every number in the manuscript and supplements: `trust_caution.json`,
`trust_caution_extra.json` and the `tc_*.csv` files (analysis of the article); the JSON files of the latent profile
analysis; and `lpa_tables_v2.json` and `lpa_text_v2.json`, the tables and text of the version-2 report of the latent
profile analysis, which Supplementary Material 2 reproduces. `build/` contains the scripts that generate the manuscript
(`ms3.py`), the two supplementary files (`supp3.py`) and the accompanying documents (`front3.py`); they read `output/`
if the pipeline has been run and `results/` otherwise. `refs/verified_refs.json` holds verified reference entries used
by `build/refs3.py`.
