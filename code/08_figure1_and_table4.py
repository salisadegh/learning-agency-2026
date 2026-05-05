"""
08_figure1_and_table4.py
=========================
Build Figure 1 (conceptual model) and Table 4 (LPA fit indices).
"""
import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import pickle
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

ROOT = Path(__file__).resolve().parent.parent

# ---------- Figure 1: Conceptual model ----------
fig, ax = plt.subplots(figsize=(11, 6.5))
ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.axis('off')

# Box helper
def box(x, y, w, h, text, color='#E8F0FE', edge='#1F3864', fontweight='normal', fontsize=10):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle="round,pad=0.04,rounding_size=0.15",
                       linewidth=1.2, edgecolor=edge, facecolor=color)
    ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center',
            fontsize=fontsize, fontweight=fontweight, wrap=True)

# Antecedents (left column)
box(0.3, 6.2, 2.4, 1.0, "AI Use Intensity\n(use breadth, frequency)", color='#FCE4EC', edge='#AD1457')
box(0.3, 4.9, 2.4, 1.0, "Perceived AI\nCapability", color='#FCE4EC', edge='#AD1457')
box(0.3, 3.6, 2.4, 1.0, "Trust /\nTrust Calibration", color='#FCE4EC', edge='#AD1457')
box(0.3, 2.3, 2.4, 1.0, "Ethical-Regulatory\nAwareness", color='#FCE4EC', edge='#AD1457')
box(0.3, 1.0, 2.4, 1.0, "Emotional Response\n(positive / negative)", color='#FCE4EC', edge='#AD1457')

# Central construct
box(4.0, 3.5, 3.5, 2.0,
    "AI-Mediated\nLearning Agency",
    color='#1F3864', edge='#1F3864', fontsize=14, fontweight='bold')
ax.text(5.75, 4.5, "AI-Mediated\nLearning Agency",
        ha='center', va='center', fontsize=14, fontweight='bold', color='white')

# Outcomes
box(8.6, 5.2, 3.2, 1.2, "Perceived\nStudy Outcomes", color='#E8F5E9', edge='#2E7D32')
box(8.6, 3.5, 3.2, 1.2, "Skills\nDevelopment", color='#E8F5E9', edge='#2E7D32')

# Profiles emerging — at bottom
box(8.6, 1.5, 3.2, 1.4,
    "Five social-psychological\nprofiles of\nChatGPT-supported learning",
    color='#FFF8E1', edge='#F57F17', fontsize=10)

# Arrows in
for y_ant in [6.7, 5.4, 4.1, 2.8, 1.5]:
    arr = FancyArrowPatch((2.7, y_ant), (4.0, 4.5), arrowstyle='->,head_length=4,head_width=3',
                          mutation_scale=10, color='#666', linewidth=1.0)
    ax.add_patch(arr)

# Arrows out
for y_out in [5.8, 4.1]:
    arr = FancyArrowPatch((7.5, 4.5), (8.6, y_out), arrowstyle='->,head_length=4,head_width=3',
                          mutation_scale=10, color='#666', linewidth=1.0)
    ax.add_patch(arr)
arr = FancyArrowPatch((7.5, 4.5), (8.6, 2.2), arrowstyle='->,head_length=4,head_width=3',
                      mutation_scale=10, color='#F57F17', linewidth=1.6, linestyle='--')
ax.add_patch(arr)

# Title
ax.text(6, 7.6, "Figure 1. The AI-Mediated Learning Agency model",
        ha='center', fontsize=12, fontweight='bold')
ax.text(6, 7.25, "Eight social-psychological constructs combine into a higher-order agency construct that "
        "shapes both perceived\nlearning outcomes and the latent profile structure of student engagement with ChatGPT.",
        ha='center', fontsize=9, style='italic', color='#444')

# Legend
ax.text(0.3, 0.4, "Antecedents (social-psychological inputs)", fontsize=9, color='#AD1457', fontweight='bold')
ax.text(8.6, 0.4, "Outcomes & emergent typology", fontsize=9, color='#2E7D32', fontweight='bold')

plt.tight_layout()
plt.savefig(ROOT/'output/Figure1_conceptual_model.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig(ROOT/'output/Figure1_conceptual_model.pdf', bbox_inches='tight', facecolor='white')
plt.close()
print("Wrote Figure 1")

# ---------- Table 4: LPA fit indices ----------
ft = pd.read_csv(ROOT/'output/lpa_fit_indices.csv')

wb = Workbook()
ws = wb.active
ws.title = 'Table 4'

ws['A1'] = 'Table 4. Latent profile analysis — model fit indices and decision criteria'
ws['A1'].font = Font(name='Calibri', size=12, bold=True, color='1F3864')
ws.merge_cells('A1:H1')

ws['A2'] = (f'Note. Models fitted with diagonal-covariance Gaussian mixture (standard LPA) on '
            f'8 standardised construct indicators. n = 27,807 ChatGPT users with complete indicator data. '
            f'Each model uses 30 random starts; the best log-likelihood is reported. The k = 5 solution was '
            f'selected as the lowest-BIC solution simultaneously satisfying entropy ≥ 0.70 and minimum '
            f'class size ≥ 5%, while remaining theoretically interpretable.')
ws['A2'].font = Font(name='Calibri', size=9, italic=True, color='595959')
ws['A2'].alignment = Alignment(wrap_text=True)
ws.merge_cells('A2:H2')
ws.row_dimensions[2].height = 50

HEADER_FILL = PatternFill('solid', start_color='1F3864')
HEADER_FONT = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
THIN = Side(border_style='thin', color='BFBFBF')
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

headers = ['k', 'log L', 'Free parameters', 'AIC', 'BIC', 'Sample-size adj. BIC', 'Entropy', 'Min class %']
for c, h in enumerate(headers, start=1):
    cell = ws.cell(row=4, column=c, value=h)
    cell.fill = HEADER_FILL; cell.font = HEADER_FONT
    cell.alignment = Alignment(horizontal='center', wrap_text=True); cell.border = BORDER

best_k = 5
for r, row in ft.iterrows():
    ws.cell(row=r+5, column=1, value=int(row['k']))
    ws.cell(row=r+5, column=2, value=round(row['logL'], 1))
    ws.cell(row=r+5, column=3, value=int(row['n_par']))
    ws.cell(row=r+5, column=4, value=round(row['AIC'], 0))
    ws.cell(row=r+5, column=5, value=round(row['BIC'], 0))
    ws.cell(row=r+5, column=6, value=round(row['aBIC'], 0))
    ws.cell(row=r+5, column=7, value=round(row['entropy'], 3))
    ws.cell(row=r+5, column=8, value=round(row['min_class_pct'], 1))
    is_selected = int(row['k']) == best_k
    fill = PatternFill('solid', start_color='FFE699') if is_selected else None
    for c in range(1, 9):
        cell = ws.cell(row=r+5, column=c)
        cell.font = Font(name='Calibri', size=10, bold=is_selected)
        cell.alignment = Alignment(horizontal='center')
        cell.border = BORDER
        if fill is not None:
            cell.fill = fill

# Note row
note_row = 5 + len(ft)
ws.cell(row=note_row, column=1,
        value='Selected: k = 5 (highlighted)').font = Font(name='Calibri', size=10, italic=True, bold=True)
ws.merge_cells(start_row=note_row, end_row=note_row, start_column=1, end_column=8)

for i, w in enumerate([6, 12, 11, 10, 11, 13, 10, 11], start=1):
    ws.column_dimensions[chr(64+i)].width = w

wb.save(ROOT/'output/Table4_LPA_fit.xlsx')
print("Wrote Table 4")
