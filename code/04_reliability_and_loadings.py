"""
04_reliability_and_loadings.py
================================

Per-construct psychometric validation:
  - Cronbach's alpha
  - McDonald's omega (computed from single-factor CFA)
  - Single-factor CFA fit indices (CFI, TLI, RMSEA, SRMR)
  - Standardised factor loadings

Outputs Table 2 (constructs, items, loadings, reliability) as Excel + Word.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import semopy
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / 'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

# Construct definitions (multi-item only — limitation_aware is single-item, skip)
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

CONSTRUCT_LABELS = {
    'use_intensity':    'AI Use Intensity',
    'cap_perceived':    'Perceived AI Capability',
    'trust_positive':   'Trust',
    'ethics_awareness': 'Ethical-Regulatory Awareness',
    'emo_positive':     'Positive Emotional Response',
    'emo_negative':     'Negative Emotional Response',
    'outcomes':         'Perceived Study Outcomes',
    'skills':           'Skills Development',
}

def cronbach_alpha(data):
    """Cronbach's alpha on complete-case data."""
    X = data.dropna()
    if len(X) < 5 or X.shape[1] < 2: return np.nan
    k = X.shape[1]
    item_var = X.var(axis=0, ddof=1).sum()
    total_var = X.sum(axis=1).var(ddof=1)
    if total_var <= 0: return np.nan
    return (k / (k - 1)) * (1 - item_var / total_var)

def omega_from_loadings(loadings, residual_vars):
    """McDonald's omega = (Σλ)² / [(Σλ)² + Σψ]"""
    sl = np.sum(loadings) ** 2
    return float(sl / (sl + np.sum(residual_vars)))

def single_factor_cfa(data, items, n_max=8000):
    """Fit single-factor CFA, return (loadings, fit indices, omega).
    For computational efficiency on huge n, optionally subsample."""
    X = data[items].dropna()
    if len(X) > n_max:
        X = X.sample(n=n_max, random_state=42)
    n = len(X)
    if n < 50: 
        return None
    # semopy model: F =~ item1 + item2 + ...
    model_str = 'F =~ ' + ' + '.join(items)
    m = semopy.Model(model_str)
    try:
        m.fit(X, obj='MLW')
    except Exception as e:
        print(f"    CFA failed: {e}")
        return None
    # Get parameters
    pars = m.inspect()
    # Standardised loadings
    std_pars = m.inspect(std_est=True)
    loadings = std_pars[(std_pars['op']=='~') & (std_pars['lval'].isin(items)) & (std_pars['rval']=='F')]
    load_dict = {row['lval']: row['Estimate'] for _, row in loadings.iterrows()}
    # First-loading is fixed at 1 unstandardised, but standardised gives all
    
    # Fit indices via semopy.calc_stats
    stats = semopy.calc_stats(m).T.iloc[:, 0]
    fit = {
        'CFI':   float(stats.get('CFI', np.nan)),
        'TLI':   float(stats.get('TLI', np.nan)),
        'RMSEA': float(stats.get('RMSEA', np.nan)),
        'SRMR':  float(stats.get('SRMR', np.nan)) if 'SRMR' in stats.index else np.nan,
    }
    # Omega from unstandardised loadings & residuals
    unstd_load = pars[(pars['op']=='~') & (pars['lval'].isin(items)) & (pars['rval']=='F')]
    resid = pars[(pars['op']=='~~') & (pars['lval']==pars['rval']) & (pars['lval'].isin(items))]
    if len(unstd_load) and len(resid):
        L = unstd_load['Estimate'].values
        R = resid['Estimate'].values
        omega = omega_from_loadings(L, R)
    else:
        omega = np.nan
    return load_dict, fit, omega, n

# -------------------------------------------------
# Run per-construct analysis on pooled Sample B
# -------------------------------------------------
results = {}
print("\nFitting single-factor CFAs (subsampled to 8,000 for speed):")
for name, items in CONSTRUCTS.items():
    items_in = [c for c in items if c in df.columns]
    print(f"\n{CONSTRUCT_LABELS[name]} ({len(items_in)} items):")
    # Cronbach's alpha
    alpha = cronbach_alpha(df[items_in])
    # CFA
    cfa = single_factor_cfa(df, items_in, n_max=8000)
    if cfa is None:
        results[name] = {'items': items_in, 'alpha': alpha, 'omega': np.nan,
                         'loadings': {it: np.nan for it in items_in}, 'fit': {}}
        continue
    loadings, fit, omega, n_used = cfa
    print(f"  α = {alpha:.3f}, ω = {omega:.3f}, "
          f"CFI={fit['CFI']:.3f}, TLI={fit['TLI']:.3f}, "
          f"RMSEA={fit['RMSEA']:.3f}, SRMR={fit['SRMR']:.3f} (n CFA = {n_used})")
    print(f"  Loadings: " + ", ".join(f"{k}={v:.2f}" for k,v in list(loadings.items())[:6]) + ("..." if len(loadings) > 6 else ""))
    results[name] = {'items': items_in, 'alpha': alpha, 'omega': omega,
                     'loadings': loadings, 'fit': fit, 'n_cfa': n_used}

