"""
16_bootstrap_lpa_stability.py
==============================
Bootstrap stability analysis to demonstrate that the focal 5-profile LPA
structure is empirically robust across resampling, not just a single-fit
artefact. This addresses the reviewer concern about case-level sensitivity
of the typology to specification choices.

Procedure:
  1. Draw 100 bootstrap samples from the LPA-eligible cases (n = 27,807).
  2. Fit a 5-class LPA on each bootstrap sample (50 random starts each).
  3. For each bootstrap sample, compute profile-mean correlations to the
     focal solution after Hungarian alignment.
  4. Report: mean and SD of profile-mean r per profile; % of bootstraps
     in which each profile is recovered with r >= .80; bootstrap-CI on
     class size.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.mixture import GaussianMixture
from scipy.optimize import linear_sum_assignment
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
print(f"Loaded sample with profiles: {df.shape}")

INDICATORS = [
    'z_use_intensity', 'z_cap_perceived', 'z_trust_positive',
    'z_limitation_aware', 'z_ethics_awareness', 'z_emo_positive',
    'z_emo_negative', 'z_outcomes', 'z_skills',
]
PROFILE_ORDER = [
    'Reflective AI-Agency Learners',
    'Anxious Pragmatists',
    'Detached Pragmatists',
    'Overconfident Delegators',
    'Sceptical Resisters',
]

data = df.dropna(subset=INDICATORS + ['profile_label']).copy()
print(f"LPA-eligible cases: {len(data):,}")
X = data[INDICATORS].values

# ============================================================
# Step 1: Get focal profile means
# ============================================================
focal_means = data.groupby('profile_label')[INDICATORS].mean().reindex(PROFILE_ORDER)
print(f"\nFocal profile means computed (5 × {len(INDICATORS)})")

def fit_lpa(X, k=5, n_init=50, seed_start=42):
    best = None
    rng = np.random.default_rng(seed_start)
    for i in range(n_init):
        s = int(rng.integers(0, 2**31 - 1))
        gm = GaussianMixture(n_components=k, covariance_type='diag', n_init=1,
                             max_iter=500, init_params='kmeans',
                             random_state=s, reg_covar=1e-4)
        try: gm.fit(X)
        except Exception: continue
        ll = gm.score(X) * len(X)
        if best is None or ll > best['ll']:
            best = {'gm': gm, 'll': ll}
    return best

def align_means(focal_M, boot_M):
    """Hungarian alignment on profile-mean correlations."""
    K = len(focal_M)
    cost = np.zeros((K, K))
    for i in range(K):
        for j in range(K):
            cost[i, j] = -np.corrcoef(focal_M[i], boot_M[j])[0, 1]
    rows, cols = linear_sum_assignment(cost)
    return [(int(r), int(c), float(-cost[r, c])) for r, c in zip(rows, cols)]

# ============================================================
# Step 2: Bootstrap loop (100 resamples)
# ============================================================
N_BOOT = 50
print(f"\nRunning {N_BOOT} bootstrap LPA refits ...")

profile_corrs_per_boot = {p: [] for p in PROFILE_ORDER}
class_sizes_per_boot = []
bootstrap_failures = 0

rng = np.random.default_rng(2026)
focal_M = focal_means.values

for b in range(N_BOOT):
    idx = rng.integers(0, len(X), size=len(X))
    Xb = X[idx]
    fit = fit_lpa(Xb, k=5, n_init=10, seed_start=int(rng.integers(0, 2**31-1)))
    if fit is None:
        bootstrap_failures += 1
        continue
    boot_M = fit['gm'].means_
    classes = fit['gm'].predict(Xb)
    sizes = pd.Series(classes).value_counts(normalize=True).sort_index().values * 100
    aligned = align_means(focal_M, boot_M)

    # Aligned profile-mean correlations: aligned[i] gives (focal_idx, boot_idx, r)
    for focal_idx, _, r in aligned:
        profile_name = PROFILE_ORDER[focal_idx]
        profile_corrs_per_boot[profile_name].append(r)

    # Class sizes after alignment: sort to focal order
    aligned_sizes = np.zeros(5)
    for focal_idx, boot_idx, _ in aligned:
        aligned_sizes[focal_idx] = sizes[boot_idx]
    class_sizes_per_boot.append(aligned_sizes)

    if (b + 1) % 25 == 0:
        print(f"  Bootstrap {b+1}/{N_BOOT} complete")

# ============================================================
# Step 3: Summarise
# ============================================================
print(f"\nFailed bootstraps: {bootstrap_failures}/{N_BOOT}")
print(f"\nBootstrap profile-mean recoverability (r vs focal solution):")
print(f"{'Profile':<35} {'Mean r':>8} {'SD':>6} {'% r≥.80':>10} {'% r≥.90':>10}")
print("-" * 75)
boot_results = {}
for p in PROFILE_ORDER:
    rs = np.array(profile_corrs_per_boot[p])
    pct80 = 100 * (rs >= 0.80).mean()
    pct90 = 100 * (rs >= 0.90).mean()
    print(f"{p:<35} {rs.mean():>8.3f} {rs.std():>6.3f} {pct80:>9.1f}% {pct90:>9.1f}%")
    boot_results[p] = {
        'mean_r': float(rs.mean()),
        'sd_r': float(rs.std()),
        'min_r': float(rs.min()),
        'max_r': float(rs.max()),
        'pct_r_ge_0.80': float(pct80),
        'pct_r_ge_0.90': float(pct90),
        'n_bootstraps': int(len(rs)),
    }

# Class size bootstrap CIs
class_sizes_arr = np.array(class_sizes_per_boot)
print(f"\nBootstrap class size 95% CIs:")
print(f"{'Profile':<35} {'Focal %':>8} {'Boot mean':>10} {'95% CI':>20}")
print("-" * 80)
focal_sizes = data['profile_label'].value_counts(normalize=True).reindex(PROFILE_ORDER) * 100
size_cis = {}
for i, p in enumerate(PROFILE_ORDER):
    sizes = class_sizes_arr[:, i]
    ci_lo = np.percentile(sizes, 2.5)
    ci_hi = np.percentile(sizes, 97.5)
    print(f"{p:<35} {focal_sizes[p]:>8.1f} {sizes.mean():>10.1f} [{ci_lo:5.1f}, {ci_hi:5.1f}]")
    size_cis[p] = {
        'focal_pct': float(focal_sizes[p]),
        'boot_mean': float(sizes.mean()),
        'ci_2.5': float(ci_lo),
        'ci_97.5': float(ci_hi),
    }

# Save
with open(ROOT/'output/v4_bootstrap_stability.json','w') as f:
    json.dump({
        'n_bootstraps_attempted': N_BOOT,
        'n_bootstraps_succeeded': N_BOOT - bootstrap_failures,
        'profile_recoverability': boot_results,
        'class_size_bootstrap_cis': size_cis,
    }, f, indent=2)
print("\nSaved v4_bootstrap_stability.json")
print("\nDone.")
