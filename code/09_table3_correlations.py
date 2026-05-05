"""
09_table3_correlations.py
==========================
Compute and save the inter-construct correlation matrix (Table 3)
on Sample B (n = 29,144 ChatGPT users).
"""
import pandas as pd
import numpy as np
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import json

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/processed/sample_B_with_scores.csv', low_memory=False)
print(f"Loaded Sample B: {df.shape}")

CONSTRUCTS = [
    ('use_intensity',    'AI Use Intensity'),
    ('cap_perceived',    'Perceived AI Capability'),
    ('trust_positive',   'Trust'),
    ('limitation_aware', 'Limitation Awareness'),
    ('ethics_awareness', 'Ethical-Regulatory Awareness'),
    ('emo_positive',     'Positive Emotional Response'),
    ('emo_negative',     'Negative Emotional Response'),
    ('outcomes',         'Perceived Study Outcomes'),
    ('skills',           'Skills Development'),
]

cols = [c[0] for c in CONSTRUCTS]
labels = [c[1] for c in CONSTRUCTS]
corr = df[cols].corr()

# Compute n for each pairwise correlation (pairwise complete)
ns = pd.DataFrame(index=cols, columns=cols)
for i, c1 in enumerate(cols):
    for j, c2 in enumerate(cols):
        ns.loc[c1, c2] = df[[c1, c2]].dropna().shape[0]

# Print correlation matrix
print("\nCorrelation matrix:")
print(corr.round(2).to_string())
print(f"\nMin pairwise n: {ns.values.min()}, Max: {ns.values.max()}")

# Save CSV
corr.round(3).to_csv(ROOT/'output/Table3_correlations.csv')

# Build Excel
HEADER_FILL = PatternFill('solid', start_color='1F3864')
HEADER_FONT = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
DIAG_FILL = PatternFill('solid', start_color='D9E1F2')
NOTE_FONT = Font(name='Calibri', size=9, italic=True, color='595959')
THIN = Side(border_style='thin', color='BFBFBF')
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

wb = Workbook()
ws = wb.active
ws.title = 'Table 3'
ws['A1'] = ('Table 3. Pearson correlations among the eight construct scores '
            f'(Sample B; pairwise n between {ns.values.min():,} and {ns.values.max():,})')
ws['A1'].font = Font(name='Calibri', size=12, bold=True, color='1F3864')
ws.merge_cells('A1:K1')

ws['A2'] = ('Note. Lower triangle reports Pearson correlations among the eight construct scores. '
            'Diagonal cells report the construct number. All correlations |r| ≥ .02 are statistically '
            'significant at p < .001 given the sample size; effect sizes are reported to facilitate '
            'substantive interpretation. Construct-score reliabilities (Cronbach α) appear in Table 2.')
ws['A2'].font = NOTE_FONT
ws['A2'].alignment = Alignment(wrap_text=True)
ws.merge_cells('A2:K2')
ws.row_dimensions[2].height = 50

# Header: empty + 1..9 numbers
ws.cell(row=4, column=1, value='Construct').fill = HEADER_FILL
ws.cell(row=4, column=1).font = HEADER_FONT
ws.cell(row=4, column=1).border = BORDER
ws.cell(row=4, column=1).alignment = Alignment(horizontal='left')

for j in range(len(cols)):
    cell = ws.cell(row=4, column=j+2, value=str(j+1))
    cell.fill = HEADER_FILL; cell.font = HEADER_FONT; cell.border = BORDER
    cell.alignment = Alignment(horizontal='center')

# Body: each row labeled "1. Construct name" with lower-triangle correlations
for i, (c, lbl) in enumerate(CONSTRUCTS):
    ws.cell(row=i+5, column=1, value=f"{i+1}. {lbl}")
    ws.cell(row=i+5, column=1).font = Font(name='Calibri', size=10)
    ws.cell(row=i+5, column=1).border = BORDER
    ws.cell(row=i+5, column=1).alignment = Alignment(horizontal='left')
    for j, c2 in enumerate(cols):
        cell = ws.cell(row=i+5, column=j+2)
        cell.border = BORDER
        cell.font = Font(name='Calibri', size=10)
        cell.alignment = Alignment(horizontal='center')
        if j > i:
            # upper triangle: leave blank
            cell.value = ''
        elif j == i:
            cell.value = '—'
            cell.fill = DIAG_FILL
            cell.font = Font(name='Calibri', size=10, bold=True)
        else:
            r = corr.loc[c, c2]
            # Format APA-style: leading dot, three decimals
            if pd.isna(r):
                cell.value = '—'
            elif r >= 0:
                cell.value = f"{r:.2f}".lstrip('0') if abs(r) < 1 else f"{r:.2f}"
            else:
                cell.value = '−' + f"{abs(r):.2f}".lstrip('0') if abs(r) < 1 else f"{r:.2f}"

# Column widths
ws.column_dimensions['A'].width = 32
for j in range(len(cols)):
    ws.column_dimensions[chr(66+j)].width = 7

OUT = ROOT/'output/Table3_correlations.xlsx'
wb.save(OUT)
print(f"\nWrote {OUT}")

# Save raw correlation values for use in build_tables_figures.js update
corr_dict = {f"{cols[i]}_{cols[j]}": float(corr.iloc[i,j])
             for i in range(len(cols)) for j in range(i+1)}
with open(ROOT/'output/correlations.json','w') as f:
    json.dump({'matrix': corr.round(3).values.tolist(),
               'cols': cols,
               'labels': labels}, f, indent=2)
print("Saved correlations.json")
