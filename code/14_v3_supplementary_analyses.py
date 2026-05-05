"""
14_v3_supplementary_analyses.py
================================
Two analyses added in v3 to address reviewer concerns:

A. Profile-level mapping between focal (unitary-ethics) LPA and subscale-based LPA.
   ARI = .07 at case-level is informative but not the whole story. We show
   what the substantive profile correspondence looks like at the *profile* level.

B. Country-level multicollinearity and univariate models.
   The reviewer flagged the HDI-up/GDP-up directional difference as suggesting
   suppressor effects. We compute (i) Pearson correlations among country-level
   predictors, (ii) variance inflation factors, (iii) four univariate
   multinomial models (one per country-level variable).
"""
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score
from scipy.optimize import linear_sum_assignment
from statsmodels.stats.outliers_influence import variance_inflation_factor
import statsmodels.api as sm
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent

# =============================================================
# A. Profile-level mapping between focal-LPA and subscale-LPA
# =============================================================
print("="*70)
print("A. Profile-level mapping: focal LPA vs subscale-based LPA")
print("="*70)

# Load both score files
df_focal = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
df_sub = pd.read_csv(ROOT/'data/processed/sample_B_with_subscales.csv', low_memory=False)

print(f"\nFocal LPA n: {df_focal['profile_label'].notna().sum():,}")
print(f"Subscale data n: {df_sub.shape[0]:,}")

# Re-fit subscale-based LPA (k=5)
INDICATORS_SUB = [
    'z_use_intensity', 'z_cap_perceived', 'z_trust_positive', 'z_limitation_aware',
    'z_reg_endorsement', 'z_integrity_concern', 'z_privacy_social_concern', 'z_responsible_norms',
    'z_emo_positive', 'z_emo_negative',
]
data_sub = df_sub.dropna(subset=INDICATORS_SUB).copy()
X_sub = data_sub[INDICATORS_SUB].values

def fit_lpa(X, k, n_init=100, seed_start=42):
    best = None
    rng = np.random.default_rng(seed_start)
    for i in range(n_init):
        s = int(rng.integers(0, 2**31-1))
        gm = GaussianMixture(n_components=k, covariance_type='diag', n_init=1,
                             max_iter=500, init_params='kmeans', random_state=s, reg_covar=1e-4)
        try: gm.fit(X)
        except Exception: continue
        ll = gm.score(X)*len(X)
        if best is None or ll > best['ll']:
            best = {'gm': gm, 'll': ll, 'seed': s}
    return best

print("\nFitting subscale-based LPA k=5 with 100 starts...")
fit_sub = fit_lpa(X_sub, 5, n_init=100)
classes_sub = fit_sub['gm'].predict(X_sub)
data_sub['profile_subscale'] = classes_sub

# Show subscale-LPA profile means
sub_means = data_sub.groupby('profile_subscale')[INDICATORS_SUB].mean()
sub_means['n'] = pd.Series(classes_sub).value_counts().sort_index().values
sub_means['pct'] = (sub_means['n']/sub_means['n'].sum()*100).round(1)
print("\nSubscale-LPA 5-class profile means:")
print(sub_means.round(2).to_string())

# Auto-label subscale profiles by their pattern
def label_subscale_profile(row):
    use, cap, trust = row['z_use_intensity'], row['z_cap_perceived'], row['z_trust_positive']
    limit = row['z_limitation_aware']
    eth_avg = (row['z_reg_endorsement'] + row['z_integrity_concern'] +
               row['z_privacy_social_concern'] + row['z_responsible_norms']) / 4
    pos, neg = row['z_emo_positive'], row['z_emo_negative']

    # Pattern matching to focal LPA profiles
    if use > 0.5 and trust > 0.5 and (eth_avg < 0 or limit < -0.3):
        return 'Overconfident-like'
    if use < -0.7 and (limit > 0.3 or eth_avg > 0.3):
        return 'Sceptical-like'
    if neg > 0.3 and use < 0.2:
        return 'Anxious-like'
    if abs(neg) < 0.2 and use < 0.0:
        return 'Detached-like'
    if use > 0.0 and pos > 0.0:
        return 'Reflective-like'
    return 'Mixed/Other'

sub_means['label_sub'] = sub_means[INDICATORS_SUB].apply(label_subscale_profile, axis=1)
print(f"\nSubscale-LPA profile labels (auto-assigned):")
print(sub_means[['n','pct','label_sub']].to_string())

# Now create cross-tab between subscale-LPA classes and focal-LPA labels
# (where cases overlap)
overlap = data_sub.merge(
    df_focal[['z_use_intensity','z_cap_perceived','z_trust_positive','z_limitation_aware',
              'z_emo_positive','z_emo_negative','profile_label']].drop_duplicates(),
    on=['z_use_intensity','z_cap_perceived','z_trust_positive','z_limitation_aware',
        'z_emo_positive','z_emo_negative'],
    how='inner'
)
print(f"\nOverlap n: {len(overlap):,}")

