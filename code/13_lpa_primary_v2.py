"""
13_lpa_primary_v2.py
=====================
Primary LPA specification per pre-registration v2:
  - 7 antecedent indicators only (no outcomes/skills inside LPA)
  - 200 random starts
  - Distal validation: ANOVA of outcomes/skills BY profile
"""
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score
from scipy.stats import f_oneway
from scipy.optimize import linear_sum_assignment
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# v2 primary indicators: 7 antecedents only
INDICATORS_V2 = [
    'z_use_intensity',
    'z_cap_perceived',
    'z_trust_positive',
    'z_limitation_aware',
    'z_ethics_awareness',
    'z_emo_positive',
    'z_emo_negative',
]

INDICATOR_LABELS = {
    'z_use_intensity':    'AI Use\nIntensity',
    'z_cap_perceived':    'Perceived\nCapability',
    'z_trust_positive':   'Trust',
    'z_limitation_aware': 'Limitation\nAwareness',
    'z_ethics_awareness': 'Ethical-Reg.\nAwareness',
    'z_emo_positive':     'Positive\nEmotion',
    'z_emo_negative':     'Negative\nEmotion',
}

# Drop missing on indicators
data = df.dropna(subset=INDICATORS_V2).copy()
print(f"Cases with complete v2 indicators: {len(data):,}")

X = data[INDICATORS_V2].values

def fit_lpa(X, k, n_init=200, seed_start=42):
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

def lpa_entropy(post):
    n,k = post.shape
    e = -np.sum(post*np.log(post+1e-12))
    return 1 - e/(n*np.log(k))

# Fit k=2..7 with 100 starts each
print("\n--- v2 model selection (k=2..7, 100 starts each) ---")
fits_v2 = []
for k in range(2,8):
    fit = fit_lpa(X, k, n_init=100)
    n = len(X); n_par = (k-1)+k*X.shape[1]+k*X.shape[1]
    bic = -2*fit['ll']+n_par*np.log(n)
    abic = -2*fit['ll']+n_par*np.log((n+2)/24)
    aic = -2*fit['ll']+2*n_par
    cls = fit['gm'].predict(X)
    post = fit['gm'].predict_proba(X)
    ent = lpa_entropy(post)
    sizes = pd.Series(cls).value_counts(normalize=True).sort_index().values*100
    fits_v2.append({'k':k,'logL':fit['ll'],'n_par':n_par,'AIC':aic,'BIC':bic,'aBIC':abic,
                    'entropy':ent,'min_class_pct':float(sizes.min()),
                    'sizes':sizes.tolist(),
                    'gm':fit['gm']})
    print(f"  k={k}: BIC={bic:.0f}, aBIC={abic:.0f}, ent={ent:.3f}, min={sizes.min():.1f}%")

# Pick k=5 as primary (per preregistration)
k = 5
fit5 = next(f for f in fits_v2 if f['k']==k)
gm = fit5['gm']
classes = gm.predict(X)
post = gm.predict_proba(X)
data['profile_v2'] = classes
sizes = pd.Series(classes).value_counts(normalize=True).sort_index() * 100

# Means on indicators
print(f"\nv2 5-class profile means:")
profile_means = pd.DataFrame(gm.means_, columns=INDICATORS_V2)
profile_means['n'] = pd.Series(classes).value_counts().sort_index().values
profile_means['pct'] = (profile_means['n'] / profile_means['n'].sum() * 100).round(1)
print(profile_means.round(2).to_string())

# Auto-label v2 profiles based on inspected pattern
# Identify them by their indicator signatures
def label_v2(row):
    use   = row['z_use_intensity']
    cap   = row['z_cap_perceived']
    trust = row['z_trust_positive']
    limit = row['z_limitation_aware']
    eth   = row['z_ethics_awareness']
    pos   = row['z_emo_positive']
    neg   = row['z_emo_negative']
    engagement = np.mean([use, cap, trust, pos])
    if engagement > 0.7 and limit < -0.2 and eth < -0.1:
        return 'Overconfident Delegators'
    if use < -0.5 and cap < -0.5 and limit > 0.2:
        return 'Sceptical Resisters'
    if engagement > 0.2 and neg < 0.2:
        return 'Reflective AI-Agency Learners'
    if neg > 0.4:
        return 'Anxious Pragmatists'
    return 'Detached Pragmatists'

profile_means['label_auto'] = profile_means[INDICATORS_V2].apply(label_v2, axis=1)
print("\nAuto labels (verify manually):")
print(profile_means[['n','pct','label_auto']].to_string())

# Manual labels (will refine after seeing print)
# We map by inspection: print labels and let user verify
LABEL_ORDER = [
    'Reflective AI-Agency Learners',
    'Overconfident Delegators',
    'Anxious Pragmatists',
    'Detached Pragmatists',
    'Sceptical Resisters',
]

# Map by profile means inspection
manual_map = {}
for i in profile_means.index:
    # Use rule-based labelling
    row = profile_means.loc[i]
    # Identify by signature
    use, cap, trust = row['z_use_intensity'], row['z_cap_perceived'], row['z_trust_positive']
    limit, eth = row['z_limitation_aware'], row['z_ethics_awareness']
    pos, neg = row['z_emo_positive'], row['z_emo_negative']

    if use > 0.7 and trust > 0.7 and (eth < -0.1 or limit < -0.3):
        manual_map[i] = 'Overconfident Delegators'
    elif use < -0.7 and (limit > 0.2 or eth > 0.1):
        manual_map[i] = 'Sceptical Resisters'
    elif use > 0.0 and pos > 0.2 and abs(neg) < 0.4:
        manual_map[i] = 'Reflective AI-Agency Learners'
    elif neg > 0.3:
        manual_map[i] = 'Anxious Pragmatists'
    else:
        manual_map[i] = 'Detached Pragmatists'

