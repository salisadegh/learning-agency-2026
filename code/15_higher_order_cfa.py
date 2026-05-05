"""
15_higher_order_cfa.py
=======================
For each multi-faceted composite (Ethics, Capability, Skills), fit:

  Model A: Single-factor CFA (the v3 Table 2 baseline; expected mediocre fit)
  Model B: Correlated-factors CFA (multiple correlated first-order factors)
  Model C: Higher-order CFA (multiple first-order factors → one second-order)
  Model D: Bifactor CFA (general factor + uncorrelated specific factors)

The hypothesis is that Models B/C/D fit the data substantially better than A,
which would empirically justify treating these composites as hierarchical
constructs with a defensible higher-order common factor — the very thing that
warrants composite scoring at the indicator level.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import semopy
import json
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# Define item sets per composite
ETHICS_FACETS = {
    'reg':       ['Q21a','Q21b','Q21c','Q21d'],
    'integrity': ['Q22a','Q22b','Q22c','Q22d'],
    'privacy':   ['Q22f','Q22h','Q22j'],
    'norms':     ['Q23a','Q23b','Q23c','Q23d'],
}
CAPABILITY_FACETS = {
    'ling':  ['Q19a','Q19b','Q19c'],
    'info':  ['Q19d','Q19e','Q19f','Q19g'],
    'learn': ['Q19h','Q19i','Q19j'],
}
SKILLS_FACETS = {
    'comm':    ['Q28a','Q28b','Q28c','Q28d','Q28e','Q28f','Q28g'],
    'cog':     ['Q29a','Q29b','Q29c','Q29d','Q29e','Q29f'],
    'digital': ['Q28h','Q28i','Q29g','Q29h','Q29i','Q27j'],
}

def numeric_subset(df, items):
    out = pd.DataFrame()
    for c in items:
        if c in df.columns:
            out[c] = pd.to_numeric(df[c], errors='coerce')
    return out.dropna()

def fit_and_extract(model_str, data, label):
    """Fit a SEM model, extract CFI/TLI/RMSEA/SRMR/χ²/df."""
    try:
        m = semopy.Model(model_str)
        m.fit(data, obj='MLW')
        stats = semopy.calc_stats(m).T.iloc[:, 0]
        return {
            'model': label,
            'CFI':   float(stats.get('CFI', np.nan)),
            'TLI':   float(stats.get('TLI', np.nan)),
            'RMSEA': float(stats.get('RMSEA', np.nan)),
            'SRMR':  float(stats.get('SRMR', np.nan)),
            'chi2':  float(stats.get('chi2', np.nan)),
            'df':    float(stats.get('DoF', np.nan)),
            'n':     len(data),
        }
    except Exception as e:
        return {'model': label, 'error': str(e), 'n': len(data)}

def model_string_one_factor(facets, factor_name='F'):
    """All items load on one factor."""
    items = sum(facets.values(), [])
    return f"{factor_name} =~ " + " + ".join(items)

def model_string_correlated(facets):
    """Each facet is its own factor; factors freely correlated."""
    return "\n".join([f"{k.upper()} =~ " + " + ".join(v) for k, v in facets.items()])

def model_string_higher_order(facets, second='G'):
    """First-order facets; second-order general factor."""
    parts = [f"{k.upper()} =~ " + " + ".join(v) for k, v in facets.items()]
    parts.append(f"{second} =~ " + " + ".join(k.upper() for k in facets.keys()))
    return "\n".join(parts)

def model_string_bifactor(facets, general='G'):
    """General factor on all items + uncorrelated facet factors on subsets."""
    items = sum(facets.values(), [])
    parts = [f"{general} =~ " + " + ".join(items)]
    for k, v in facets.items():
        parts.append(f"{k.upper()} =~ " + " + ".join(v))
    # Constrain general and facet factors to be uncorrelated
    facet_names = [k.upper() for k in facets.keys()]
    for fn in facet_names:
        parts.append(f"{general} ~~ 0*{fn}")
    for i, fn1 in enumerate(facet_names):
        for fn2 in facet_names[i+1:]:
            parts.append(f"{fn1} ~~ 0*{fn2}")
    return "\n".join(parts)

# Subsample for computational feasibility (CFA on 8000 cases)
def subsample(data, n_max=8000, seed=42):
    if len(data) <= n_max:
        return data
    return data.sample(n=n_max, random_state=seed)

# Run all four models per composite
results_all = {}
for cname, facets in [('Ethics', ETHICS_FACETS),
                      ('Capability', CAPABILITY_FACETS),
                      ('Skills', SKILLS_FACETS)]:
    print(f"\n{'='*70}")
    print(f"COMPOSITE: {cname}")
    print('='*70)
    items = sum(facets.values(), [])
    data_full = numeric_subset(df, items)
    print(f"  Complete cases: {len(data_full):,}")
    data = subsample(data_full, 8000)
    print(f"  Subsampled: {len(data):,}")

    composite_results = []

    # A. Single-factor (baseline)
    print(f"\n  Model A — single-factor:")
    s = model_string_one_factor(facets)
    r = fit_and_extract(s, data, 'A_single_factor')
    composite_results.append(r)
    if 'error' not in r:
        print(f"    CFI={r['CFI']:.3f}, TLI={r['TLI']:.3f}, RMSEA={r['RMSEA']:.3f}, SRMR={r['SRMR']:.3f}")
    else:
        print(f"    Error: {r['error'][:100]}")

    # B. Correlated factors
    print(f"\n  Model B — correlated factors (first-order):")
    s = model_string_correlated(facets)
    r = fit_and_extract(s, data, 'B_correlated_factors')
    composite_results.append(r)
    if 'error' not in r:
        print(f"    CFI={r['CFI']:.3f}, TLI={r['TLI']:.3f}, RMSEA={r['RMSEA']:.3f}, SRMR={r['SRMR']:.3f}")
    else:
        print(f"    Error: {r['error'][:100]}")

    # C. Higher-order
    print(f"\n  Model C — higher-order (second-order general factor):")
    s = model_string_higher_order(facets)
    r = fit_and_extract(s, data, 'C_higher_order')
    composite_results.append(r)
    if 'error' not in r:
        print(f"    CFI={r['CFI']:.3f}, TLI={r['TLI']:.3f}, RMSEA={r['RMSEA']:.3f}, SRMR={r['SRMR']:.3f}")
    else:
        print(f"    Error: {r['error'][:100]}")

    # D. Bifactor
    print(f"\n  Model D — bifactor (general + specific):")
    s = model_string_bifactor(facets)
    r = fit_and_extract(s, data, 'D_bifactor')
    composite_results.append(r)
    if 'error' not in r:
        print(f"    CFI={r['CFI']:.3f}, TLI={r['TLI']:.3f}, RMSEA={r['RMSEA']:.3f}, SRMR={r['SRMR']:.3f}")
    else:
        print(f"    Error: {r['error'][:100]}")

    results_all[cname] = composite_results

# Save
with open(ROOT/'output/v4_higher_order_cfa.json','w') as f:
    json.dump(results_all, f, indent=2)
print(f"\nSaved v4_higher_order_cfa.json")
print("\nDone.")
