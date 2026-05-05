"""
01_harmonise_and_clean.py
==========================

Harmonises Wave 1 (Early, n=23,218) and Wave 2 (Evolving, n=22,963) of the
Global ChatGPT Student Survey into a single analytic dataset.

Steps (matching the preregistered analysis plan, Section 5.2 + Section 6):
  1. Load both raw .xlsx files.
  2. Add a `wave` indicator (1 / 2).
  3. Harmonise the user-gating variable (Wave 1 Q13 binary vs Wave 2 Q13a multi-select).
  4. Append a placeholder "missing" Q13b–Q13f and Q13f_text in Wave 1 so columns align.
  5. Stack to long format and apply pre-registered eligibility criteria.
  6. Recode countries to UN region + World Bank income band.
  7. Save:
       - data/processed/analytic_full.csv     (Sample A — full eligible sample)
       - data/processed/analytic_users.csv    (Sample B — ChatGPT users only)
       - output/missingness_report.csv

Reverse-coded items, construct scoring, and standardisation are handled in
02_construct_scores.py (separate file) so that this script remains a pure
data-cleaning step.
"""
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW1 = ROOT / 'data/raw/wave1/wave1_data.xlsx'
RAW2 = ROOT / 'data/raw/wave2/wave2_data.xlsx'
OUT  = ROOT / 'data/processed'
OUT.mkdir(parents=True, exist_ok=True)
LOG  = ROOT / 'output'
LOG.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# 1. Load both waves
# -------------------------------------------------
print("Loading Wave 1 ...")
w1 = pd.read_excel(RAW1, sheet_name=0)
print(f"  W1 raw: {w1.shape}")
print("Loading Wave 2 ...")
w2 = pd.read_excel(RAW2, sheet_name=0)
print(f"  W2 raw: {w2.shape}")

# -------------------------------------------------
# 2. Add wave indicator
# -------------------------------------------------
w1['wave'] = 1
w2['wave'] = 2

# -------------------------------------------------
# 3. Harmonise user gating (chatgpt_user)
#    Wave 1: Q13 == 1 means used ChatGPT (Yes)
#    Wave 2: Q13a == 1 means used ChatGPT (multi-select)
# -------------------------------------------------
w1['chatgpt_user'] = np.where(w1['Q13'] == 1, 1,
                       np.where(w1['Q13'] == 2, 0, np.nan))
w2['chatgpt_user'] = np.where(w2['Q13a'] == 1, 1,
                       np.where(w2['Q13a'] == 0, 0, np.nan))

# Wave 1 lacks Q13a-f and Q13f_text. Add them as NaN so columns align.
# Q13a in W1 is set to mirror Q13 (1 if used ChatGPT, 0 if not, NaN otherwise),
# so the harmonised gating column is consistent across waves.
w1_q13a = np.where(w1['Q13'] == 1, 1,
            np.where(w1['Q13'] == 2, 0, np.nan))
extra_cols_w1 = pd.DataFrame({
    'Q13a': w1_q13a,
    'Q13b': np.nan, 'Q13c': np.nan, 'Q13d': np.nan,
    'Q13e': np.nan, 'Q13f': np.nan, 'Q13f_text': np.nan,
}, index=w1.index)
# Wave 1 had a single Q13. Rename to Q13_original_w1 for transparency, then
# drop it from w1's main column set; Q13a is now the harmonised gating column.
w1 = w1.rename(columns={'Q13': 'Q13_original_w1'})
w1 = pd.concat([w1, extra_cols_w1], axis=1)

# Make sure w2 also has a placeholder Q13_original_w1 (NaN for Wave 2)
if 'Q13_original_w1' not in w2.columns:
    w2 = w2.assign(Q13_original_w1=np.nan)

# -------------------------------------------------
# 4. Concatenate to long format
# -------------------------------------------------
all_cols = sorted(set(w1.columns).union(set(w2.columns)))
combined = pd.concat([w1[all_cols], w2[all_cols]], axis=0, ignore_index=True)
print(f"\nCombined raw shape: {combined.shape}")
print(f"  By wave: {combined['wave'].value_counts().to_dict()}")

