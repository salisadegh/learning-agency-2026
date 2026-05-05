"""
03_construct_scores.py
=======================

Computes construct scores for the AI-Mediated Learning Agency model on Sample B.
For each construct, items are first reverse-coded where required (only emo_negative
items enter with their original direction; they will be subtracted in the agency
composite), then averaged within respondent (treating mean-of-available items as
the construct score, requires at least 50% of items present), then standardised
within wave.

Outputs:
  - data/processed/sample_B_with_scores.csv
"""
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / 'data/processed/analytic_users.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# -------------------------------------------------
# 1. Construct definitions
# -------------------------------------------------
CONSTRUCTS = {
    'use_intensity':    ['Q15'] + [f'Q18{L}' for L in 'abcdefghijkl'],
    'cap_perceived':    [f'Q19{L}' for L in 'abcdefghij'],
    'trust_positive':   ['Q24a', 'Q24d', 'Q24e', 'Q24f', 'Q24g'],
    'limitation_aware': ['Q22e'],   # single item, used as moderator
    'ethics_awareness': [f'Q21{L}' for L in 'abcd'] +
                        ['Q22a','Q22b','Q22c','Q22d','Q22f','Q22h','Q22j'] +
                        [f'Q23{L}' for L in 'abcd'],
    'emo_positive':     ['Q32b','Q32e','Q32g','Q32h','Q32i','Q32l','Q32m'],
    'emo_negative':     ['Q32a','Q32c','Q32d','Q32f','Q32j','Q32n','Q32o'],
    'outcomes':         [f'Q26{L}' for L in 'abcdefghij'] +
                        [f'Q27{L}' for L in 'abcdefghi'],
    'skills':           ['Q27j'] +
                        [f'Q28{L}' for L in 'abcdefghi'] +
                        [f'Q29{L}' for L in 'abcdefghi'],
}

# -------------------------------------------------
# 2. Compute mean scores with min 50% items present
# -------------------------------------------------
def construct_mean(row, items, min_prop=0.5):
    vals = pd.to_numeric(row[items], errors='coerce')
    n_valid = vals.notna().sum()
    if n_valid / len(items) < min_prop:
        return np.nan
    return vals.mean()

for name, items in CONSTRUCTS.items():
    items_in = [c for c in items if c in df.columns]
    df[name] = df.apply(lambda r: construct_mean(r, items_in), axis=1)
    n_ok = df[name].notna().sum()
    print(f"  {name:18s}: {len(items_in):2d} items, n with score = {n_ok:,} ({100*n_ok/len(df):.1f}%), "
          f"mean={df[name].mean():.2f}, sd={df[name].std():.2f}")

# -------------------------------------------------
# 3. Standardise within wave
# -------------------------------------------------
for name in CONSTRUCTS.keys():
    z_col = f'z_{name}'
    df[z_col] = np.nan
    for w in [1, 2]:
        idx = df['wave'] == w
        m = df.loc[idx, name].mean()
        s = df.loc[idx, name].std()
        if s and s > 0:
            df.loc[idx, z_col] = (df.loc[idx, name] - m) / s

# -------------------------------------------------
# 4. AI-Mediated Learning Agency composite (default specification)
#    Equal-weighted average of 8 z-scored construct scores, with emo_negative subtracted
# -------------------------------------------------
agency_cols = ['z_use_intensity','z_cap_perceived','z_trust_positive','z_limitation_aware',
               'z_ethics_awareness','z_emo_positive','z_outcomes','z_skills']
df['agency'] = df[agency_cols].mean(axis=1) - (1/8) * df['z_emo_negative']
# Standardise agency itself
for w in [1,2]:
    idx = df['wave'] == w
    df.loc[idx, 'z_agency'] = (df.loc[idx, 'agency'] - df.loc[idx, 'agency'].mean()) / df.loc[idx, 'agency'].std()

# -------------------------------------------------
# 5. Save
# -------------------------------------------------
out = ROOT / 'data/processed/sample_B_with_scores.csv'
df.to_csv(out, index=False)
print(f"\nWrote {out}")
print(f"Shape: {df.shape}")
print(f"\nConstruct scores correlation (Sample B, Wave 1+2 pooled):")
print(df[list(CONSTRUCTS.keys()) + ['agency']].corr().round(2).to_string())
