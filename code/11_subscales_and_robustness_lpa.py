"""
11_subscales_and_robustness_lpa.py
=====================================
Address the construct-validity critique by:

1. Decomposing Ethical-Regulatory Awareness into 4 sub-dimensions:
   - regulation_endorsement (Q21a-d)
   - integrity_concern (Q22a-d)
   - privacy_social_concern (Q22f, Q22h, Q22j)
   - responsible_use_norms (Q23a-d)

2. Decomposing Perceived AI Capability into 2 facets:
   - capability_linguistic (Q19a-c)
   - capability_information (Q19d-g)
   - capability_learning (Q19h-j)

3. Decomposing Skills Development into:
   - skills_communication (Q28a-g)
   - skills_cognitive (Q29a-f)
   - skills_digital (Q28h-i, Q29g-i)

4. Compute Cronbach alpha for each subscale (typically much higher fit
   when measured this way) and a CFA on the subscale level.

5. Re-run LPA using subscale scores as a robustness check.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# -------------------------------------------------
# Define subscales
# -------------------------------------------------
SUBSCALES = {
    # Ethical-Regulatory Awareness sub-dimensions
    'reg_endorsement':       ['Q21a','Q21b','Q21c','Q21d'],
    'integrity_concern':     ['Q22a','Q22b','Q22c','Q22d'],
    'privacy_social_concern':['Q22f','Q22h','Q22j'],
    'responsible_norms':     ['Q23a','Q23b','Q23c','Q23d'],
    # Capability facets
    'cap_linguistic':        ['Q19a','Q19b','Q19c'],
    'cap_information':       ['Q19d','Q19e','Q19f','Q19g'],
    'cap_learning':          ['Q19h','Q19i','Q19j'],
    # Skills facets
    'skills_communication':  ['Q28a','Q28b','Q28c','Q28d','Q28e','Q28f','Q28g'],
    'skills_cognitive':      ['Q29a','Q29b','Q29c','Q29d','Q29e','Q29f'],
    'skills_digital':        ['Q28h','Q28i','Q29g','Q29h','Q29i','Q27j'],
}

LABELS = {
    'reg_endorsement':       'Regulation endorsement',
    'integrity_concern':     'Academic integrity concern',
    'privacy_social_concern':'Privacy & social concern',
    'responsible_norms':     'Responsible-use norms',
    'cap_linguistic':        'Capability — linguistic',
    'cap_information':       'Capability — information quality',
    'cap_learning':          'Capability — learning facilitation',
    'skills_communication':  'Skills — communication',
    'skills_cognitive':      'Skills — cognitive',
    'skills_digital':        'Skills — digital/AI literacy',
}

def cronbach_alpha(data, items):
    """Cronbach's alpha on complete-case data."""
    X = data[items].dropna()
    if len(X) < 5 or X.shape[1] < 2: return np.nan
    k = X.shape[1]
    item_var = X.var(axis=0, ddof=1).sum()
    total_var = X.sum(axis=1).var(ddof=1)
    if total_var <= 0: return np.nan
    return float((k / (k - 1)) * (1 - item_var / total_var))

def construct_mean(row, items, min_prop=0.5):
    vals = pd.to_numeric(row[items], errors='coerce')
    n_valid = vals.notna().sum()
    if n_valid / len(items) < min_prop:
        return np.nan
    return vals.mean()

# Compute scores and reliability
print("\n--- Subscale reliability ---")
sub_results = {}
for name, items in SUBSCALES.items():
    items_in = [c for c in items if c in df.columns]
    df[name] = df.apply(lambda r: construct_mean(r, items_in), axis=1)
    a = cronbach_alpha(df, items_in)
    n_ok = df[name].notna().sum()
    sub_results[name] = {
        'label': LABELS[name],
        'items': items_in,
        'n_items': len(items_in),
        'alpha': a,
        'n_with_score': int(n_ok),
        'mean': float(df[name].mean()),
        'sd': float(df[name].std()),
    }
    print(f"  {LABELS[name]:38s} ({len(items_in)} items): α = {a:.3f}, n = {n_ok:,}")

# Standardise within wave
for name in SUBSCALES.keys():
    z_col = f'z_{name}'
    df[z_col] = np.nan
    for w in [1, 2]:
        idx = df['wave'] == w
        m = df.loc[idx, name].mean()
        s = df.loc[idx, name].std()
        if s and s > 0:
            df.loc[idx, z_col] = (df.loc[idx, name] - m) / s