# -------------------------------------------------
# 5. Eligibility criteria (preregistered)
#
#    Inclusion:
#      - Age ≥ 18 (already enforced by survey logic; Q3 ≥ 18 expected)
#      - Currently enrolled (already enforced by survey logic)
#      - Provided informed consent (implicit by entering survey)
#
#    Exclusion:
#      - Records with implausible age (<18 or >99)
#      - Records with missingness > 30% on items entering construct scores
#      - Records lacking a chatgpt_user determination (excluded from Sample B
#        only; retained in Sample A)
# -------------------------------------------------

# (a) Age plausibility check
def coerce_age(v):
    try:
        a = float(v)
        if 18 <= a <= 99:
            return a
        return np.nan
    except (TypeError, ValueError):
        return np.nan

combined['age_clean'] = combined['Q3'].apply(coerce_age)

# (b) Identify items entering construct scores
construct_items = (
    [f'Q18{L}' for L in 'abcdefghijkl'] +                  # AI Use Intensity
    [f'Q19{L}' for L in 'abcdefghij'] +                    # Capability
    ['Q24a', 'Q24d', 'Q24e', 'Q24f', 'Q24g'] +             # Trust positive
    ['Q22e'] +                                              # Limitation awareness
    [f'Q21{L}' for L in 'abcd'] +                          # Regulation need
    ['Q22a', 'Q22b', 'Q22c', 'Q22d', 'Q22f', 'Q22h', 'Q22j'] +  # Ethical concern
    [f'Q23{L}' for L in 'abcd'] +                          # Norms
    ['Q32b', 'Q32e', 'Q32g', 'Q32h', 'Q32i', 'Q32l', 'Q32m'] +  # Positive emotion
    ['Q32a', 'Q32c', 'Q32d', 'Q32f', 'Q32j', 'Q32n', 'Q32o'] +  # Negative emotion
    [f'Q26{L}' for L in 'abcdefghij'] +                    # Outcomes (Q26)
    [f'Q27{L}' for L in 'abcdefghi'] +                     # Outcomes (Q27a-i)
    ['Q27j'] +                                              # Skills (employability)
    [f'Q28{L}' for L in 'abcdefghi'] +                     # Skills (Q28)
    [f'Q29{L}' for L in 'abcdefghi']                       # Skills (Q29)
)
construct_items = [c for c in construct_items if c in combined.columns]

# (c) Missingness on construct items, computed only for ChatGPT users
#     (non-users were not administered these items by survey logic, so
#      computing missingness over them is uninformative).
combined['n_construct_items'] = len(construct_items)
combined['n_missing_construct'] = combined[construct_items].isna().sum(axis=1)
combined['prop_missing_construct'] = (
    combined['n_missing_construct'] / combined['n_construct_items']
)

# (d) Build eligibility flags
combined['elig_age'] = combined['age_clean'].notna()
# Sample A: eligible regardless of construct missingness; only requires age plausibility
combined['in_sample_A'] = combined['elig_age']

# Sample B: eligible if user AND age OK AND construct missingness ≤ 30%
combined['in_sample_B'] = (
    (combined['chatgpt_user'] == 1) &
    combined['elig_age'] &
    (combined['prop_missing_construct'] <= 0.30)
)