# Map subscale class IDs to substantive labels
sub_label_map = sub_means['label_sub'].to_dict()
overlap['profile_subscale_label'] = overlap['profile_subscale'].map(sub_label_map)

# Profile-level cross-tabulation (% within row = focal profile)
focal_order = ['Reflective AI-Agency Learners', 'Anxious Pragmatists',
               'Detached Pragmatists', 'Overconfident Delegators', 'Sceptical Resisters']
sub_order = ['Reflective-like', 'Anxious-like', 'Detached-like',
             'Overconfident-like', 'Sceptical-like', 'Mixed/Other']

ct = pd.crosstab(overlap['profile_label'], overlap['profile_subscale_label'],
                  normalize='index') * 100
ct = ct.reindex(index=focal_order)
# Ensure all subscale labels present as columns
for col in sub_order:
    if col not in ct.columns:
        ct[col] = 0.0
ct = ct[sub_order]
ct.fillna(0, inplace=True)
print(f"\nProfile-level mapping (% within focal profile that maps to each subscale-LPA class):")
print(ct.round(1).to_string())

# Diagonal "concentration" — the % of focal-profile cases that map to the
# same substantive subscale-LPA class
diag_match = []
for focal_lbl in focal_order:
    target_sub_lbl = focal_lbl.replace('AI-Agency Learners','-like') \
                              .replace(' Pragmatists','-like') \
                              .replace(' Delegators','-like') \
                              .replace(' Resisters','-like')
    if 'Reflective' in focal_lbl: target_sub_lbl = 'Reflective-like'
    if 'Anxious' in focal_lbl:     target_sub_lbl = 'Anxious-like'
    if 'Detached' in focal_lbl:    target_sub_lbl = 'Detached-like'
    if 'Overconfident' in focal_lbl: target_sub_lbl = 'Overconfident-like'
    if 'Sceptical' in focal_lbl:   target_sub_lbl = 'Sceptical-like'
    if focal_lbl in ct.index and target_sub_lbl in ct.columns:
        diag_match.append((focal_lbl, target_sub_lbl, float(ct.loc[focal_lbl, target_sub_lbl])))
        print(f"  {focal_lbl} → {target_sub_lbl}: {ct.loc[focal_lbl, target_sub_lbl]:.1f}%")

# Profile-mean correlation across solutions
focal_means = df_focal.groupby('profile_label')[INDICATORS_SUB[:4] + INDICATORS_SUB[8:]].mean().reindex(focal_order)
sub_means_signature = data_sub.groupby('profile_subscale')[INDICATORS_SUB[:4] + INDICATORS_SUB[8:]].mean()

corrs = np.zeros((len(focal_means), len(sub_means_signature)))
for i, f_idx in enumerate(focal_means.index):
    for j, s_idx in enumerate(sub_means_signature.index):
        corrs[i,j] = np.corrcoef(focal_means.loc[f_idx].values,
                                   sub_means_signature.loc[s_idx].values)[0,1]
# Hungarian alignment
row_ind, col_ind = linear_sum_assignment(-corrs)
aligned_corrs = [(focal_means.index[r], sub_means_signature.index[c], float(corrs[r,c]))
                 for r,c in zip(row_ind, col_ind)]
print("\nProfile-mean correlations between focal and subscale solutions (Hungarian-aligned, on shared indicators):")
for f, s, r in aligned_corrs:
    print(f"  {f:35s} <-> subscale-LPA class {s}:  r = {r:.3f}")
mean_profile_corr = np.mean([c for _,_,c in aligned_corrs])
print(f"  Mean profile-mean r: {mean_profile_corr:.3f}")

# Save
mapping_results = {
    'subscale_lpa_n': int(len(data_sub)),
    'overlap_n': int(len(overlap)),
    'cross_tab_pct': {str(k): {str(c): float(v) for c,v in row.items()}
                       for k,row in ct.round(2).to_dict('index').items()},
    'diagonal_match_pct': [{'focal': str(f), 'subscale': str(s), 'pct': float(p)} for f,s,p in diag_match],
    'profile_mean_correlations': [{'focal': str(f), 'subscale': str(s), 'r': float(r)} for f,s,r in aligned_corrs],
    'mean_profile_mean_r': float(mean_profile_corr),
}
with open(ROOT/'output/v3_subscale_mapping.json','w') as f:
    json.dump(mapping_results, f, indent=2)
print("\nSaved v3_subscale_mapping.json")

# =============================================================
# B. Country-level multicollinearity & univariate models
# =============================================================
print("\n" + "="*70)
print("B. Country-level: VIF, correlations, univariate models")
print("="*70)

