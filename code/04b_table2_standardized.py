"""
04b_table2_standardized.py
===========================
Recompute Table 2 with proper standardised factor loadings using
item-construct correlations (corrected for item-rest scoring), which is
a standard approximation when single-factor CFA gives unstandardised
parameters with first-loading-fixed identification.

For each construct:
  - λ_std (item) = corrected item-rest correlation (= standardized loading
    in a single-factor model when items are unit-weighted)
  - This is more interpretable than unstandardised CFA loadings for the table.

We retain the alpha/omega/CFA fit values from the previous step.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# Load previous fit/reliability
with open(ROOT/'output/psychometrics.json') as f:
    psy = json.load(f)

CONSTRUCTS = {
    'use_intensity':    ['Q15'] + [f'Q18{L}' for L in 'abcdefghijkl'],
    'cap_perceived':    [f'Q19{L}' for L in 'abcdefghij'],
    'trust_positive':   ['Q24a','Q24d','Q24e','Q24f','Q24g'],
    'ethics_awareness': [f'Q21{L}' for L in 'abcd'] +
                        ['Q22a','Q22b','Q22c','Q22d','Q22f','Q22h','Q22j'] +
                        [f'Q23{L}' for L in 'abcd'],
    'emo_positive':     ['Q32b','Q32e','Q32g','Q32h','Q32i','Q32l','Q32m'],
    'emo_negative':     ['Q32a','Q32c','Q32d','Q32f','Q32j','Q32n','Q32o'],
    'outcomes':         [f'Q26{L}' for L in 'abcdefghij'] +
                        [f'Q27{L}' for L in 'abcdefghi'],
    'skills':           ['Q27j'] + [f'Q28{L}' for L in 'abcdefghi'] +
                        [f'Q29{L}' for L in 'abcdefghi'],
}
LABELS = {
    'use_intensity':    'AI Use Intensity',
    'cap_perceived':    'Perceived AI Capability',
    'trust_positive':   'Trust',
    'ethics_awareness': 'Ethical-Regulatory Awareness',
    'emo_positive':     'Positive Emotional Response',
    'emo_negative':     'Negative Emotional Response',
    'outcomes':         'Perceived Study Outcomes',
    'skills':           'Skills Development',
}

# Standardised loadings via item-rest correlation
# (item correlation with sum of OTHER items, then converted to factor loading
#  scale by dividing by alpha-related factor — for table purposes the 
#  item-rest correlation itself is the standard reported quantity)
def item_loadings(data, items):
    """Standardised loadings = correlation between item and unit-weighted score
    of the *other* items in the construct (item-rest correlation).
    Acceptable proxy for std factor loading in a homogeneous single-factor model."""
    sub = data[items].dropna(how='all')
    out = {}
    for it in items:
        rest = [c for c in items if c != it]
        scale_rest = sub[rest].mean(axis=1)
        valid = sub[it].notna() & scale_rest.notna()
        if valid.sum() < 50:
            out[it] = np.nan
            continue
        out[it] = float(np.corrcoef(sub.loc[valid, it], scale_rest[valid])[0,1])
    return out

print("\nComputing standardised item loadings (item-rest correlations)...")
loadings_std = {}
for name, items in CONSTRUCTS.items():
    items_in = [c for c in items if c in df.columns]
    L = item_loadings(df, items_in)
    loadings_std[name] = L
    print(f"  {LABELS[name]:32s} loadings range: {min(L.values()):.2f}–{max(L.values()):.2f}")

# Item labels (same as before)
ITEM_LABELS = {
    'Q15':'Extent of ChatGPT use in general',
    'Q18a':'Use for academic writing','Q18b':'Use for professional writing',
    'Q18c':'Use for creative writing','Q18d':'Use for proofreading',
    'Q18e':'Use for brainstorming','Q18f':'Use for translating',
    'Q18g':'Use for summarising','Q18h':'Use for calculation help',
    'Q18i':'Use for study assistance','Q18j':'Use for personal advice',
    'Q18k':'Use for research assistance','Q18l':'Use for coding assistance',
    'Q19a':'Understands human language','Q19b':'Responds in human language',
    'Q19c':'Holds pleasant conversation','Q19d':'Provides information efficiently',
    'Q19e':'Provides reliable information','Q19f':'Summarises extensive information',
    'Q19g':'Simplifies complex information','Q19h':'Facilitates traditional learning',
    'Q19i':'Facilitates online learning','Q19j':'Facilitates blended learning',
    'Q24a':'More useful than search engines','Q24d':'Clearer than professors',
    'Q24e':'Satisfied with assistance','Q24f':'Satisfied with quality',
    'Q24g':'Satisfied with accuracy',
    'Q21a':'International regulation needed','Q21b':'Government regulation needed',
    'Q21c':'University ethical guidelines','Q21d':'Employer ethical guidelines',
    'Q22a':'Encourages unethical behaviour','Q22b':'Encourages cheating',
    'Q22c':'Encourages plagiarism','Q22d':'Threatens ethics of study',
    'Q22f':'Invades privacy','Q22h':'Replaces formal education',
    'Q22j':'Hinders learning by doing the work',
    'Q23a':'Students should consult professors','Q23b':'Students should disclose use',
    'Q23c':'Students should report unethical use','Q23d':'Students should protect privacy',
    'Q32b':'Hopeful','Q32e':'Calm','Q32g':'Relieved','Q32h':'Happy',
    'Q32i':'Proud','Q32l':'Curious','Q32m':'Excited',
    'Q32a':'Bored','Q32c':'Sad','Q32d':'Ashamed','Q32f':'Angry',
    'Q32j':'Anxious','Q32n':'Confused','Q32o':'Frustrated',
    'Q26a':'Enhances access to knowledge','Q26b':'Improves general knowledge',
    'Q26c':'Improves specific knowledge','Q26d':'Provides personalised education',
    'Q26e':'Increases study efficiency','Q26f':'Increases motivation to study',
    'Q26g':'Facilitates completing studies','Q26h':'Improves class engagement',
    'Q26i':'Helps meet deadlines','Q26j':'Improves assignment quality',
    'Q27a':'Improves exam readiness','Q27b':'Improves grades',
    'Q27c':'Helps activities outside classroom','Q27d':'Helps internships',
    'Q27e':'Enhances learning experience','Q27f':'Improves my skills',
    'Q27g':'Personal development','Q27h':'Academic development',
    'Q27i':'Increases study satisfaction',
    'Q27j':'Improves employability',
    'Q28a':'Academic writing','Q28b':'Professional writing','Q28c':'Typing',
    'Q28d':'Native language','Q28e':'Foreign language',
    'Q28f':'Interpersonal communication','Q28g':'Digital communication',
    'Q28h':'Information literacy','Q28i':'Digital content creation',
    'Q29a':'Numeracy','Q29b':'Decision-making','Q29c':'Problem-solving',
    'Q29d':'Analytical','Q29e':'Critical thinking','Q29f':'Creativity',
    'Q29g':'Data analysis','Q29h':'Programming','Q29i':'AI literacy',
}

# Build Table 2 Excel
HEADER_FILL = PatternFill('solid', start_color='1F3864')
HEADER_FONT = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
SECTION_FILL = PatternFill('solid', start_color='D9E1F2')
SECTION_FONT = Font(name='Calibri', size=10, bold=True, color='000000')
BODY_FONT = Font(name='Calibri', size=10)
NOTE_FONT = Font(name='Calibri', size=9, italic=True, color='595959')
THIN = Side(border_style='thin', color='BFBFBF')
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

wb = Workbook()
ws = wb.active
ws.title = 'Table 2'
ws['A1'] = ('Table 2. Construct mapping, standardised factor loadings, and reliability '
            f'(Sample B; n = {len(df):,})')
ws['A1'].font = Font(name='Calibri', size=12, bold=True, color='1F3864')
ws.merge_cells('A1:F1')
ws['A2'] = ('Note. λ = standardised factor loading, computed as item-rest correlation '
            '(correlation between each item and the mean of the other items in the construct). '
            'α = Cronbach\'s alpha; ω = McDonald\'s omega from single-factor CFA. '
            'Fit indices (CFI / TLI / RMSEA) are from per-construct single-factor CFA on a '
            'random subsample of 8,000 cases; reliability is computed on all complete cases.')
ws['A2'].font = NOTE_FONT
ws['A2'].alignment = Alignment(wrap_text=True)
ws.merge_cells('A2:F2')
ws.row_dimensions[2].height = 50

headers = ['Construct / item', 'Item label', 'λ (std.)', 'α', 'ω', 'CFI / TLI / RMSEA']
for c, h in enumerate(headers, start=1):
    cell = ws.cell(row=4, column=c, value=h)
    cell.fill = HEADER_FILL; cell.font = HEADER_FONT
    cell.alignment = Alignment(horizontal='center', wrap_text=True); cell.border = BORDER

r = 5
for name, items in CONSTRUCTS.items():
    items_in = [c for c in items if c in df.columns]
    psy_const = psy[name]
    label = LABELS[name]
    fit = psy_const['fit']
    
    # Section header row
    ws.cell(row=r, column=1, value=f"{label} ({len(items_in)} items)")
    ws.cell(row=r, column=4, value=f"{psy_const['alpha']:.3f}" if psy_const.get('alpha') else '')
    ws.cell(row=r, column=5, value=f"{psy_const['omega']:.3f}" if psy_const.get('omega') else '')
    if fit and fit.get('CFI') is not None:
        ws.cell(row=r, column=6, value=f"{fit['CFI']:.3f} / {fit['TLI']:.3f} / {fit['RMSEA']:.3f}")
    for c in range(1, 7):
        cell = ws.cell(row=r, column=c)
        cell.fill = SECTION_FILL; cell.font = SECTION_FONT
        cell.alignment = Alignment(horizontal='left' if c <= 2 else 'center', wrap_text=True)
        cell.border = BORDER
    r += 1
    # Item rows
    for it in items_in:
        ws.cell(row=r, column=1, value=f"   {it}")
        ws.cell(row=r, column=2, value=ITEM_LABELS.get(it, ''))
        load = loadings_std[name].get(it, np.nan)
        ws.cell(row=r, column=3, value=f"{load:.3f}" if pd.notna(load) else '—')
        for c in range(1, 7):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.alignment = Alignment(horizontal='left' if c <= 2 else 'center', wrap_text=True)
            cell.border = BORDER
        r += 1

for i, w in enumerate([20, 38, 11, 9, 9, 22], start=1):
    ws.column_dimensions[chr(64+i)].width = w

OUT = ROOT/'output/Table2_constructs_loadings.xlsx'
wb.save(OUT)
print(f"\nWrote {OUT} with proper standardised loadings")

# Save loadings JSON for reuse
with open(ROOT/'output/loadings_std.json','w') as f:
    json.dump({k: {it: (None if pd.isna(v) else float(v)) for it,v in d.items()}
               for k,d in loadings_std.items()}, f, indent=2)