# -------------------------------------------------
# 6. Country → region recode (UN M49 broad regions)
# -------------------------------------------------
REGION = {
    # Europe
    **{c:'Europe' for c in [
        'Italy','Spain','France','Germany','Romania','Poland','Slovenia','United Kingdom',
        'Greece','Portugal','Netherlands','The Netherlands','Belgium','Sweden','Norway','Denmark','Finland',
        'Austria','Switzerland','Ireland','Czech Republic','Czechia','Slovakia','Hungary',
        'Bulgaria','Croatia','Serbia','Montenegro','Bosnia and Herzegovina','Bosnia & Herzegovina','Albania',
        'North Macedonia','Macedonia','Estonia','Latvia','Lithuania','Iceland','Luxembourg',
        'Malta','Cyprus','Ukraine','Belarus','Russia','Russian Federation','Moldova',
        'Kosovo','San Marino','Andorra','Monaco','Liechtenstein','Vatican City','Vatican City (Holy See)',
        'Faroe Islands','Gibraltar','Isle of Man',
    ]},
    # Asia (excluding MENA)
    **{c:'Asia' for c in [
        'India','China','Japan','South Korea','Korea, Republic of','Republic of Korea','Korea South',
        'North Korea','Korea North','Taiwan','Hong Kong','Mongolia','Vietnam','Thailand','Philippines','The Philippines',
        'Indonesia','Malaysia','Singapore','Cambodia','Laos','Myanmar','Brunei','Bangladesh',
        'Pakistan','Sri Lanka','Nepal','Bhutan','Maldives','Afghanistan','Kazakhstan',
        'Uzbekistan','Kyrgyzstan','Tajikistan','Turkmenistan','Timor-Leste','East Timor',
        'Armenia','Azerbaijan','Georgia',  # South-Caucasus often grouped with Asia in UN scheme
    ]},
    # MENA
    **{c:'MENA' for c in [
        'Egypt','Saudi Arabia','United Arab Emirates','Qatar','Bahrain','Kuwait','Oman',
        'Jordan','Lebanon','Syria','Iraq','Yemen','Palestine','State of Palestine','Palestinian State',
        'Palestinian State*','Israel',
        'Iran','Iran, Islamic Republic of','Turkey','Türkiye','Algeria','Tunisia','Morocco',
        'Libya','Sudan','Mauritania',
    ]},
    # Sub-Saharan Africa
    **{c:'Sub-Saharan Africa' for c in [
        'Nigeria','South Africa','Kenya','Ghana','Ethiopia','Tanzania','Uganda','Rwanda',
        'Senegal','Côte d\'Ivoire','Cote d\'Ivoire','Cote d\u2019Ivoire','Ivory Coast',
        'Cameroon','Zambia',
        'Zimbabwe','Mozambique','Angola','Botswana','Namibia','Mauritius','Madagascar',
        'Burundi','Malawi','Lesotho','Eswatini','Swaziland','Sierra Leone','Liberia',
        'Gambia','Guinea','Guinea-Bissau','Mali','Burkina Faso','Niger','Chad',
        'Central African Republic','Democratic Republic of the Congo','Congo','Gabon',
        'Equatorial Guinea','São Tomé and Príncipe','Sao Tome and Principe','Cape Verde',
        'Cabo Verde','Seychelles','Comoros','Djibouti','Eritrea','Somalia','South Sudan','Togo','Benin',
    ]},
    # Americas
    **{c:'Latin America & Caribbean' for c in [
        'Mexico','Brazil','Argentina','Chile','Colombia','Peru','Venezuela','Ecuador',
        'Bolivia','Uruguay','Paraguay','Cuba','Dominican Republic','Guatemala','Honduras',
        'El Salvador','Nicaragua','Costa Rica','Panama','Haiti','Jamaica','Trinidad and Tobago',
        'Bahamas','Barbados','Belize','Guyana','Suriname','Antigua and Barbuda','Antigua & Barbuda',
        'Dominica','Grenada','Saint Lucia','Saint Vincent and the Grenadines','Saint Kitts and Nevis',
        'Puerto Rico',
    ]},
    **{c:'North America' for c in [
        'United States','United States of America','USA','Canada',
    ]},
    # Oceania
    **{c:'Oceania' for c in [
        'Australia','New Zealand','Fiji','Papua New Guinea','Samoa','Tonga','Vanuatu',
        'Solomon Islands','Micronesia','Palau','Kiribati','Marshall Islands','Nauru','Tuvalu',
    ]},
}

def to_region(country):
    if pd.isna(country):
        return np.nan
    s = str(country).strip()
    return REGION.get(s, 'Other / unmatched')

combined['region'] = combined['Q4'].apply(to_region)

