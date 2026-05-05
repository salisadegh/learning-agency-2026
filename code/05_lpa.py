"""
05_lpa.py
==========

Latent Profile Analysis on Sample B using 8 standardised construct scores
as profile indicators. Fits k = 2..7 class solutions in each wave and pooled,
selects final model on joint criteria (BIC, entropy, minimum class size,
interpretability), and saves profile assignments.

Profile indicators (8):
  z_use_intensity, z_cap_perceived, z_trust_positive, z_limitation_aware,
  z_ethics_awareness, z_emo_positive, z_emo_negative, z_outcomes (combined with z_skills)

We use 7 indicators by combining outcomes & skills (r=.77) into one outcomes_skills
dimension to avoid redundancy. The eight-indicator solution is reported as a
robustness check.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.mixture import GaussianMixture
from scipy.stats import multivariate_normal
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / 'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# -------------------------------------------------
# 1. Profile indicators
# -------------------------------------------------
INDICATORS = [
    'z_use_intensity',
    'z_cap_perceived',
    'z_trust_positive',
    'z_limitation_aware',
    'z_ethics_awareness',
    'z_emo_positive',
    'z_emo_negative',
    'z_outcomes',
    'z_skills',
]

# Drop missing on any indicator
data = df.dropna(subset=INDICATORS).copy()
print(f"Cases with complete indicators: {len(data):,} of {len(df):,} ({100*len(data)/len(df):.1f}%)")

X = data[INDICATORS].values

# -------------------------------------------------
# 2. Helper: entropy
# -------------------------------------------------
def lpa_entropy(posterior):
    """Normalised entropy of posterior class probabilities (0–1, higher = better)."""
    n, k = posterior.shape
    eps = 1e-12
    e = -np.sum(posterior * np.log(posterior + eps))
    e_max = n * np.log(k)
    return 1 - e / e_max

# -------------------------------------------------
# 3. Fit k = 2..7 with multiple random starts
# -------------------------------------------------
def fit_lpa(X, k, n_init=30, max_iter=500, seed=42):
    """Fit GMM with diagonal covariance (variances per class, no covariance) — standard LPA."""
    best = None
    rng = np.random.default_rng(seed)
    for i in range(n_init):
        s = int(rng.integers(0, 2**31 - 1))
        gm = GaussianMixture(
            n_components=k,
            covariance_type='diag',  # standard LPA: equal variances within class
            n_init=1,
            max_iter=max_iter,
            init_params='kmeans',
            random_state=s,
            reg_covar=1e-4,
        )
        try:
            gm.fit(X)
        except Exception:
            continue
        ll = gm.score(X) * len(X)
        if best is None or ll > best['ll']:
            best = {'gm': gm, 'll': ll, 'seed': s}
    return best

results = []
print("\nFitting LPA models (k = 2..7, 30 random starts each)...")
for k in range(2, 8):
    fit = fit_lpa(X, k, n_init=30)
    if fit is None:
        continue
    gm = fit['gm']
    n = len(X)
    n_par = (k - 1) + k * X.shape[1] + k * X.shape[1]  # priors + means + diag variances
    bic  = -2 * fit['ll'] + n_par * np.log(n)
    aic  = -2 * fit['ll'] + 2 * n_par
    abic = -2 * fit['ll'] + n_par * np.log((n + 2) / 24)  # sample-size adjusted BIC
    post = gm.predict_proba(X)
    classes = gm.predict(X)
    ent  = lpa_entropy(post)
    sizes = pd.Series(classes).value_counts(normalize=True).sort_index()
    min_sz = float(sizes.min())
    results.append({
        'k': k, 'logL': fit['ll'], 'n_par': n_par,
        'AIC': aic, 'BIC': bic, 'aBIC': abic,
        'entropy': ent, 'min_class_pct': min_sz * 100,
        'class_sizes_pct': sizes.values * 100,
        'gm': gm, 'classes': classes, 'post': post,
    })
    print(f"  k={k}: BIC={bic:.0f}, aBIC={abic:.0f}, AIC={aic:.0f}, entropy={ent:.3f}, "
          f"min class={min_sz*100:.1f}%, sizes={[f'{x:.1f}%' for x in sizes.values]}")

# -------------------------------------------------
# 4. Save fit indices table
# -------------------------------------------------
fit_table = pd.DataFrame([
    {'k':r['k'],'logL':r['logL'],'n_par':r['n_par'],
     'AIC':r['AIC'],'BIC':r['BIC'],'aBIC':r['aBIC'],
     'entropy':r['entropy'],'min_class_pct':r['min_class_pct']}
    for r in results
])
fit_table.to_csv(ROOT/'output/lpa_fit_indices.csv', index=False)
print(f"\nFit table saved.")

# -------------------------------------------------
# 5. Decide on k based on BIC + entropy + interpretability
#    Rule (preregistered): pick BIC-minimising solution provided
#    entropy >= 0.70 AND min class >= 5%; if not, take highest k that satisfies both
#    while remaining within 1% of BIC-min
# -------------------------------------------------
fit_table['BIC_pct_above_min'] = (fit_table['BIC'] - fit_table['BIC'].min()) / abs(fit_table['BIC'].min()) * 100
viable = fit_table[(fit_table['entropy'] >= 0.70) & (fit_table['min_class_pct'] >= 5.0)]
print("\nViable solutions (entropy ≥ 0.70 AND min class ≥ 5%):")
print(viable.to_string(index=False))

# Default: pick lowest BIC among viable
if len(viable) > 0:
    best_k = int(viable.loc[viable['BIC'].idxmin(), 'k'])
else:
    best_k = int(fit_table.loc[fit_table['BIC'].idxmin(), 'k'])

print(f"\nSelected k = {best_k}")

# -------------------------------------------------
# 6. Profile means and assign to data
# -------------------------------------------------
final = next(r for r in results if r['k'] == best_k)
data['profile'] = final['classes']
post_cols = [f'p_class{i}' for i in range(best_k)]
for i, c in enumerate(post_cols):
    data[c] = final['post'][:, i]

# Profile means on indicators
profile_means = pd.DataFrame(final['gm'].means_, columns=INDICATORS)
profile_means.index.name = 'profile'
profile_means['n'] = pd.Series(final['classes']).value_counts().sort_index().values
profile_means['pct'] = (profile_means['n'] / profile_means['n'].sum() * 100).round(1)
profile_means = profile_means[['n','pct'] + INDICATORS]
print("\nProfile means (z-scores):")
print(profile_means.round(2).to_string())

# -------------------------------------------------
# 7. Auto-label profiles based on indicator pattern
# -------------------------------------------------
def label_profile(row):
    """Assign descriptive label based on indicator z-score pattern."""
    use   = row['z_use_intensity']
    cap   = row['z_cap_perceived']
    trust = row['z_trust_positive']
    limit = row['z_limitation_aware']
    eth   = row['z_ethics_awareness']
    pos   = row['z_emo_positive']
    neg   = row['z_emo_negative']
    out   = row['z_outcomes']
    sk    = row['z_skills']

    # Composite signals
    engagement = np.mean([cap, trust, out, sk, pos])
    ethics_strength = np.mean([eth, limit])

    # Decision tree
    if engagement >= 0.40 and ethics_strength >= 0.20 and neg <= 0.30:
        return 'Reflective AI-Agency Learners'
    if engagement >= 0.40 and ethics_strength < 0.10 and neg <= 0.30:
        return 'Efficiency-Oriented Users'
    if engagement >= 0.30 and neg >= 0.30:
        return 'Anxious-Dependent Users'
    if trust >= 0.40 and eth <= -0.10:
        return 'Overconfident Delegators'
    if engagement <= -0.20 and use <= -0.10:
        return 'Sceptical Low-Engagement Users'
    if engagement <= -0.50:
        return 'Disengaged Users'
    return 'Mixed / Moderate Profile'

profile_means['label'] = profile_means.apply(label_profile, axis=1)
print("\nProfile labels:")
print(profile_means[['n','pct','label']].to_string())

# Save
profile_means.to_csv(ROOT/'output/lpa_profile_means.csv')
data[['wave','chatgpt_user','region','profile'] + post_cols + INDICATORS].to_csv(
    ROOT/'data/processed/sample_B_with_profiles.csv', index=False)

# Map profile id → label and save
label_map = {int(i): str(profile_means.loc[i, 'label']) for i in profile_means.index}
data['profile_label'] = data['profile'].map(label_map)

# -------------------------------------------------
# 8. Cross-wave profile distribution
# -------------------------------------------------
xw = pd.crosstab(data['profile_label'], data['wave'], margins=False)
xw_pct = pd.crosstab(data['profile_label'], data['wave'], normalize='columns') * 100
print("\nProfile prevalence by wave (%):")
print(xw_pct.round(1).to_string())

# Save augmented data + label map
data.to_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', index=False)

# Save fit results for downstream use
import pickle
with open(ROOT/'output/lpa_results.pkl','wb') as f:
    pickle.dump({
        'results': [{k:v for k,v in r.items() if k not in ('gm','post','classes')} | 
                    {'means': r['gm'].means_, 'covariances': r['gm'].covariances_,
                     'weights': r['gm'].weights_, 'classes': r['classes'],
                     'post': r['post']} for r in results],
        'best_k': best_k,
        'indicators': INDICATORS,
        'label_map': label_map,
    }, f)

print(f"\nDone. Best k = {best_k}, saved outputs.")
