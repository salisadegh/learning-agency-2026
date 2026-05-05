"""
02_table1.py
=============

Generates Table 1 (Sample characteristics by survey wave) for both Sample A
(full eligible) and Sample B (ChatGPT users). For each variable:

  - Counts and column percentages by wave, with combined column
  - Chi-square test of independence for categorical variables (Cramer's V)
  - Welch's t-test for continuous variables (Hedges' g effect size)

Outputs:
  - output/Table1_sample_characteristics.xlsx
  - output/Table1_sample_characteristics.docx (journal-style table)
"""
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import chi2_contingency, ttest_ind
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / 'data/processed'
OUT  = ROOT / 'output'
OUT.mkdir(exist_ok=True)

dfA = pd.read_csv(PROC / 'analytic_full.csv', low_memory=False)
dfB = pd.read_csv(PROC / 'analytic_users.csv', low_memory=False)

# Add a couple of recoded variables for table display
def make_age_band(a):
    if pd.isna(a): return np.nan
    if a < 22:   return '18–21'
    if a < 26:   return '22–25'
    if a < 31:   return '26–30'
    if a < 41:   return '31–40'
    return '41+'

for d in (dfA, dfB):
    d['age_band'] = d['age_clean'].apply(make_age_band)
    d['public_inst'] = d['Q6'].map({1.0: 'Public', 2.0: 'Private'})
    d['student_status'] = d['Q7'].map({1.0: 'Full-time', 2.0: 'Part-time'})
    d['fin_aid'] = d['Q37'].map({1.0: 'Yes', 2.0: 'No'})
    d['urban_rural'] = d['Q36'].map({1.0:'Urban', 2.0:'Suburban', 3.0:'Rural'})
    d['inst_policy'] = d['Q20'].map({1.0:'Yes', 2.0:'No', 3.0:"Don't know"})
    # Wave-1 chatgpt user (binary) for Sample A only:
    d['chatgpt_user_lbl'] = d['chatgpt_user'].map({1.0:'User', 0.0:'Non-user'})

# --------------------------------------------------------------
# Helpers for statistics
# --------------------------------------------------------------
def cramers_v(chi2, n, r, k):
    """Bias-corrected Cramer's V (Bergsma, 2013)."""
    phi2 = chi2 / n
    phi2_corr = max(0, phi2 - ((k - 1)*(r - 1))/(n - 1))
    r_corr = r - ((r - 1) ** 2) / (n - 1)
    k_corr = k - ((k - 1) ** 2) / (n - 1)
    denom = min(k_corr - 1, r_corr - 1)
    return float(np.sqrt(phi2_corr / denom)) if denom > 0 else np.nan

def hedges_g(x1, x2):
    """Hedges' g (small-sample corrected Cohen's d)."""
    n1, n2 = len(x1), len(x2)
    if n1 < 2 or n2 < 2:
        return np.nan
    s1, s2 = x1.std(ddof=1), x2.std(ddof=1)
    sp = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
    if sp == 0:
        return np.nan
    d = (x1.mean() - x2.mean()) / sp
    J = 1 - 3 / (4 * (n1 + n2) - 9)
    return float(d * J)

def cat_block(df, var, label, levels=None):
    """Return rows for one categorical variable, grouped by `wave`."""
    sub = df.dropna(subset=[var])
    if levels is None:
        levels = sorted(sub[var].dropna().unique(), key=str)
    rows = [{'block': label, 'level': '— level —',
             'wave1_n': '', 'wave1_pct': '',
             'wave2_n': '', 'wave2_pct': '',
             'total_n': '', 'total_pct': '',
             'test': '', 'p_value': '', 'effect': ''}]
    n1 = (sub['wave']==1).sum(); n2 = (sub['wave']==2).sum()
    nT = n1 + n2
    for L in levels:
        c1 = ((sub['wave']==1) & (sub[var]==L)).sum()
        c2 = ((sub['wave']==2) & (sub[var]==L)).sum()
        cT = c1 + c2
        rows.append({
            'block': '', 'level': L,
            'wave1_n': c1, 'wave1_pct': f"{100*c1/n1:.1f}" if n1 else "",
            'wave2_n': c2, 'wave2_pct': f"{100*c2/n2:.1f}" if n2 else "",
            'total_n': cT, 'total_pct': f"{100*cT/nT:.1f}" if nT else "",
            'test': '', 'p_value': '', 'effect': ''
        })
    # Statistical test — chi-square on counts
    ct = pd.crosstab(sub['wave'], sub[var]).reindex(columns=levels, fill_value=0)
    if ct.values.sum() > 0 and ct.shape[1] >= 2:
        chi2, p, dof, _ = chi2_contingency(ct.values)
        v = cramers_v(chi2, ct.values.sum(), ct.shape[0], ct.shape[1])
        rows[0]['test']    = 'χ²'
        rows[0]['p_value'] = f"{p:.3g}"
        rows[0]['effect']  = f"V={v:.3f}"
    return rows

