"""
10_lpa_robustness.py
=====================
Comprehensive robustness checks for the 5-profile LPA solution:

A. 200 random starts (vs original 30) — confirm replicability
B. Average posterior probabilities per class — measure assignment confidence
C. Classification uncertainty
D. Per-wave LPA (Wave 1 alone, Wave 2 alone) — check structural recoverability
E. Per-region LPA — check geographic invariance
F. Adjusted Rand Index for profile recoverability
G. Profile-mean correlations across subgroups
"""
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score
from scipy.optimize import linear_sum_assignment
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
print(f"Loaded: {df.shape}")

# Load full sample with scores (for re-fits)
data_full = pd.read_csv(ROOT/'data/processed/sample_B_with_scores.csv', low_memory=False)

# IMPORTANT: drop outcomes & skills from indicators to address circularity (H2 critique)
# We keep them as DISTAL outcomes for validation, NOT inside LPA.
INDICATORS_NEW = [
    'z_use_intensity',
    'z_cap_perceived',
    'z_trust_positive',
    'z_limitation_aware',
    'z_ethics_awareness',
    'z_emo_positive',
    'z_emo_negative',
]
INDICATORS_OLD = INDICATORS_NEW + ['z_outcomes', 'z_skills']  # original

# Use OLD indicator set for the robustness reproduction
data_lpa = data_full.dropna(subset=INDICATORS_OLD).copy()
X = data_lpa[INDICATORS_OLD].values
print(f"Cases for LPA: {len(data_lpa):,}")

# Helper: fit and pick best of n_init starts
def fit_lpa(X, k, n_init=200, seed_start=42):
    best = None
    rng = np.random.default_rng(seed_start)
    for i in range(n_init):
        s = int(rng.integers(0, 2**31 - 1))
        gm = GaussianMixture(
            n_components=k, covariance_type='diag',
            n_init=1, max_iter=500, init_params='kmeans',
            random_state=s, reg_covar=1e-4,
        )
        try:
            gm.fit(X)
        except Exception:
            continue
        ll = gm.score(X) * len(X)
        if best is None or ll > best['ll']:
            best = {'gm': gm, 'll': ll, 'seed': s, 'iter': i}
    return best

def class_size_pct(classes):
    return pd.Series(classes).value_counts(normalize=True).sort_index().values * 100

def entropy_norm(post):
    n, k = post.shape
    e = -np.sum(post * np.log(post + 1e-12))
    return 1 - e / (n * np.log(k))

# =============================================================
# A. 200 random starts replicability
# =============================================================
print("\n=== A. 200 random starts for k=5 (replicability) ===")
best5 = fit_lpa(X, 5, n_init=200, seed_start=42)
print(f"Best log-L from 200 starts: {best5['ll']:.0f} (winning seed iter {best5['iter']})")
classes_main = best5['gm'].predict(X)
post_main = best5['gm'].predict_proba(X)
sizes_main = class_size_pct(classes_main)
print(f"Class sizes: {[f'{x:.1f}%' for x in sizes_main]}")
print(f"Entropy: {entropy_norm(post_main):.3f}")

# Run k=5 from 50 different seeds; how often is the same solution found?
print("\nReplicability of k=5 across 50 independent runs (each with 5 starts):")
solutions_seen = []
rng = np.random.default_rng(99)
for run in range(50):
    seeds = rng.integers(0, 2**31-1, size=5)
    best_local = None
    for s in seeds:
        gm = GaussianMixture(n_components=5, covariance_type='diag', n_init=1, max_iter=500,
                             init_params='kmeans', random_state=int(s), reg_covar=1e-4)
        gm.fit(X)
        ll = gm.score(X) * len(X)
        if best_local is None or ll > best_local['ll']:
            best_local = {'ll': ll, 'classes': gm.predict(X)}
    solutions_seen.append(best_local['ll'])

ll_max = max(solutions_seen)
ll_min = min(solutions_seen)
print(f"  log-L range: {ll_min:.1f} to {ll_max:.1f}, range = {ll_max - ll_min:.1f}")
print(f"  Solutions within 1.0 log-L of optimum: {sum(1 for x in solutions_seen if x >= ll_max - 1.0)}/50")
print(f"  Solutions within 10 log-L: {sum(1 for x in solutions_seen if x >= ll_max - 10)}/50")