# Recode field of study labels
FIELD = {1:'Arts & Humanities', 2:'Social Sciences',
         3:'Applied Sciences',  4:'Natural & Life Sciences'}
combined['field_of_study'] = combined['Q10'].map(FIELD)

GENDER = {1:'Male', 2:'Female', 3:'Other', 4:'Prefer not to say'}
combined['gender'] = combined['Q2'].map(GENDER)

LEVEL = {1:'Bachelor', 2:'Master', 3:'Doctoral'}
combined['study_level'] = combined['Q8'].map(LEVEL)

MODE = {1:'Traditional', 2:'Online', 3:'Blended'}
combined['learning_mode'] = combined['Q11'].map(MODE)

# Survey language friendly labels
LANG = {'EN':'English', 'ES':'Spanish', 'AR':'Arabic', 'TR':'Turkish',
        'IT':'Italian', 'JP':'Japanese', 'HE':'Hebrew'}
combined['survey_language'] = combined['source'].map(LANG)

# -------------------------------------------------
# 7. Write out analytic datasets
# -------------------------------------------------
sampleA = combined[combined['in_sample_A']].copy()
sampleB = combined[combined['in_sample_B']].copy()

# Move helper columns to the front
front = ['wave', 'chatgpt_user', 'in_sample_A', 'in_sample_B',
         'age_clean', 'gender', 'study_level', 'field_of_study',
         'learning_mode', 'region', 'survey_language']
front = [c for c in front if c in sampleA.columns]
sampleA = sampleA[front + [c for c in sampleA.columns if c not in front]]
sampleB = sampleB[front + [c for c in sampleB.columns if c not in front]]

sampleA.to_csv(OUT / 'analytic_full.csv', index=False)
sampleB.to_csv(OUT / 'analytic_users.csv', index=False)
print(f"\nSample A written: {sampleA.shape}  -> data/processed/analytic_full.csv")
print(f"Sample B written: {sampleB.shape}  -> data/processed/analytic_users.csv")
print(f"  Sample B by wave: {sampleB['wave'].value_counts().to_dict()}")

# -------------------------------------------------
# 8. Missingness report
# -------------------------------------------------
miss_rows = []
for c in combined.columns:
    if c in ['Q5', 'Q1']: continue
    for w in [1, 2]:
        sub = combined[combined['wave'] == w]
        miss_rows.append({
            'wave': w,
            'variable': c,
            'n_total': len(sub),
            'n_missing': sub[c].isna().sum(),
            'prop_missing': round(sub[c].isna().mean(), 4),
        })
mr = pd.DataFrame(miss_rows)
mr.to_csv(LOG / 'missingness_report.csv', index=False)
print(f"\nMissingness report: {len(mr)} rows -> output/missingness_report.csv")

# -------------------------------------------------
# 9. Quick sanity checks
# -------------------------------------------------
print("\n--- Sanity checks ---")
print(f"Wave 1 chatgpt_user rate: {(combined.loc[combined.wave==1,'chatgpt_user']==1).sum()} / "
      f"{combined.loc[combined.wave==1,'chatgpt_user'].notna().sum()} = "
      f"{(combined.loc[combined.wave==1,'chatgpt_user']==1).sum() / max(1, combined.loc[combined.wave==1,'chatgpt_user'].notna().sum()):.1%}")
print(f"Wave 2 chatgpt_user rate: {(combined.loc[combined.wave==2,'chatgpt_user']==1).sum()} / "
      f"{combined.loc[combined.wave==2,'chatgpt_user'].notna().sum()} = "
      f"{(combined.loc[combined.wave==2,'chatgpt_user']==1).sum() / max(1, combined.loc[combined.wave==2,'chatgpt_user'].notna().sum()):.1%}")
print(f"Sample A by wave: {sampleA['wave'].value_counts().to_dict()}")
print(f"Sample B by wave: {sampleB['wave'].value_counts().to_dict()}")
print(f"Sample B regions: {sampleB['region'].value_counts(dropna=False).to_dict()}")