def num_block(df, var, label, decimals=1):
    """Return rows for one numeric variable, grouped by `wave`."""
    sub = df.dropna(subset=[var])
    rows = [{'block': label, 'level': 'Mean (SD)',
             'wave1_n': '', 'wave1_pct': '',
             'wave2_n': '', 'wave2_pct': '',
             'total_n': '', 'total_pct': '',
             'test': '', 'p_value': '', 'effect': ''}]
    g1 = sub.loc[sub['wave']==1, var]
    g2 = sub.loc[sub['wave']==2, var]
    rows.append({
        'block': '', 'level': '',
        'wave1_n': len(g1), 'wave1_pct': f"{g1.mean():.{decimals}f} ({g1.std(ddof=1):.{decimals}f})",
        'wave2_n': len(g2), 'wave2_pct': f"{g2.mean():.{decimals}f} ({g2.std(ddof=1):.{decimals}f})",
        'total_n': len(g1)+len(g2),
        'total_pct': f"{pd.concat([g1,g2]).mean():.{decimals}f} ({pd.concat([g1,g2]).std(ddof=1):.{decimals}f})",
        'test': '', 'p_value': '', 'effect': ''
    })
    if len(g1) > 1 and len(g2) > 1:
        t, p = ttest_ind(g1, g2, equal_var=False)
        g = hedges_g(g1, g2)
        rows[0]['test']    = "Welch's t"
        rows[0]['p_value'] = f"{p:.3g}"
        rows[0]['effect']  = f"g={g:.3f}"
    return rows

# --------------------------------------------------------------
# Build Table 1 for Sample A (full eligible)
# --------------------------------------------------------------
ALL_BLOCKS = []

def append_block(rows): ALL_BLOCKS.extend(rows)

def build_table1(df, header):
    rows = []
    rows.append({'block': header, 'level': '',
                 'wave1_n': f'Wave 1 (n={(df["wave"]==1).sum():,})',
                 'wave1_pct': '%',
                 'wave2_n': f'Wave 2 (n={(df["wave"]==2).sum():,})',
                 'wave2_pct': '%',
                 'total_n': f'Total (n={len(df):,})',
                 'total_pct': '%',
                 'test': 'Test', 'p_value': 'p', 'effect': 'Effect size'})
    rows.extend(num_block(df, 'age_clean', 'Age in years'))
    rows.extend(cat_block(df, 'age_band', 'Age band',
                          levels=['18–21','22–25','26–30','31–40','41+']))
    rows.extend(cat_block(df, 'gender', 'Gender',
                          levels=['Female','Male','Other','Prefer not to say']))
    rows.extend(cat_block(df, 'study_level', 'Level of study',
                          levels=['Bachelor','Master','Doctoral']))
    rows.extend(cat_block(df, 'student_status', 'Student status',
                          levels=['Full-time','Part-time']))
    rows.extend(cat_block(df, 'field_of_study', 'Main field of study',
                          levels=['Arts & Humanities','Social Sciences',
                                  'Applied Sciences','Natural & Life Sciences']))
    rows.extend(cat_block(df, 'public_inst', 'Institution funding',
                          levels=['Public','Private']))
    rows.extend(cat_block(df, 'learning_mode', 'Current learning mode',
                          levels=['Traditional','Online','Blended']))
    rows.extend(cat_block(df, 'region', 'Geographic region',
                          levels=['Europe','Latin America & Caribbean','MENA',
                                  'Asia','Sub-Saharan Africa','North America','Oceania']))
    rows.extend(cat_block(df, 'survey_language', 'Survey language',
                          levels=['English','Spanish','Arabic','Turkish','Italian','Japanese','Hebrew']))
    rows.extend(cat_block(df, 'urban_rural', 'Area of residence',
                          levels=['Urban','Suburban','Rural']))
    rows.extend(cat_block(df, 'fin_aid', 'Receiving financial aid',
                          levels=['Yes','No']))
    rows.extend(cat_block(df, 'inst_policy', 'Institution has ChatGPT policy/code of ethics',
                          levels=['Yes','No',"Don't know"]))
    # Only show ChatGPT user split in Sample A — meaningless in Sample B
    if df['chatgpt_user'].nunique(dropna=True) > 1:
        rows.extend(cat_block(df, 'chatgpt_user_lbl', 'ChatGPT user',
                              levels=['User','Non-user']))
    return rows

