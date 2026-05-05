"""
06_profile_interpretation.py
=============================

(a) Re-label profiles correctly (manual labels based on inspected means)
(b) Compute profile means by wave (Table 5)
(c) Cross-wave profile prevalence (Table 6) with chi-square + Cramer's V
(d) Profile distribution by region, gender, study level, field
(e) Generate Figure 2 (profile mean plot)
"""
import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency
import json

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', low_memory=False)
print(f"Loaded: {data.shape}")

# Manual labels based on inspected means (preserves preregistered intent)
MANUAL_LABELS = {
    0: 'Overconfident Delegators',
    1: 'Detached Pragmatists',
    2: 'Reflective AI-Agency Learners',
    3: 'Anxious Pragmatists',
    4: 'Sceptical Resisters',
}
data['profile_label'] = data['profile'].map(MANUAL_LABELS)

# Standardised label order (theoretical: Reflective first as reference)
LABEL_ORDER = [
    'Reflective AI-Agency Learners',
    'Overconfident Delegators',
    'Anxious Pragmatists',
    'Detached Pragmatists',
    'Sceptical Resisters',
]

INDICATORS = [
    'z_use_intensity','z_cap_perceived','z_trust_positive','z_limitation_aware',
    'z_ethics_awareness','z_emo_positive','z_emo_negative','z_outcomes','z_skills',
]
INDICATOR_LABELS = {
    'z_use_intensity':    'AI Use\nIntensity',
    'z_cap_perceived':    'Perceived\nCapability',
    'z_trust_positive':   'Trust',
    'z_limitation_aware': 'Limitation\nAwareness',
    'z_ethics_awareness': 'Ethical-Reg.\nAwareness',
    'z_emo_positive':     'Positive\nEmotion',
    'z_emo_negative':     'Negative\nEmotion',
    'z_outcomes':         'Perceived\nOutcomes',
    'z_skills':           'Skills\nDevelopment',
}

# -------------------------------------------------
# Profile means table (Table 5)
# -------------------------------------------------
prof_means = data.groupby('profile_label')[INDICATORS].mean().reindex(LABEL_ORDER)
prof_n = data['profile_label'].value_counts().reindex(LABEL_ORDER)
prof_pct = (prof_n / prof_n.sum() * 100).round(1)
prof_means.insert(0, 'n', prof_n.values)
prof_means.insert(1, 'pct', prof_pct.values)
prof_means.to_csv(ROOT/'output/Table5_profile_means.csv')
print("\nTable 5 — Profile means (Sample B pooled):")
print(prof_means.round(2).to_string())

# -------------------------------------------------
# Cross-wave (Table 6)
# -------------------------------------------------
xw = pd.crosstab(data['profile_label'], data['wave']).reindex(LABEL_ORDER)
xw_pct = pd.crosstab(data['profile_label'], data['wave'], normalize='columns').reindex(LABEL_ORDER) * 100
xw_combined = pd.DataFrame({
    'Wave 1 n': xw[1],
    'Wave 1 %': xw_pct[1].round(1),
    'Wave 2 n': xw[2],
    'Wave 2 %': xw_pct[2].round(1),
    'Δ pp': (xw_pct[2] - xw_pct[1]).round(1),
})
print("\nTable 6 — Cross-wave profile prevalence:")
print(xw_combined.to_string())

# Chi-square test
chi2, p, dof, exp = chi2_contingency(xw.values)
n = xw.values.sum()
v = np.sqrt(chi2 / (n * min(xw.shape) - 1))
print(f"\nχ²({dof}) = {chi2:.1f}, p = {p:.3g}, Cramer's V = {v:.3f}")

# -------------------------------------------------
# Profile distribution by region
# -------------------------------------------------
reg_xw = pd.crosstab(data['profile_label'], data['region'], normalize='columns').reindex(LABEL_ORDER) * 100
reg_xw = reg_xw.round(1)
print("\nProfile distribution by region (% of region):")
print(reg_xw.to_string())
reg_xw.to_csv(ROOT/'output/profile_by_region.csv')

# -------------------------------------------------
# Profile distribution by gender, study level, field
# -------------------------------------------------
demog = {}
for var, lbl in [('gender','Gender'), ('study_level','Study level'),
                 ('field_of_study','Field of study')]:
    if var in data.columns:
        ct = pd.crosstab(data['profile_label'], data[var], normalize='columns').reindex(LABEL_ORDER) * 100
        demog[lbl] = ct.round(1)
        print(f"\nProfile by {lbl}:")
        print(ct.round(1).to_string())

# -------------------------------------------------
# Figure 2 — Profile mean plot (line chart)
# -------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 5.5))
colors = {'Reflective AI-Agency Learners':'#2E7D32',  # green
          'Overconfident Delegators':'#C62828',      # red
          'Anxious Pragmatists':'#EF6C00',           # orange
          'Detached Pragmatists':'#546E7A',          # blue-grey
          'Sceptical Resisters':'#5E35B1'}           # purple