# =============================================================
# B. Average posterior probabilities per class (assignment confidence)
# =============================================================
print("\n=== B. Average posterior probabilities per class (diagonal of avg posterior matrix) ===")
# For each class c, average posterior P(c) for cases assigned to class c
avg_post_diag = []
for c in range(5):
    in_c = (classes_main == c)
    if in_c.sum() == 0:
        avg_post_diag.append(np.nan)
        continue
    avg_post_diag.append(float(post_main[in_c, c].mean()))
print(f"  Avg posterior for assigned class: {[f'{x:.3f}' for x in avg_post_diag]}")
print(f"  Min: {min(avg_post_diag):.3f}, Max: {max(avg_post_diag):.3f}")

# =============================================================
# C. Classification uncertainty
# =============================================================
classification_uncertainty = 1 - post_main.max(axis=1)
print("\n=== C. Classification uncertainty ===")
print(f"  Mean: {classification_uncertainty.mean():.3f}")
print(f"  % cases with uncertainty < 0.10: "
      f"{100*(classification_uncertainty < 0.10).mean():.1f}%")
print(f"  % cases with uncertainty < 0.20: "
      f"{100*(classification_uncertainty < 0.20).mean():.1f}%")

# =============================================================
# D. Per-wave LPA (Wave 1 alone, Wave 2 alone)
# =============================================================
print("\n=== D. Per-wave LPA (k=5, 50 starts each) ===")
def fit_subgroup_lpa(data_sub, indicators, k=5, n_init=50):
    Xs = data_sub[indicators].values
    return fit_lpa(Xs, k=k, n_init=n_init), Xs

w1_data = data_lpa[data_lpa['wave'] == 1]
w2_data = data_lpa[data_lpa['wave'] == 2]

best_w1, X_w1 = fit_subgroup_lpa(w1_data, INDICATORS_OLD)
best_w2, X_w2 = fit_subgroup_lpa(w2_data, INDICATORS_OLD)

cls_w1 = best_w1['gm'].predict(X_w1)
cls_w2 = best_w2['gm'].predict(X_w2)
sizes_w1 = class_size_pct(cls_w1)
sizes_w2 = class_size_pct(cls_w2)
print(f"  Wave 1: sizes = {[f'{x:.1f}%' for x in sizes_w1]}, ent = {entropy_norm(best_w1['gm'].predict_proba(X_w1)):.3f}")
print(f"  Wave 2: sizes = {[f'{x:.1f}%' for x in sizes_w2]}, ent = {entropy_norm(best_w2['gm'].predict_proba(X_w2)):.3f}")

# Compare profile means (pooled vs wave-specific) using best Hungarian alignment
def align_means(means_a, means_b):
    """Align two sets of cluster means by minimum cost (max correlation)."""
    cost = np.zeros((len(means_a), len(means_b)))
    for i, ma in enumerate(means_a):
        for j, mb in enumerate(means_b):
            r = np.corrcoef(ma, mb)[0,1]
            cost[i,j] = -r  # maximise correlation = minimise -r
    row_ind, col_ind = linear_sum_assignment(cost)
    aligned_corrs = [-cost[r, c] for r, c in zip(row_ind, col_ind)]
    return col_ind, aligned_corrs

means_pool = best5['gm'].means_
means_w1 = best_w1['gm'].means_
means_w2 = best_w2['gm'].means_
_, corrs_w1 = align_means(means_pool, means_w1)
_, corrs_w2 = align_means(means_pool, means_w2)
print(f"  Profile-mean correlations Pooled→Wave1: {[f'{x:.3f}' for x in sorted(corrs_w1, reverse=True)]}")
print(f"  Profile-mean correlations Pooled→Wave2: {[f'{x:.3f}' for x in sorted(corrs_w2, reverse=True)]}")
print(f"  Mean profile-mean r (Wave1): {np.mean(corrs_w1):.3f}; (Wave2): {np.mean(corrs_w2):.3f}")