table1_A = build_table1(dfA, 'Table 1A. Sample A — full eligible sample')
table1_B = build_table1(dfB, 'Table 1B. Sample B — ChatGPT users only')

# --------------------------------------------------------------
# Write to Excel
# --------------------------------------------------------------
HEADER_FILL = PatternFill('solid', start_color='1F3864')
HEADER_FONT = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
SECTION_FILL = PatternFill('solid', start_color='D9E1F2')
SECTION_FONT = Font(name='Calibri', size=10, bold=True, color='000000')
BODY_FONT = Font(name='Calibri', size=10)
NOTE_FONT = Font(name='Calibri', size=9, italic=True, color='595959')
THIN = Side(border_style='thin', color='BFBFBF')
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

def write_sheet(ws, rows, title):
    headers = ['Variable / level', 'Wave 1 n', 'Wave 1 %', 'Wave 2 n', 'Wave 2 %',
               'Total n', 'Total %', 'Test', 'p', 'Effect size']
    ws.cell(row=1, column=1, value=title).font = Font(name='Calibri', size=14, bold=True, color='1F3864')
    ws.merge_cells(start_row=1, end_row=1, start_column=1, end_column=len(headers))

    ws.cell(row=2, column=1, value=(
        'Note. Cells show n (column %). Statistical tests compare Wave 1 vs Wave 2 within each variable. '
        'For categorical variables, χ² test of independence with bias-corrected Cramer\'s V; '
        'for continuous variables, Welch\'s t-test with Hedges\' g. p-values are uncorrected. '
        'Effect-size magnitudes follow conventional small/medium/large benchmarks.'
    )).font = NOTE_FONT
    ws.merge_cells(start_row=2, end_row=2, start_column=1, end_column=len(headers))
    ws.row_dimensions[2].height = 36

    # Column header row
    for c, h in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=c, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = BORDER

    # Data rows
    r = 5
    for row in rows:
        is_section = bool(row['block']) and row['level'] != 'Mean (SD)'
        ws.cell(row=r, column=1, value=row['block'] or row['level'])
        ws.cell(row=r, column=2, value=row['wave1_n'])
        ws.cell(row=r, column=3, value=row['wave1_pct'])
        ws.cell(row=r, column=4, value=row['wave2_n'])
        ws.cell(row=r, column=5, value=row['wave2_pct'])
        ws.cell(row=r, column=6, value=row['total_n'])
        ws.cell(row=r, column=7, value=row['total_pct'])
        ws.cell(row=r, column=8, value=row['test'])
        ws.cell(row=r, column=9, value=row['p_value'])
        ws.cell(row=r, column=10, value=row['effect'])
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = BORDER
            if is_section:
                cell.fill = SECTION_FILL
                cell.font = SECTION_FONT
            else:
                cell.font = BODY_FONT
            if c == 1:
                cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True,
                                           indent=0 if is_section else 2)
            else:
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        r += 1

    # Column widths
    widths = [42, 11, 10, 11, 10, 11, 10, 10, 10, 13]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64+i)].width = w