# Save subscale scores
df.to_csv(ROOT/'data/processed/sample_B_with_subscales.csv', index=False)
print(f"\nSaved sample_B_with_subscales.csv")

with open(ROOT/'output/subscales.json','w') as f:
    json.dump(sub_results, f, indent=2)

# -------------------------------------------------
# CFA on the subscale level
# (Subscales as indicators of higher-order Ethics/Capability/Skills)
# -------------------------------------------------
import semopy

print("\n--- Higher-order CFA on subscale indicators ---")
cfa_results = {}

# Ethics: 4 subscales as indicators of higher-order Ethics
print("\n  Ethics (4 subscales):")
ethics_data = df[['z_reg_endorsement','z_integrity_concern','z_privacy_social_concern','z_responsible_norms']].dropna()
if len(ethics_data) > 50:
    ethics_data_sub = ethics_data.sample(n=min(8000, len(ethics_data)), random_state=42)
    m = semopy.Model('F =~ z_reg_endorsement + z_integrity_concern + z_privacy_social_concern + z_responsible_norms')
    try:
        m.fit(ethics_data_sub, obj='MLW')
        stats = semopy.calc_stats(m).T.iloc[:,0]
        cfa_results['ethics_subscale'] = {
            'CFI': float(stats.get('CFI', np.nan)),
            'TLI': float(stats.get('TLI', np.nan)),
            'RMSEA': float(stats.get('RMSEA', np.nan)),
            'n': len(ethics_data_sub),
        }
        print(f"    CFI = {cfa_results['ethics_subscale']['CFI']:.3f}, "
              f"TLI = {cfa_results['ethics_subscale']['TLI']:.3f}, "
              f"RMSEA = {cfa_results['ethics_subscale']['RMSEA']:.3f}")
    except Exception as e:
        print(f"    Failed: {e}")

# Capability: 3 subscales
print("\n  Capability (3 subscales):")
cap_data = df[['z_cap_linguistic','z_cap_information','z_cap_learning']].dropna()
if len(cap_data) > 50:
    cap_data_sub = cap_data.sample(n=min(8000, len(cap_data)), random_state=42)
    m = semopy.Model('F =~ z_cap_linguistic + z_cap_information + z_cap_learning')
    try:
        m.fit(cap_data_sub, obj='MLW')
        stats = semopy.calc_stats(m).T.iloc[:,0]
        cfa_results['capability_subscale'] = {
            'CFI': float(stats.get('CFI', np.nan)),
            'TLI': float(stats.get('TLI', np.nan)),
            'RMSEA': float(stats.get('RMSEA', np.nan)),
            'n': len(cap_data_sub),
        }
        print(f"    CFI = {cfa_results['capability_subscale']['CFI']:.3f}, "
              f"TLI = {cfa_results['capability_subscale']['TLI']:.3f}, "
              f"RMSEA = {cfa_results['capability_subscale']['RMSEA']:.3f}")
    except Exception as e:
        print(f"    Failed: {e}")

# Skills: 3 subscales
print("\n  Skills (3 subscales):")
sk_data = df[['z_skills_communication','z_skills_cognitive','z_skills_digital']].dropna()
if len(sk_data) > 50:
    sk_data_sub = sk_data.sample(n=min(8000, len(sk_data)), random_state=42)
    m = semopy.Model('F =~ z_skills_communication + z_skills_cognitive + z_skills_digital')
    try:
        m.fit(sk_data_sub, obj='MLW')
        stats = semopy.calc_stats(m).T.iloc[:,0]
        cfa_results['skills_subscale'] = {
            'CFI': float(stats.get('CFI', np.nan)),
            'TLI': float(stats.get('TLI', np.nan)),
            'RMSEA': float(stats.get('RMSEA', np.nan)),
            'n': len(sk_data_sub),
        }
        print(f"    CFI = {cfa_results['skills_subscale']['CFI']:.3f}, "
              f"TLI = {cfa_results['skills_subscale']['TLI']:.3f}, "
              f"RMSEA = {cfa_results['skills_subscale']['RMSEA']:.3f}")
    except Exception as e:
        print(f"    Failed: {e}")

with open(ROOT/'output/cfa_subscales.json','w') as f:
    json.dump(cfa_results, f, indent=2)