# =============================================================
# E. Per-region LPA (Europe, MENA, LAC, Asia, SSA — large enough)
# =============================================================
print("\n=== E. Per-region LPA (k=5, 30 starts each) ===")
region_results = {}
for region in ['Europe', 'Latin America & Caribbean', 'MENA', 'Asia', 'Sub-Saharan Africa']:
    sub = data_lpa[data_lpa['region'] == region]
    if len(sub) < 1000:
        print(f"  {region}: n = {len(sub):,} too small, skipping")
        continue
    best_r, X_r = fit_subgroup_lpa(sub, INDICATORS_OLD, k=5, n_init=30)
    cls_r = best_r['gm'].predict(X_r)
    sizes_r = class_size_pct(cls_r)
    means_r = best_r['gm'].means_
    _, corrs_r = align_means(means_pool, means_r)
    region_results[region] = {
        'n': len(sub),
        'sizes': sizes_r.tolist(),
        'mean_profile_corr': np.mean(corrs_r),
        'all_profile_corrs': sorted(corrs_r, reverse=True),
        'entropy': entropy_norm(best_r['gm'].predict_proba(X_r)),
    }
    print(f"  {region}: n={len(sub):,}, ent={region_results[region]['entropy']:.3f}, "
          f"mean profile r = {region_results[region]['mean_profile_corr']:.3f}, "
          f"sizes = {[f'{x:.1f}%' for x in sizes_r]}")

# =============================================================
# F. Adjusted Rand Index for profile recoverability across subgroups
# =============================================================
print("\n=== F. ARI between pooled solution and per-wave solutions ===")
# For each subgroup, predict pooled-model assignments on subgroup data
# and ARI vs subgroup-fitted solution.
pred_w1_pooled = best5['gm'].predict(X_w1)
ari_w1 = adjusted_rand_score(pred_w1_pooled, cls_w1)
pred_w2_pooled = best5['gm'].predict(X_w2)
ari_w2 = adjusted_rand_score(pred_w2_pooled, cls_w2)
print(f"  ARI (pooled vs Wave1-fitted): {ari_w1:.3f}")
print(f"  ARI (pooled vs Wave2-fitted): {ari_w2:.3f}")

# =============================================================
# G. 5- vs 6-class comparison: what does the 6th class add?
# =============================================================
print("\n=== G. 5 vs 6 class comparison ===")
best6 = fit_lpa(X, 6, n_init=50)
cls6 = best6['gm'].predict(X)
sizes6 = class_size_pct(cls6)
print(f"  6-class sizes: {[f'{x:.1f}%' for x in sizes6]}")
# Crosstab 5x6 to see how 6-class solution splits a 5-class group
ct = pd.crosstab(classes_main, cls6, normalize='index') * 100
print(f"  How 5-class profiles map to 6-class solution (% within row):")
print(ct.round(1).to_string())

# =============================================================
# Save all results
# =============================================================
results = {
    'k5_pooled_200_starts': {
        'log_likelihood': float(best5['ll']),
        'class_sizes_pct': sizes_main.tolist(),
        'entropy': float(entropy_norm(post_main)),
        'avg_posterior_diag': avg_post_diag,
        'mean_classification_uncertainty': float(classification_uncertainty.mean()),
        'pct_uncertainty_under_0.10': float(100*(classification_uncertainty < 0.10).mean()),
        'pct_uncertainty_under_0.20': float(100*(classification_uncertainty < 0.20).mean()),
    },
    'replicability': {
        'log_L_range': float(ll_max - ll_min),
        'within_1_logL': sum(1 for x in solutions_seen if x >= ll_max - 1.0),
        'within_10_logL': sum(1 for x in solutions_seen if x >= ll_max - 10),
    },
    'per_wave': {
        'wave_1': {'n': len(w1_data), 'sizes': sizes_w1.tolist(),
                   'mean_profile_corr_to_pooled': float(np.mean(corrs_w1)),
                   'all_corrs': sorted([float(c) for c in corrs_w1], reverse=True),
                   'ari_to_pooled': float(ari_w1)},
        'wave_2': {'n': len(w2_data), 'sizes': sizes_w2.tolist(),
                   'mean_profile_corr_to_pooled': float(np.mean(corrs_w2)),
                   'all_corrs': sorted([float(c) for c in corrs_w2], reverse=True),
                   'ari_to_pooled': float(ari_w2)},
    },
    'per_region': region_results,
    'comparison_5_vs_6': {
        '6_class_sizes': sizes6.tolist(),
        'mapping_5_to_6': ct.values.tolist(),
    },
}
with open(ROOT/'output/lpa_robustness.json','w') as f:
    json.dump(results, f, indent=2)

print("\nSaved lpa_robustness.json")
print("Done.")
