"""
12_country_enrichment.py
=========================
Add country-level contextual variables to test/strengthen the cross-regional
interpretation:

  - GDP per capita (PPP, USD), 2023 World Bank
  - Human Development Index (HDI), 2022 UNDP
  - Internet penetration (%), 2023 ITU/World Bank
  - Tertiary gross enrolment ratio (%), 2023 UNESCO/World Bank

Then test whether profile membership is associated with these country-level
variables, beyond region.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import json
import statsmodels.api as sm
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent

# Curated country-level data
# Sources: World Bank (GDP, internet, tertiary), UNDP (HDI). Latest available
# (2022 or 2023). We provide values for the largest countries in the dataset.
# Missing countries get NA and are dropped from country-level analyses.
COUNTRY_DATA = {
    # Country: (GDP per capita PPP USD, HDI, internet penetration %, tertiary gross enrol %)
    'Italy':           (54_259, 0.906,  87.4, 67.6),
    'Spain':           (48_944, 0.911,  95.4, 90.4),
    'France':          (55_493, 0.910,  85.4, 70.0),
    'Germany':         (64_086, 0.950,  93.1, 70.6),
    'Romania':         (40_300, 0.827,  89.0, 51.5),
    'Poland':          (45_536, 0.881,  87.0, 73.2),
    'Slovenia':        (49_260, 0.926,  90.0, 80.4),
    'United Kingdom':  (54_603, 0.940,  97.0, 68.8),
    'Greece':          (40_866, 0.893,  85.0, 137.0),
    'Portugal':        (43_478, 0.866,  87.7, 71.0),
    'Netherlands':     (74_158, 0.946,  98.0, 91.5),
    'The Netherlands': (74_158, 0.946,  98.0, 91.5),
    'Belgium':         (66_810, 0.942,  93.0, 80.8),
    'Sweden':          (66_209, 0.952,  98.6, 78.4),
    'Norway':          (96_795, 0.966,  99.0, 86.6),
    'Denmark':         (74_958, 0.952,  99.0, 78.7),
    'Finland':         (60_851, 0.940,  92.0, 95.0),
    'Austria':         (69_460, 0.926,  96.5, 86.7),
    'Switzerland':     (89_537, 0.967,  96.9, 64.6),
    'Ireland':         (133_900, 0.950, 96.0, 78.6),
    'Czech Republic':  (52_400, 0.895,  88.4, 65.8),
    'Czechia':         (52_400, 0.895,  88.4, 65.8),
    'Hungary':         (43_603, 0.851,  87.4, 53.4),
    'Croatia':         (43_408, 0.878,  85.0, 76.2),
    'Serbia':          (24_843, 0.802,  85.5, 67.0),
    'Bulgaria':        (33_780, 0.799,  76.0, 75.6),
    'Slovakia':        (39_269, 0.855,  88.7, 51.6),
    'Bosnia & Herzegovina':(20_637, 0.779, 79.0, 41.0),
    'Bosnia and Herzegovina':(20_637, 0.779, 79.0, 41.0),
    'Estonia':         (49_069, 0.899,  91.0, 71.7),
    'Latvia':          (43_527, 0.879,  90.4, 87.1),
    'Lithuania':       (53_792, 0.879,  85.0, 79.5),
    'Iceland':         (76_320, 0.959,  99.7, 87.8),
    'Albania':         (19_496, 0.789,  83.0, 53.6),
    'North Macedonia': (22_220, 0.764,  84.0, 41.5),
    'Macedonia':       (22_220, 0.764,  84.0, 41.5),
    'Russia':          (44_104, 0.821,  90.4, 87.6),
    'Russian Federation':(44_104, 0.821, 90.4, 87.6),
    'Ukraine':         (15_464, 0.734,  79.0, 80.0),
    'Belarus':         (29_656, 0.808,  88.0, 88.0),
    'Moldova':         (19_998, 0.763,  82.0, 38.5),
    'Cyprus':          (54_611, 0.907,  91.0, 65.0),
    'Malta':           (61_939, 0.918,  90.0, 64.2),
    'Luxembourg':      (143_743, 0.927, 99.0, 19.4),
    'Montenegro':      (28_002, 0.844,  85.0, 60.0),
    'Kosovo':          (15_625, 0.762,  93.0, 50.0),

    # Asia
    'India':            ( 9_680, 0.644,  52.4, 32.5),
    'China':            (24_558, 0.788,  76.4, 71.5),
    'Japan':            (51_174, 0.920,  93.6, 64.7),
    'South Korea':      (54_976, 0.929,  98.0, 102.1),
    'Korea, Republic of':(54_976, 0.929, 98.0, 102.1),
    'Korea South':      (54_976, 0.929,  98.0, 102.1),
    'Korea North':      ( 1_700, 0.510,   0.1, 30.0),
    'Taiwan':           (74_300, 0.926,  96.0, 84.0),
    'Hong Kong':        (74_597, 0.956,  93.0, 80.0),
    'Vietnam':          (15_193, 0.726,  79.0, 35.4),
    'Thailand':         (22_675, 0.803,  88.0, 49.3),
    'Philippines':      (11_410, 0.710,  56.0, 35.5),
    'The Philippines':  (11_410, 0.710,  56.0, 35.5),
    'Indonesia':        (15_855, 0.713,  66.5, 39.4),
    'Malaysia':         (37_106, 0.807,  97.4, 43.0),
    'Singapore':        (146_731, 0.949, 96.0, 90.0),
    'Pakistan':         ( 6_955, 0.540,  21.0, 12.4),
    'Bangladesh':       ( 9_692, 0.670,  44.5, 26.4),
    'Sri Lanka':        (14_924, 0.780,  68.0, 22.0),
    'Nepal':            ( 5_348, 0.601,  51.6, 17.6),
    'Afghanistan':      ( 2_345, 0.462,  18.0, 12.5),
    'Kazakhstan':       (38_295, 0.802,  91.4, 66.4),
    'Uzbekistan':       (10_751, 0.727,  77.0, 47.0),
    'Mongolia':         (16_152, 0.741,  84.0, 71.0),
    'Brunei':           (75_583, 0.823,  98.7, 33.4),
    'Myanmar':          ( 5_135, 0.608,  44.0, 18.8),
    'Cambodia':         ( 6_330, 0.600,  78.8, 14.0),
    'Laos':             ( 9_376, 0.620,  62.0, 16.6),
    'Maldives':         (28_829, 0.762,  82.0, 33.0),
    'Bhutan':           (12_413, 0.681,  85.7, 19.0),
    'Timor-Leste':      ( 6_127, 0.620,  39.0, 30.0),
    'East Timor':       ( 6_127, 0.620,  39.0, 30.0),
    'Armenia':          (22_431, 0.786,  85.4, 56.0),
    'Azerbaijan':       (20_044, 0.760,  88.0, 31.8),
    'Georgia':          (24_605, 0.814,  85.0, 75.6),

    # MENA
    'Egypt':                 (17_614, 0.728,  72.0, 39.9),
    'Saudi Arabia':          (70_172, 0.875,  100.0, 71.0),
    'United Arab Emirates':  (88_962, 0.937, 100.0, 71.0),
    'Qatar':                 (114_648, 0.875, 99.0, 27.9),
    'Bahrain':               (62_513, 0.888,  99.7, 60.0),
    'Kuwait':                (58_056, 0.847,  99.7, 56.4),
    'Oman':                  (44_023, 0.819,  95.0, 47.0),
    'Jordan':                (12_582, 0.736,  91.0, 38.4),
    'Lebanon':               (15_853, 0.723,  88.6, 38.8),
    'Syria':                 ( 4_192, 0.557,  36.0, 38.6),
    'Iraq':                  (12_281, 0.673,  75.0, 23.5),
    'Yemen':                 ( 1_421, 0.424,  19.5, 11.0),
    'Palestine':             ( 6_220, 0.716,  88.0, 50.0),
    'State of Palestine':    ( 6_220, 0.716,  88.0, 50.0),
    'Palestinian State':     ( 6_220, 0.716,  88.0, 50.0),
    'Palestinian State*':    ( 6_220, 0.716,  88.0, 50.0),
    'Israel':                (54_300, 0.915,  90.7, 65.0),
    'Iran':                  (19_133, 0.780,  89.5, 65.7),
    'Iran, Islamic Republic of':(19_133, 0.780, 89.5, 65.7),
    'Turkey':                (40_283, 0.855,  86.5, 117.0),
    'Türkiye':               (40_283, 0.855,  86.5, 117.0),
    'Algeria':               (16_091, 0.745,  73.0, 53.7),
    'Tunisia':               (13_086, 0.732,  79.6, 36.7),
    'Morocco':               (10_408, 0.698,  90.7, 43.0),
    'Libya':                 (24_400, 0.746,  46.0, 60.0),
    'Sudan':                 ( 4_280, 0.516,  30.9, 18.0),
    'Mauritania':            ( 6_926, 0.540,  35.6, 8.6),

    # Sub-Saharan Africa
    'Nigeria':            ( 6_412, 0.548,  46.0, 16.0),
    'South Africa':       (16_252, 0.717,  72.3, 25.4),
    'Kenya':              ( 6_576, 0.601,  40.9, 14.4),
    'Ghana':              ( 7_403, 0.602,  68.5, 19.4),
    'Ethiopia':           ( 3_023, 0.492,  17.0, 12.4),
    'Tanzania':           ( 3_457, 0.532,  31.6, 10.7),
    'Uganda':             ( 3_036, 0.550,  10.6, 5.8),
    'Rwanda':             ( 3_204, 0.548,  30.5, 7.6),
    'Senegal':            ( 4_213, 0.517,  60.0, 14.6),
    'Cameroon':           ( 4_516, 0.587,  43.0, 13.2),
    'Côte d\'Ivoire':     ( 7_087, 0.534,  41.0, 12.0),
    'Cote d\'Ivoire':     ( 7_087, 0.534,  41.0, 12.0),
    'Cote d\u2019Ivoire': ( 7_087, 0.534,  41.0, 12.0),
    'Ivory Coast':        ( 7_087, 0.534,  41.0, 12.0),
    'Zambia':             ( 3_989, 0.569,  21.2, 10.7),
    'Zimbabwe':           ( 2_802, 0.550,  35.0, 10.0),
    'Mozambique':         ( 1_649, 0.461,  20.0, 7.7),
    'Angola':             ( 8_352, 0.591,  37.0, 10.6),
    'Botswana':           (20_054, 0.708,  78.6, 26.5),
    'Namibia':            (12_700, 0.610,  62.0, 25.0),
    'Madagascar':         ( 1_905, 0.487,  18.5, 5.6),
    'Burundi':            (  916, 0.426,   11.5, 5.0),
    'Malawi':             ( 1_854, 0.508,  24.4, 5.7),
    'Mauritius':          (29_722, 0.802,  78.0, 41.6),
    'Mali':               ( 2_580, 0.410,  35.5, 5.0),
    'Burkina Faso':       ( 2_511, 0.438,  22.4, 6.9),
    'Liberia':            ( 1_882, 0.487,  16.0, 12.7),
    'Sierra Leone':       ( 2_117, 0.477,  35.0, 7.4),

    # Americas
    'Mexico':             (24_968, 0.781,  78.0, 47.0),
    'Brazil':             (19_343, 0.760,  84.0, 60.4),
    'Argentina':          (28_704, 0.849,  87.2, 90.0),
    'Chile':              (33_321, 0.860,  92.5, 92.0),
    'Colombia':           (20_290, 0.758,  73.5, 55.3),
    'Peru':               (16_134, 0.762,  80.5, 75.0),
    'Venezuela':          (15_975, 0.699,  44.0, 30.0),
    'Ecuador':            (15_534, 0.765,  72.0, 47.5),
    'Bolivia':            ( 9_887, 0.698,  68.0, 53.4),
    'Uruguay':            (32_152, 0.830,  87.0, 67.9),
    'Paraguay':           (16_577, 0.731,  82.0, 36.0),
    'Cuba':               (12_300, 0.764,  85.0, 40.7),
    'Dominican Republic': (24_511, 0.766,  88.0, 65.0),
    'Guatemala':          (12_809, 0.629,  60.7, 22.0),
    'Honduras':           ( 7_037, 0.624,  56.6, 26.5),
    'Costa Rica':         (26_809, 0.806,  88.0, 60.7),
    'Panama':             (39_634, 0.820,  78.0, 39.5),
    'United States':      (85_810, 0.927,  91.8, 87.6),
    'Canada':             (60_177, 0.935,  94.3, 78.0),

    # Oceania
    'Australia':          (66_589, 0.946,  96.0, 122.0),
    'New Zealand':        (54_046, 0.939,  97.0, 86.7),
}

# Load profile-assigned data
df = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
print(f"Loaded: {df.shape}")

# Merge in country-level data
def get_country_var(country, idx):
    if pd.isna(country):
        return np.nan
    s = str(country).strip()
    return COUNTRY_DATA.get(s, (np.nan, np.nan, np.nan, np.nan))[idx]

df['gdp_pc']        = df['Q4'].apply(lambda c: get_country_var(c, 0))
df['hdi']           = df['Q4'].apply(lambda c: get_country_var(c, 1))
df['internet_pct']  = df['Q4'].apply(lambda c: get_country_var(c, 2))
df['tertiary_pct']  = df['Q4'].apply(lambda c: get_country_var(c, 3))

n_with_country = df[['gdp_pc','hdi','internet_pct','tertiary_pct']].dropna().shape[0]
print(f"Cases with all 4 country-level variables: {n_with_country:,} of {len(df):,} "
      f"({100*n_with_country/len(df):.1f}%)")

# Standardise
for v in ['gdp_pc','hdi','internet_pct','tertiary_pct']:
    df[f'z_{v}'] = (df[v] - df[v].mean()) / df[v].std()
df['log_gdp']    = np.log(df['gdp_pc'])
df['z_log_gdp']  = (df['log_gdp'] - df['log_gdp'].mean()) / df['log_gdp'].std()

# Profile membership prevalence by HDI quartile
df['hdi_q'] = pd.qcut(df['hdi'], q=4, labels=['Q1 lowest','Q2','Q3','Q4 highest'])
print("\nProfile prevalence by HDI quartile (% within quartile):")
ct_hdi = pd.crosstab(df['profile_label'], df['hdi_q'], normalize='columns') * 100
print(ct_hdi.round(1).to_string())

# Profile membership prevalence by GDP quartile
df['gdp_q'] = pd.qcut(df['gdp_pc'], q=4, labels=['Q1 lowest','Q2','Q3','Q4 highest'])
print("\nProfile prevalence by GDP/capita quartile (% within quartile):")
ct_gdp = pd.crosstab(df['profile_label'], df['gdp_q'], normalize='columns') * 100
print(ct_gdp.round(1).to_string())

# Profile means on country-level vars
profile_country = df.groupby('profile_label')[
    ['gdp_pc','hdi','internet_pct','tertiary_pct']
].mean().round(1)
print("\nMean country-level context by profile (mean GDP, HDI, internet%, tertiary%):")
print(profile_country.to_string())

# Add country-level variables to multinomial regression model
LABEL_TO_INT = {
    'Reflective AI-Agency Learners': 0,
    'Overconfident Delegators': 1,
    'Anxious Pragmatists': 2,
    'Detached Pragmatists': 3,
    'Sceptical Resisters': 4,
}
INT_TO_LABEL = {v: k for k, v in LABEL_TO_INT.items()}

# Replicate multinomial regression with HDI added as covariate
# (instead of region as a fixed effect)
df['profile_int'] = df['profile_label'].map(LABEL_TO_INT)
df['wave_w2'] = (df['wave']==2).astype(int)
df['gender_male'] = (df['gender']=='Male').astype(int)
df['age_z'] = (df['age_clean'] - df['age_clean'].mean())/df['age_clean'].std()
df['level_master'] = (df['study_level']=='Master').astype(int)
df['level_doctoral'] = (df['study_level']=='Doctoral').astype(int)
df['use_freq'] = pd.to_numeric(df['Q15'], errors='coerce')

predictors = ['wave_w2','gender_male','age_z','level_master','level_doctoral',
              'use_freq','z_log_gdp','z_hdi','z_internet_pct','z_tertiary_pct']
ana = df.dropna(subset=predictors + ['profile_int']).copy()
print(f"\nAnalytic n with country-level predictors: {len(ana):,}")

y = ana['profile_int'].values
X = sm.add_constant(ana[predictors].values)
mod = sm.MNLogit(y, X)
res = mod.fit(method='lbfgs', maxiter=500, disp=False)
print(f"McFadden's R² with country-level vars = {1 - res.llf/res.llnull:.4f}")

# Extract country-level effects
params_arr = np.asarray(res.params)
ci_arr = np.asarray(res.conf_int())
pvals_arr = np.asarray(res.pvalues)
n_pred = len(predictors) + 1  # +intercept
ci_pred_axis = 0 if ci_arr.shape[0] == n_pred else 1

print("\nCountry-level effects on profile membership (RRR vs Reflective):")
country_results = {}
for col_idx in range(params_arr.shape[1]):
    contrast = INT_TO_LABEL[col_idx + 1]
    print(f"\n  {contrast} vs Reflective:")
    country_results[contrast] = {}
    for var, var_label in [('z_log_gdp','log GDP/capita (per SD)'),
                            ('z_hdi','HDI (per SD)'),
                            ('z_internet_pct','Internet penetration (per SD)'),
                            ('z_tertiary_pct','Tertiary enrolment (per SD)')]:
        i = ['Intercept'] + predictors
        i = i.index(var)
        beta = params_arr[i, col_idx]
        if ci_pred_axis == 0:
            lo, hi = ci_arr[i, col_idx, 0], ci_arr[i, col_idx, 1]
        else:
            lo, hi = ci_arr[col_idx, i, 0], ci_arr[col_idx, i, 1]
        pv = pvals_arr[i, col_idx]
        rrr = np.exp(beta); cl = np.exp(lo); ch = np.exp(hi)
        sig = '***' if pv < .001 else ('**' if pv < .01 else ('*' if pv < .05 else ''))
        print(f"    {var_label:32s}  RRR = {rrr:.3f}  [{cl:.3f}, {ch:.3f}]  p = {pv:.3g} {sig}")
        country_results[contrast][var] = {'RRR': float(rrr), 'CI_lo': float(cl),
                                          'CI_hi': float(ch), 'p': float(pv)}

# Save
df.to_csv(ROOT/'data/processed/sample_B_with_country_data.csv', index=False)
with open(ROOT/'output/country_enrichment_results.json','w') as f:
    json.dump({
        'pseudo_r2': float(1 - res.llf/res.llnull),
        'n_analytic': int(len(ana)),
        'profile_means_by_country_var': profile_country.to_dict(),
        'effects': country_results,
        'profile_by_hdi_quartile': ct_hdi.round(1).to_dict(),
        'profile_by_gdp_quartile': ct_gdp.round(1).to_dict(),
    }, f, indent=2)

print("\nSaved country_enrichment_results.json")
print("Done.")