wb = Workbook()
wsA = wb.active; wsA.title = 'Table 1A — Sample A'
write_sheet(wsA, table1_A, 'Table 1A. Sample composition — full eligible sample (Sample A)')
wsB = wb.create_sheet('Table 1B — Sample B')
write_sheet(wsB, table1_B, 'Table 1B. Sample composition — ChatGPT user sample (Sample B)')

# Sample-flow summary
wsC = wb.create_sheet('Sample flow')
wsC['A1'] = 'Sample flow from raw datasets to analytic samples'
wsC['A1'].font = Font(name='Calibri', size=14, bold=True, color='1F3864')
wsC.merge_cells('A1:E1')

flow_header = ['Step', 'Wave 1', 'Wave 2', 'Total', 'Notes']
for c, h in enumerate(flow_header, start=1):
    cell = wsC.cell(row=3, column=c, value=h)
    cell.fill = HEADER_FILL; cell.font = HEADER_FONT
    cell.alignment = Alignment(horizontal='center'); cell.border = BORDER

raw_w1, raw_w2 = 23218, 22963

# Age-eligible counts
age_w1 = (dfA['wave']==1).sum()
age_w2 = (dfA['wave']==2).sum()
# Users in Sample A by wave
users_A_w1 = ((dfA['wave']==1) & (dfA['chatgpt_user']==1)).sum()
users_A_w2 = ((dfA['wave']==2) & (dfA['chatgpt_user']==1)).sum()
# Sample B by wave
sb_w1 = (dfB['wave']==1).sum()
sb_w2 = (dfB['wave']==2).sum()
# Excluded for missingness > 30%
miss_w1 = users_A_w1 - sb_w1
miss_w2 = users_A_w2 - sb_w2

flow_rows = [
    ('Raw responses (downloaded)', raw_w1, raw_w2, raw_w1 + raw_w2,
     'Mendeley DOIs: W1 10.17632/ymg9nsn6kn, W2 10.17632/nv2343nwsb.'),
    ('Excluded — invalid age (Q3 outside 18–99 or missing)',
     raw_w1 - age_w1, raw_w2 - age_w2, (raw_w1 + raw_w2) - len(dfA),
     'Sample A inclusion requires plausible age. Mostly missing Q3.'),
    ('Sample A — full eligible',
     age_w1, age_w2, len(dfA),
     'Used for descriptive analyses, demographic comparisons, and use vs non-use distinction.'),
    ('   of which ChatGPT users (Q13 == Yes / Q13a == 1)',
     users_A_w1, users_A_w2, users_A_w1 + users_A_w2,
     'Eligible users before applying construct-item missingness filter.'),
    ('Excluded — construct-item missingness > 30% (users only)',
     miss_w1, miss_w2, miss_w1 + miss_w2,
     'Construct items: 84 items entering the eight construct scores.'),
    ('Sample B — ChatGPT users with usable item data',
     sb_w1, sb_w2, len(dfB),
     'Primary sample for psychometric, latent profile, and multilevel analyses.'),
]
for r, row in enumerate(flow_rows, start=4):
    for c, v in enumerate(row, start=1):
        cell = wsC.cell(row=r, column=c, value=v)
        cell.font = BODY_FONT
        cell.alignment = Alignment(horizontal='left' if c in (1,5) else 'center', vertical='center', wrap_text=True)
        cell.border = BORDER
    wsC.row_dimensions[r].height = 30

for i, w in enumerate([46, 14, 14, 14, 50], start=1):
    wsC.column_dimensions[chr(64+i)].width = w

OUT_XLSX = OUT / 'Table1_sample_characteristics.xlsx'
wb.save(OUT_XLSX)
print(f"Wrote {OUT_XLSX}")

# Print key counts to console
print("\n=== Key counts ===")
print(f"Sample A (full eligible): {len(dfA):,}  -- W1: {(dfA['wave']==1).sum():,}, W2: {(dfA['wave']==2).sum():,}")
print(f"Sample B (ChatGPT users): {len(dfB):,}  -- W1: {(dfB['wave']==1).sum():,}, W2: {(dfB['wave']==2).sum():,}")
print(f"Use rate: W1 {100*(dfA[dfA['wave']==1]['chatgpt_user']==1).mean():.1f}% | "
      f"W2 {100*(dfA[dfA['wave']==2]['chatgpt_user']==1).mean():.1f}%")