# Ensure all 5 profiles are mapped uniquely
counts = pd.Series(manual_map.values()).value_counts()
if (counts > 1).any():
    print(f"WARNING: duplicate labels: {counts.to_dict()}")
print(f"\nProfile labels mapping: {manual_map}")
profile_means['label'] = [manual_map[i] for i in profile_means.index]
data['profile_label_v2'] = data['profile_v2'].map(manual_map)

# -------------------------------------------------
# Distal validation: outcomes & skills BY profile (Phase 6)
# -------------------------------------------------
print("\n--- Distal validation (Phase 6, non-circular H2 test) ---")
distal_data = data.dropna(subset=['z_outcomes','z_skills']).copy()
print(f"  n with outcomes & skills: {len(distal_data):,}")
for var, lbl in [('z_outcomes', 'Perceived Study Outcomes'),
                  ('z_skills', 'Skills Development')]:
    means = distal_data.groupby('profile_label_v2')[var].agg(['mean','std','count'])
    means = means.reindex(LABEL_ORDER)
    print(f"\n  {lbl}:")
    for lbl_p, row in means.iterrows():
        print(f"    {lbl_p:32s}: M = {row['mean']:+.3f}, SD = {row['std']:.3f}, n = {int(row['count']):,}")
    # ANOVA
    groups = [distal_data[distal_data['profile_label_v2']==lbl_p][var].dropna().values
              for lbl_p in LABEL_ORDER]
    f, p = f_oneway(*groups)
    n_total = sum(len(g) for g in groups)
    eta_sq = (f * (len(LABEL_ORDER)-1)) / (f*(len(LABEL_ORDER)-1) + (n_total - len(LABEL_ORDER)))
    print(f"    F({len(LABEL_ORDER)-1}, {n_total-len(LABEL_ORDER)}) = {f:.1f}, p = {p:.3g}, η² = {eta_sq:.3f}")

# -------------------------------------------------
# Compare v2 LPA with v1 (9-indicator) — recoverability
# -------------------------------------------------
v1 = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
# Match cases via index of common 7 indicators
common = data.merge(v1[['z_use_intensity','z_cap_perceived','z_trust_positive',
                         'z_limitation_aware','z_ethics_awareness','z_emo_positive',
                         'z_emo_negative','profile']],
                    on=['z_use_intensity','z_cap_perceived','z_trust_positive',
                        'z_limitation_aware','z_ethics_awareness','z_emo_positive',
                        'z_emo_negative'], how='inner')
print(f"\nMatched n for v1 vs v2 ARI: {len(common):,}")
ari_v1_v2 = adjusted_rand_score(common['profile_v2'], common['profile'])
print(f"ARI (v2 7-indicator LPA vs v1 9-indicator LPA): {ari_v1_v2:.3f}")

# Compare profile means via Hungarian alignment
def align_profile_means(means_a, means_b, common_cols):
    """Both must share the same indicator columns."""
    M_a = means_a[common_cols].values
    M_b = means_b[common_cols].values
    cost = np.zeros((len(M_a), len(M_b)))
    for i in range(len(M_a)):
        for j in range(len(M_b)):
            cost[i,j] = -np.corrcoef(M_a[i], M_b[j])[0,1]
    row_ind, col_ind = linear_sum_assignment(cost)
    aligned = [(r, c, -cost[r,c]) for r,c in zip(row_ind, col_ind)]
    return aligned

# Save outputs
data.to_csv(ROOT/'data/processed/sample_B_with_profiles_v2.csv', index=False)
print(f"\nSaved sample_B_with_profiles_v2.csv (n = {len(data):,})")

results_v2 = {
    'indicators': INDICATORS_V2,
    'k_selected': 5,
    'n_lpa': int(len(data)),
    'fits': [{k:v for k,v in r.items() if k != 'gm'} for r in fits_v2],
    'profile_means': profile_means.to_dict(),
    'manual_label_map': {int(k): v for k,v in manual_map.items()},
    'cross_wave_pct': pd.crosstab(data['profile_label_v2'], data['wave'],
                                  normalize='columns').reindex(LABEL_ORDER).to_dict(),
    'ari_v1_v2': float(ari_v1_v2),
}
with open(ROOT/'output/lpa_v2_results.json','w') as f:
    json.dump(results_v2, f, indent=2)

print("\nSaved lpa_v2_results.json")

# Also need profile means table for reporting
profile_means.to_csv(ROOT/'output/Table5_profile_means_v2.csv')
print("Saved Table5_profile_means_v2.csv")

# Cross-wave
xw = pd.crosstab(data['profile_label_v2'], data['wave']).reindex(LABEL_ORDER)
xw_pct = pd.crosstab(data['profile_label_v2'], data['wave'], normalize='columns').reindex(LABEL_ORDER) * 100
print("\nv2 Cross-wave profile prevalence (%):")
print(xw_pct.round(1).to_string())

from scipy.stats import chi2_contingency
chi2, p, dof, _ = chi2_contingency(xw.values)
n = xw.values.sum()
v = np.sqrt(chi2/(n*min(xw.shape)-1))
print(f"χ²({dof}) = {chi2:.1f}, p = {p:.3g}, V = {v:.3f}")

print("\nDone.")