df_cty = pd.read_csv(ROOT/'data/processed/sample_B_with_country_data.csv', low_memory=False)
country_vars = ['z_log_gdp','z_hdi','z_internet_pct','z_tertiary_pct']
country_vars_raw = ['log_gdp','hdi','internet_pct','tertiary_pct']

# Pearson correlations
ana = df_cty.dropna(subset=country_vars).copy()
print(f"\nN with all 4 country-level vars: {len(ana):,}")

corr_matrix = ana[country_vars].corr()
print("\nPearson correlation matrix among country-level predictors:")
print(corr_matrix.round(3).to_string())

# VIF
print("\nVariance inflation factors:")
X_vif = sm.add_constant(ana[country_vars])
vifs = {}
for i, v in enumerate(country_vars):
    vif = variance_inflation_factor(X_vif.values, i+1)  # +1 to skip const
    vifs[v] = float(vif)
    print(f"  {v}: VIF = {vif:.2f}")

# Univariate multinomial models — one per country-level variable
print("\nUnivariate multinomial models (one country-level variable at a time)")
print("Always controlling for: wave, gender, age, study level, use frequency")
print("-"*70)

LABEL_TO_INT = {
    'Reflective AI-Agency Learners': 0,
    'Overconfident Delegators': 1,
    'Anxious Pragmatists': 2,
    'Detached Pragmatists': 3,
    'Sceptical Resisters': 4,
}
INT_TO_LABEL = {v: k for k, v in LABEL_TO_INT.items()}

ana['profile_int'] = ana['profile_label'].map(LABEL_TO_INT)
ana['wave_w2'] = (ana['wave']==2).astype(int)
ana['gender_male'] = (ana['gender']=='Male').astype(int)
ana['age_z'] = (ana['age_clean'] - ana['age_clean'].mean())/ana['age_clean'].std()
ana['level_master'] = (ana['study_level']=='Master').astype(int)
ana['level_doctoral'] = (ana['study_level']=='Doctoral').astype(int)
ana['use_freq'] = pd.to_numeric(ana['Q15'], errors='coerce')

base_predictors = ['wave_w2','gender_male','age_z','level_master','level_doctoral','use_freq']

univariate_results = {}
for cv in country_vars:
    pred = base_predictors + [cv]
    sub_ana = ana.dropna(subset=pred + ['profile_int']).copy()
    y = sub_ana['profile_int'].values
    X = sm.add_constant(sub_ana[pred].values)
    try:
        mod = sm.MNLogit(y, X).fit(method='lbfgs', maxiter=500, disp=False)
    except Exception as e:
        print(f"  {cv}: fit failed: {e}")
        continue
    pseudo_r2 = 1 - mod.llf/mod.llnull
    params = np.asarray(mod.params)
    pvals = np.asarray(mod.pvalues)
    ci = np.asarray(mod.conf_int())
    n_pred = len(pred)+1
    ci_axis = 0 if ci.shape[0] == n_pred else 1

    # cv index in pred = last
    i_cv = n_pred - 1
    print(f"\n  ** {cv} ** (n = {len(sub_ana):,}, pseudo R² = {pseudo_r2:.4f})")
    univariate_results[cv] = {'n': int(len(sub_ana)), 'pseudo_r2': float(pseudo_r2), 'effects': {}}
    for col_idx in range(params.shape[1]):
        contrast = INT_TO_LABEL[col_idx + 1]
        b = params[i_cv, col_idx]
        if ci_axis == 0:
            lo, hi = ci[i_cv, col_idx, 0], ci[i_cv, col_idx, 1]
        else:
            lo, hi = ci[col_idx, i_cv, 0], ci[col_idx, i_cv, 1]
        pv = pvals[i_cv, col_idx]
        rrr = np.exp(b); cl = np.exp(lo); ch = np.exp(hi)
        sig = '***' if pv<.001 else ('**' if pv<.01 else ('*' if pv<.05 else ''))
        print(f"    {contrast:32s}  RRR={rrr:.3f}  [{cl:.3f}, {ch:.3f}]  p={pv:.3g} {sig}")
        univariate_results[cv]['effects'][contrast] = {
            'RRR': float(rrr), 'CI_lo': float(cl), 'CI_hi': float(ch), 'p': float(pv)
        }

# Save
country_v3 = {
    'pearson_corr_country_predictors': corr_matrix.round(4).to_dict(),
    'VIF': vifs,
    'univariate_models': univariate_results,
    'note': "Univariate models control for wave, gender, age, study level (Master, Doctoral), and use frequency.",
}
with open(ROOT/'output/v3_country_supplementary.json','w') as f:
    json.dump(country_v3, f, indent=2)
print("\nSaved v3_country_supplementary.json")

print("\nDone.")