# -------------------------------------------------
# Robustness LPA using subscales
# Replace ethics_awareness with 4 ethics subscales (and remove ethics_awareness)
# This addresses the multidimensionality critique directly.
# Use NEW indicator set (no outcomes/skills inside LPA — fix circularity).
# -------------------------------------------------
INDICATORS_SUBSCALE = [
    'z_use_intensity',
    'z_cap_perceived',
    'z_trust_positive',
    'z_limitation_aware',
    # Ethics -> 4 subscales:
    'z_reg_endorsement',
    'z_integrity_concern',
    'z_privacy_social_concern',
    'z_responsible_norms',
    'z_emo_positive',
    'z_emo_negative',
]

print("\n--- Robustness LPA using subscale-based ethics indicators ---")
data_sub = df.dropna(subset=INDICATORS_SUBSCALE).copy()
print(f"Cases: {len(data_sub):,}")

X = data_sub[INDICATORS_SUBSCALE].values
from sklearn.mixture import GaussianMixture

def fit_lpa(X, k, n_init=50, seed_start=42):
    best = None
    rng = np.random.default_rng(seed_start)
    for i in range(n_init):
        s = int(rng.integers(0, 2**31 - 1))
        gm = GaussianMixture(n_components=k, covariance_type='diag', n_init=1,
                             max_iter=500, init_params='kmeans', random_state=s, reg_covar=1e-4)
        try:
            gm.fit(X)
        except Exception:
            continue
        ll = gm.score(X) * len(X)
        if best is None or ll > best['ll']:
            best = {'gm': gm, 'll': ll, 'seed': s}
    return best

print("Fitting k=2..7...")
fit_indices_sub = []
for k in range(2, 8):
    fit = fit_lpa(X, k, n_init=50)
    if fit is None: continue
    n = len(X); n_par = (k-1) + k*X.shape[1] + k*X.shape[1]
    bic = -2*fit['ll'] + n_par*np.log(n)
    abic = -2*fit['ll'] + n_par*np.log((n+2)/24)
    classes = fit['gm'].predict(X)
    post = fit['gm'].predict_proba(X)
    ent = 1 - (-np.sum(post * np.log(post + 1e-12)) / (n * np.log(k)))
    sizes = pd.Series(classes).value_counts(normalize=True).sort_index().values * 100
    fit_indices_sub.append({'k': k, 'logL': fit['ll'], 'BIC': bic, 'aBIC': abic,
                             'entropy': ent, 'min_class_pct': float(sizes.min()),
                             'sizes': sizes.tolist()})
    print(f"  k={k}: BIC={bic:.0f}, aBIC={abic:.0f}, ent={ent:.3f}, "
          f"min={sizes.min():.1f}%, sizes={[f'{x:.1f}%' for x in sizes]}")

# Save
with open(ROOT/'output/lpa_subscale_robustness.json','w') as f:
    json.dump({'indicators': INDICATORS_SUBSCALE, 'fit_indices': fit_indices_sub}, f, indent=2)

# Take k=5 for comparison
fit5 = fit_lpa(X, 5, n_init=100)
classes_sub = fit5['gm'].predict(X)
data_sub['profile_subscale'] = classes_sub
sub_means = data_sub.groupby('profile_subscale')[INDICATORS_SUBSCALE].mean()
print("\n5-class solution with subscale indicators (means):")
print(sub_means.round(2).to_string())

# Compare to original 5-class solution via ARI
# Need to merge with original profile column
orig = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
data_sub = data_sub.reset_index(drop=True)
# Match by row index — both data_sub and orig come from same source filtered slightly differently
# Build a key: use_intensity + cap_perceived as floats matching
common_idx = data_sub.merge(
    orig[['z_use_intensity','z_cap_perceived','z_trust_positive','profile']].drop_duplicates(),
    on=['z_use_intensity','z_cap_perceived','z_trust_positive'], how='inner'
)
if len(common_idx) > 1000:
    from sklearn.metrics import adjusted_rand_score
    ari = adjusted_rand_score(common_idx['profile_subscale'], common_idx['profile'])
    print(f"\nARI (subscale-LPA vs original-LPA): {ari:.3f} (n matched = {len(common_idx):,})")
    cfa_results['ari_subscale_vs_original'] = float(ari)
    with open(ROOT/'output/cfa_subscales.json','w') as f:
        json.dump(cfa_results, f, indent=2)

print("\nDone.")