# -------------------------------------------------
# Build Table 2 (constructs, items, loadings, reliability)
# -------------------------------------------------
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

HEADER_FILL = PatternFill('solid', start_color='1F3864')
HEADER_FONT = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
SECTION_FILL = PatternFill('solid', start_color='D9E1F2')
SECTION_FONT = Font(name='Calibri', size=10, bold=True, color='000000')
BODY_FONT   = Font(name='Calibri', size=10)
NOTE_FONT   = Font(name='Calibri', size=9, italic=True, color='595959')
THIN = Side(border_style='thin', color='BFBFBF')
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

# Item label lookups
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

wb = Workbook()
ws = wb.active
ws.title = 'Table 2'

ws['A1'] = ('Table 2. Construct mapping, factor loadings and reliability '
            '(Sample B, ChatGPT users; n = {:,})'.format(len(df)))
ws['A1'].font = Font(name='Calibri', size=12, bold=True, color='1F3864')
ws.merge_cells('A1:F1')
ws['A2'] = ('Note. Single-factor CFA fitted per construct on a random subsample of '
            '8,000 cases for computational efficiency. λ = standardised factor loading. '
            'α = Cronbach\'s alpha; ω = McDonald\'s omega. Fit indices reported once per construct.')
ws['A2'].font = NOTE_FONT
ws['A2'].alignment = Alignment(wrap_text=True)
ws.merge_cells('A2:F2')
ws.row_dimensions[2].height = 30

headers = ['Construct / item', 'Item label', 'λ (std.)', 'α', 'ω', 'Fit (CFI / TLI / RMSEA / SRMR)']
for c, h in enumerate(headers, start=1):
    cell = ws.cell(row=4, column=c, value=h)
    cell.fill = HEADER_FILL; cell.font = HEADER_FONT
    cell.alignment = Alignment(horizontal='center', wrap_text=True); cell.border = BORDER

r = 5
for name, items in CONSTRUCTS.items():
    res = results[name]
    items_in = res['items']
    label = CONSTRUCT_LABELS[name]
    # Section header row
    ws.cell(row=r, column=1, value=f"{label} ({len(items_in)} items)")
    ws.cell(row=r, column=2, value='')
    ws.cell(row=r, column=3, value='')
    ws.cell(row=r, column=4, value=f"{res['alpha']:.3f}" if pd.notna(res['alpha']) else '')
    ws.cell(row=r, column=5, value=f"{res['omega']:.3f}" if pd.notna(res['omega']) else '')
    if res['fit']:
        f = res['fit']
        ws.cell(row=r, column=6, value=f"{f['CFI']:.3f} / {f['TLI']:.3f} / {f['RMSEA']:.3f} / {f['SRMR']:.3f}" if pd.notna(f['CFI']) else '')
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
        load = res['loadings'].get(it, np.nan)
        ws.cell(row=r, column=3, value=f"{load:.3f}" if pd.notna(load) else '—')
        for c in range(1, 7):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.alignment = Alignment(horizontal='left' if c <= 2 else 'center', wrap_text=True)
            cell.border = BORDER
        r += 1

for i, w in enumerate([20, 38, 11, 9, 9, 30], start=1):
    ws.column_dimensions[chr(64+i)].width = w

OUT = ROOT / 'output' / 'Table2_constructs_loadings.xlsx'
wb.save(OUT)
print(f"\nWrote {OUT}")

# Save results dict for use in other scripts
import json
results_serialisable = {
    name: {
        'alpha': float(r['alpha']) if pd.notna(r['alpha']) else None,
        'omega': float(r['omega']) if pd.notna(r['omega']) else None,
        'fit': {k: (float(v) if pd.notna(v) else None) for k,v in r['fit'].items()},
        'loadings': {k: (float(v) if pd.notna(v) else None) for k,v in r['loadings'].items()},
        'n_items': len(r['items']),
    } for name, r in results.items()
}
with open(ROOT/'output/psychometrics.json','w') as f:
    json.dump(results_serialisable, f, indent=2)
print("Saved psychometrics.json")
