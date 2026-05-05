"""
07_multinomial_regression.py
=============================

Multinomial logistic regression of profile membership on:
  gender, age, study level, field of study, region, survey wave,
  ChatGPT use frequency (Q15), institutional policy, learning mode.

Reference category = Reflective AI-Agency Learners (theoretical baseline:
the construct closest to the AGENCY ideal).

Outputs Table 7 (relative risk ratios with 95% CIs).
"""
import pandas as pd
import numpy as np
from pathlib import Path
import statsmodels.api as sm
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
print(f"Loaded: {data.shape}")

# Set up the predictors
data['wave_w2'] = (data['wave'] == 2).astype(int)
data['gender_male'] = (data['gender'] == 'Male').astype(int)
data['age_z'] = (data['age_clean'] - data['age_clean'].mean()) / data['age_clean'].std()

# Ordinal study level (1=BA, 2=MA, 3=PhD); reference = Bachelor
data['level_master']   = (data['study_level'] == 'Master').astype(int)
data['level_doctoral'] = (data['study_level'] == 'Doctoral').astype(int)

# Field of study, reference = Social Sciences (most common in sample)
data['field_arts']    = (data['field_of_study'] == 'Arts & Humanities').astype(int)
data['field_applied'] = (data['field_of_study'] == 'Applied Sciences').astype(int)
data['field_natural'] = (data['field_of_study'] == 'Natural & Life Sciences').astype(int)

# Region, reference = Europe (largest)
for r, lbl in [('region_Asia','Asia'),
               ('region_LAC','Latin America & Caribbean'),
               ('region_MENA','MENA'),
               ('region_SSA','Sub-Saharan Africa'),
               ('region_other','Other / unmatched')]:
    data[r] = (data['region'] == lbl).astype(int)
# Drop North America (n=94) and Oceania (n=7) for stability
data = data[~data['region'].isin(['North America','Oceania'])].copy()

# Use frequency Q15 as continuous (1-5)
data['use_freq'] = pd.to_numeric(data['Q15'], errors='coerce')

# Institutional policy: 1=Yes, 2=No, 3=Don't know — reference = No policy
data['policy_yes'] = (data['Q20'] == 1).astype(int)
data['policy_dk']  = (data['Q20'] == 3).astype(int)

# Learning mode reference = Traditional
data['mode_online']  = (data['learning_mode'] == 'Online').astype(int)
data['mode_blended'] = (data['learning_mode'] == 'Blended').astype(int)

# Drop rows with missing predictors
predictors = ['wave_w2','gender_male','age_z','level_master','level_doctoral',
              'field_arts','field_applied','field_natural',
              'region_Asia','region_LAC','region_MENA','region_SSA','region_other',
              'use_freq','policy_yes','policy_dk','mode_online','mode_blended']
ana = data.dropna(subset=predictors + ['profile_label']).copy()
print(f"Analytic n for regression: {len(ana):,}")

# Set reference category for outcome - convert to integer codes
LABEL_ORDER = [
    'Reflective AI-Agency Learners',  # ref = 0
    'Overconfident Delegators',       # 1
    'Anxious Pragmatists',            # 2
    'Detached Pragmatists',           # 3
    'Sceptical Resisters',            # 4
]
LABEL_TO_INT = {lbl: i for i, lbl in enumerate(LABEL_ORDER)}
INT_TO_LABEL = {i: lbl for lbl, i in LABEL_TO_INT.items()}
ana['profile_int'] = ana['profile_label'].map(LABEL_TO_INT)

# -------------------------------------------------
# Fit multinomial logistic regression using direct API (more reliable than formula)
# -------------------------------------------------
y = ana['profile_int'].values
X = ana[predictors].values
X = sm.add_constant(X)
print(f"Fitting MNLogit (n = {len(y):,}, predictors = {len(predictors)}) ...")
mod = sm.MNLogit(y, X)
res = mod.fit(method='lbfgs', maxiter=500, disp=False)

params = res.params      # shape (n_pred+1, k-1)
ci = res.conf_int()      # MultiIndex
pvals = res.pvalues      # shape (n_pred+1, k-1)
pred_names = ['Intercept'] + predictors
print("\nMcFadden's pseudo R² =", round(1 - res.llf / res.llnull, 4))
print(f"N = {res.nobs:,.0f}, df = {int(res.df_model)}")

params_arr = np.asarray(params)
pvals_arr  = np.asarray(pvals)
ci_arr     = np.asarray(ci)
print(f"DEBUG params shape={params_arr.shape}, ci shape={ci_arr.shape}, pvals shape={pvals_arr.shape}")
n_pred = len(pred_names)
n_contrasts = params_arr.shape[1]

# Determine CI orientation: it could be (n_pred, n_contrasts, 2) OR (n_contrasts, n_pred, 2)
ci_pred_axis = 0 if ci_arr.shape[0] == n_pred else 1

# Build results table
rows = []
for col_idx in range(n_contrasts):
    contrast = INT_TO_LABEL[col_idx + 1]
    for i, var in enumerate(pred_names):
        beta = params_arr[i, col_idx]
        if ci_pred_axis == 0:
            lo = ci_arr[i, col_idx, 0]
            hi = ci_arr[i, col_idx, 1]
        else:
            lo = ci_arr[col_idx, i, 0]
            hi = ci_arr[col_idx, i, 1]
        pv = pvals_arr[i, col_idx]
        rows.append({
            'contrast': f"{contrast} vs Reflective",
            'predictor': var,
            'beta': float(beta),
            'RRR': float(np.exp(beta)),
            'CI_lo': float(np.exp(lo)),
            'CI_hi': float(np.exp(hi)),
            'p': float(pv),
        })

results_df = pd.DataFrame(rows)
results_df.to_csv(ROOT/'output/Table7_multinomial.csv', index=False)
print(f"\nSaved Table 7 with {len(results_df)} rows")

# -------------------------------------------------
# Print key effects (RRR != 1 and p < .01)
# -------------------------------------------------
print("\nMost notable effects (|RRR-1| > 0.20 AND p < 0.01):")
sig = results_df[(results_df['p'] < 0.01) & (np.abs(results_df['RRR']-1) > 0.20) & 
                 (results_df['predictor'] != 'Intercept')]
sig = sig.sort_values(['contrast','RRR'], ascending=[True, False])
print(sig[['contrast','predictor','RRR','CI_lo','CI_hi','p']].round(3).to_string(index=False))

# Save model object for downstream
import pickle
with open(ROOT/'output/multinomial_results.pkl','wb') as f:
    pickle.dump({'params': params, 'ci': ci, 'pvalues': pvals,
                 'pseudo_r2': 1 - res.llf / res.llnull,
                 'nobs': res.nobs, 'df_model': res.df_model,
                 'class_map': INT_TO_LABEL,
                 'results_df': results_df}, f)

# Pseudo-R^2 summary
import json
summary = {
    'n_analytic': int(res.nobs),
    'pseudo_r2_mcfadden': float(1 - res.llf / res.llnull),
    'aic': float(res.aic),
    'bic': float(res.bic),
}
with open(ROOT/'output/multinomial_summary.json','w') as f:
    json.dump(summary, f, indent=2)
print(f"\nMcFadden's R² = {1 - res.llf/res.llnull:.4f}")