markers = {'Reflective AI-Agency Learners':'o',
           'Overconfident Delegators':'s',
           'Anxious Pragmatists':'^',
           'Detached Pragmatists':'D',
           'Sceptical Resisters':'v'}

x = np.arange(len(INDICATORS))
for label in LABEL_ORDER:
    means = prof_means.loc[label, INDICATORS].values
    pct = prof_means.loc[label, 'pct']
    ax.plot(x, means, marker=markers[label], color=colors[label], linewidth=2,
            markersize=9, label=f"{label} ({pct:.1f}%)")

ax.axhline(0, color='black', linewidth=0.8, linestyle='--', alpha=0.5)
ax.set_xticks(x)
ax.set_xticklabels([INDICATOR_LABELS[i] for i in INDICATORS], fontsize=9)
ax.set_ylabel('Mean (z-score within wave)', fontsize=11)
ax.set_ylim(-1.6, 1.6)
ax.grid(axis='y', alpha=0.3)
ax.legend(loc='center left', bbox_to_anchor=(1.02, 0.5), fontsize=9, frameon=False)
ax.set_title('Figure 2. Latent profiles of ChatGPT-supported learning (Sample B; n = {:,})'.format(len(data)),
             fontsize=12, loc='left', fontweight='bold')
plt.tight_layout()
plt.savefig(ROOT/'output/Figure2_profile_means.png', dpi=300, bbox_inches='tight')
plt.savefig(ROOT/'output/Figure2_profile_means.pdf', bbox_inches='tight')
plt.close()
print(f"\nWrote Figure 2 (PNG + PDF)")

# -------------------------------------------------
# Figure 3 — Cross-wave comparison
# -------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5))
xpos = np.arange(len(LABEL_ORDER))
w = 0.38
b1 = ax.bar(xpos - w/2, [xw_pct.loc[L,1] for L in LABEL_ORDER], w,
            label=f'Wave 1 (n={int(xw[1].sum()):,})',
            color='#1976D2', alpha=0.85)
b2 = ax.bar(xpos + w/2, [xw_pct.loc[L,2] for L in LABEL_ORDER], w,
            label=f'Wave 2 (n={int(xw[2].sum()):,})',
            color='#F57C00', alpha=0.85)
for b, vals in [(b1, [xw_pct.loc[L,1] for L in LABEL_ORDER]),
                (b2, [xw_pct.loc[L,2] for L in LABEL_ORDER])]:
    for rect, v in zip(b, vals):
        ax.text(rect.get_x() + rect.get_width()/2, rect.get_height()+0.4,
                f'{v:.1f}%', ha='center', fontsize=9)
ax.set_xticks(xpos)
ax.set_xticklabels([L.replace(' ','\n',1) for L in LABEL_ORDER], fontsize=9)
ax.set_ylabel('% of ChatGPT users in wave', fontsize=11)
ax.set_ylim(0, max(xw_pct.values.flatten()) * 1.18)
ax.set_title('Figure 3. Profile prevalence across the two survey waves',
             fontsize=12, loc='left', fontweight='bold')
ax.legend(frameon=False, fontsize=10)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(ROOT/'output/Figure3_cross_wave.png', dpi=300, bbox_inches='tight')
plt.savefig(ROOT/'output/Figure3_cross_wave.pdf', bbox_inches='tight')
plt.close()
print("Wrote Figure 3 (PNG + PDF)")

# Save the corrected profile assignments
data.to_csv(ROOT/'data/processed/sample_B_with_profiles_full.csv', index=False)

# Save key numbers for the manuscript
manuscript_numbers = {
    'sample_B_total': int(len(data)),
    'sample_B_w1': int((data['wave']==1).sum()),
    'sample_B_w2': int((data['wave']==2).sum()),
    'profiles': {label: {
        'n': int(prof_n[label]),
        'pct': float(prof_pct[label]),
        'pct_w1': float(xw_pct.loc[label, 1]),
        'pct_w2': float(xw_pct.loc[label, 2]),
        'delta_pp': float((xw_pct.loc[label,2]-xw_pct.loc[label,1])),
        'means': {ind: float(prof_means.loc[label, ind]) for ind in INDICATORS},
    } for label in LABEL_ORDER},
    'cross_wave_chi2': float(chi2),
    'cross_wave_dof': int(dof),
    'cross_wave_p': float(p),
    'cross_wave_cramers_v': float(v),
}
with open(ROOT/'output/manuscript_numbers.json','w') as f:
    json.dump(manuscript_numbers, f, indent=2)
print("\nSaved manuscript_numbers.json")
print("Done.")
